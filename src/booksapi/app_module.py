"""Root application module."""

from pynest import Controller, Get, Module

from .auth.auth_module import AuthModule
from .users.users_module import UsersModule
from .database.database_module import DatabaseModule
from .config.config_module import ConfigModule
from .database.database_module import MongoHealthService


@Controller("/")
class AppController:
    def __init__(self, mongo_health: MongoHealthService):
        self.mongo_health = mongo_health

    @Get("/")
    async def root(self):
        return {
            "message": "Welcome to PyNest!",
            "application": "booksapi",
        }

    @Get("/health/db")
    async def database_health(self):
        return await self.mongo_health.check()


@Module(
    imports=(AuthModule, UsersModule, DatabaseModule, ConfigModule),
    controllers=(AppController,),
)
class AppModule:
    """Compose the application's feature modules."""
