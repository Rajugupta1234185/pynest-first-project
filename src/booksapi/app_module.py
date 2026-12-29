"""Root application module."""

from pynest import Controller, Get, Module

from .auth.auth_module import AuthModule
from .chat.chat_module import ChatModule
from .users.users_module import UsersModule
from .database.database_module import DatabaseModule
from .config.config_module import ConfigModule
from .database.database_module import MongoHealthService
from .websocket.websocket_module import WebSocketModule
from .ratelimit.ratelimit_module import RateLimitModule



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


@Module(imports=(AuthModule, ChatModule, UsersModule, DatabaseModule, ConfigModule, WebSocketModule, RateLimitModule,), controllers=(AppController,))
class AppModule:
    """Compose the application's feature modules."""
