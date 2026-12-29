"""Module for auth."""

from pynest import Module

from .auth_controller import AuthController
from .auth_service import AuthService
from .auth_websocket_guard import AuthWebSocketGuard
from .account_controller import AccountController
from .jwt_auth_guard import JwtAuthGuard
from .gateways import AuthGateway
from ..config.config_module import ConfigModule
from ..users.users_module import UsersModule
from ..websocket.websocket_module import WebSocketModule


@Module(
    providers=(AuthService, AuthWebSocketGuard, JwtAuthGuard, AuthGateway),
    controllers=(AuthController, AccountController),
    imports=(UsersModule, ConfigModule, WebSocketModule),
    exports=(AuthGateway, AuthService, JwtAuthGuard),
)
class AuthModule:
    """Auth feature module."""
