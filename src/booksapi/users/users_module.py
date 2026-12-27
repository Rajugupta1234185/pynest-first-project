"""Module for users."""

from pynest import Module, Provider
from .users_repository import UserRepository
from .users_controller import UsersController
from .users_service import UserService
from ..database.database_module import DatabaseModule, mongodb_client_token

@Module(
    providers=(
        Provider(
            provide=UserRepository,
            use_factory=lambda client: UserRepository(client),
            inject=(mongodb_client_token,),
        ),
        UserService,
    ),
    controllers=(UsersController,),
    imports=(DatabaseModule,),
    exports=(UserService,),
)
class UsersModule:
    """Users feature module."""
