"""Registration and token handling for the authentication feature."""

import base64
import hashlib
import hmac
import json
import secrets
import time

from fastapi import HTTPException
from pynest import ConfigService, Injectable, WebSocketManager

from ..users.users_service import UserService

@Injectable()
class AuthService:
    ACCESS_TOKEN_TTL = 15 * 60
    REFRESH_TOKEN_TTL = 7 * 24 * 60 * 60

    def __init__(
        self,
        user_service: UserService,
        config: ConfigService,
        websocket_manager: WebSocketManager,
    ):
        self.user_service = user_service
        self.secret = config.get("JWT_SECRET")
        self.websocket_manager = websocket_manager

    async def register(self, body):
        email = str(body.email).lower()
        if await self.user_service.get_user_by_email(email):
            raise HTTPException(status_code=409, detail="Email is already registered")
        user = await self.user_service.create_user({
            "name": body.name,
            "email": email,
            "hashed_password": self._hash_password(body.password),
            "is_active": True,
            "is_verified": False,
        })
        return await self._create_session(user)

    async def login(self, body):
        user = await self.user_service.get_user_by_email(str(body.email).lower())
        if (
            user is None
            or not self._verify_password(body.password, user.get("hashed_password", ""))
            or not user.get("is_active", True)
        ):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        await self.websocket_manager.emit_to_user(
            str(user.get("_id", user.get("id", ""))),
            "auth.login.succeeded",
            {"message": "Login successful"},
            namespace="/auth",
        )
        return await self._create_session(user)

    async def authenticate_access_token(self, token: str) -> dict:
        """Validate a WebSocket access token and return its active user."""
        try:
            claims = self._decode_token(token, expected_type="access")
        except (TypeError, ValueError) as exc:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token",
            ) from exc

        user = await self.user_service.get_user_by_id(claims["sub"])
        if user is None or not user.get("is_active", True):
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token",
            )
        return user

    async def refresh_tokens(self, body):
        try:
            claims = self._decode_token(body.refresh_token, expected_type="refresh")
        except ValueError as exc:
            raise HTTPException(status_code=401, detail="Invalid or expired refresh token") from exc
        user = await self.user_service.get_user_by_id(claims["sub"])
        if (
            user is None
            or not user.get("is_active", True)
            or not hmac.compare_digest(
                user.get("refresh_token_hash", ""),
                self._token_hash(body.refresh_token),
            )
        ):
            raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
        return await self._create_session(user)

    async def _create_session(self, user: dict) -> dict:
        user_id = str(user.get("_id", user.get("id", "")))
        access_token = self._encode_token(user_id, "access", self.ACCESS_TOKEN_TTL)
        refresh_token = self._encode_token(user_id, "refresh", self.REFRESH_TOKEN_TTL)
        await self.user_service.update_user(
            user_id,
            {"refresh_token_hash": self._token_hash(refresh_token)},
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": self.ACCESS_TOKEN_TTL,
            "user": self._public_user(user),
        }

    @staticmethod
    def _public_user(user: dict) -> dict:
        return {
            "id": str(user.get("_id", user.get("id", ""))),
            "name": user["name"],
            "email": user["email"],
            "is_active": user.get("is_active", True),
            "is_verified": user.get("is_verified", False),
        }

    @staticmethod
    def _hash_password(password: str) -> str:
        salt = secrets.token_bytes(16)
        digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
        return "scrypt$" + base64.urlsafe_b64encode(salt + digest).decode("ascii")

    @staticmethod
    def _verify_password(password: str, stored: str) -> bool:
        try:
            scheme, encoded = stored.split("$", 1)
            raw = base64.urlsafe_b64decode(encoded.encode("ascii"))
            salt, expected = raw[:16], raw[16:]
            if scheme != "scrypt" or len(salt) != 16:
                return False
            actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
            return hmac.compare_digest(actual, expected)
        except (ValueError, TypeError):
            return False

    @staticmethod
    def _b64encode(value: bytes) -> str:
        return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

    def _encode_token(self, subject: str, token_type: str, ttl: int) -> str:
        secret = self._jwt_secret()
        now = int(time.time())
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "sub": subject,
            "type": token_type,
            "iat": now,
            "exp": now + ttl,
            "jti": secrets.token_urlsafe(12),
        }
        signing_input = ".".join((
            self._b64encode(json.dumps(header, separators=(",", ":")).encode()),
            self._b64encode(json.dumps(payload, separators=(",", ":")).encode()),
        ))
        signature = hmac.new(secret, signing_input.encode("ascii"), hashlib.sha256).digest()
        return f"{signing_input}.{self._b64encode(signature)}"

    def _decode_token(self, token: str, expected_type: str) -> dict:
        secret = self._jwt_secret()
        try:
            encoded_header, encoded_payload, encoded_signature = token.split(".")
            signing_input = f"{encoded_header}.{encoded_payload}"
            expected = hmac.new(secret, signing_input.encode("ascii"), hashlib.sha256).digest()
            supplied = base64.urlsafe_b64decode(encoded_signature + "=" * (-len(encoded_signature) % 4))
            header = json.loads(base64.urlsafe_b64decode(encoded_header + "=" * (-len(encoded_header) % 4)))
            claims = json.loads(base64.urlsafe_b64decode(encoded_payload + "=" * (-len(encoded_payload) % 4)))
            if (
                header.get("alg") != "HS256"
                or not hmac.compare_digest(expected, supplied)
                or claims.get("type") != expected_type
                or not isinstance(claims.get("sub"), str)
                or claims.get("exp", 0) <= int(time.time())
            ):
                raise ValueError("Invalid token")
            return claims
        except (AttributeError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid token") from exc

    @staticmethod
    def _token_hash(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def _jwt_secret(self) -> bytes:
        if not isinstance(self.secret, str) or len(self.secret) < 32:
            raise HTTPException(
                status_code=500,
                detail="JWT_SECRET must be configured with at least 32 characters",
            )
        return self.secret.encode("utf-8")
