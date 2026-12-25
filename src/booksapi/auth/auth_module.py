"""Module for auth."""

from pynest import Module
from .auth_controller import AuthController
from .auth_service import AuthService
from ..config.config_module import ConfigModule
from ..users.users_module import UsersModule


@Module(
    providers=(AuthService,),
    controllers=(AuthController,),
    imports=(UsersModule, ConfigModule),
    exports=(),
)
class AuthModule:
    """Auth feature module."""
