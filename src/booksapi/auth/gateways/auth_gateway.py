from pynest import (
    ConnectedSocket,
    MessageBody,
    SubscribeMessage,
    UseGuards,
    WebSocketGateway,
    WebSocketGatewayBase,
    WebSocketManager,
)

from ..auth_websocket_guard import AuthWebSocketGuard
from pynest import RateLimitGuard


@WebSocketGateway("/auth")
@UseGuards(AuthWebSocketGuard)

class AuthGateway(WebSocketGatewayBase):
    def __init__(self, websocket_manager: WebSocketManager):
        self.websocket_manager = websocket_manager

    async def handle_connection(self, websocket):
        user_id = websocket.scope.get("booksapi.authenticated_user_id")
        if not user_id:
            raise RuntimeError("Authenticated WebSocket user is missing")
        await self.websocket_manager.associate_user(websocket, user_id)

    @SubscribeMessage("ping")
    async def ping(self, client=ConnectedSocket()):
        user_id = client.scope.get("booksapi.authenticated_user_id")
        return {"event": "auth.pong", "data": {"user_id": user_id}}

    @SubscribeMessage("send_message")
    async def send_message(
        self,
        body=MessageBody(),
        client=ConnectedSocket(),
    ):
        return {
            "event": "message_received",
            "data": body,
        }

