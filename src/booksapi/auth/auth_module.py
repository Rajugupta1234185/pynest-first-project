"""Module for auth."""

from pynest import Module

from .auth_controller import AuthController
from .auth_service import AuthService
from .auth_websocket_guard import AuthWebSocketGuard
from .gateways import AuthGateway
from ..config.config_module import ConfigModule
from ..users.users_module import UsersModule
from ..websocket.websocket_module import WebSocketModule


@Module(
    providers=(AuthService, AuthWebSocketGuard, AuthGateway),
    controllers=(AuthController,),
    imports=(UsersModule, ConfigModule, WebSocketModule),
    exports=(AuthGateway,),
)
class AuthModule:
    """Auth feature module."""
