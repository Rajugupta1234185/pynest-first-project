"""Module for users."""

from pynest import Module, Provider, get_mongodb_database_token
from .users_repository import UserRepository
from .users_controller import UsersController
from .users_service import UserService
from ..database.database_module import DatabaseModule

database_token = get_mongodb_database_token("main", "app")

@Module(
    providers=(
        Provider(
            provide=UserRepository,
            use_factory=lambda database: UserRepository(database),
            inject=(database_token,),
        ),
        UserService,
    ),
    controllers=(UsersController,),
    imports=(DatabaseModule,),
    exports=(UserService,),
)
class UsersModule:
    """Users feature module."""
