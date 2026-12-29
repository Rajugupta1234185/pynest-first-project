"""Root application module."""

from pynest import ApiOperation, ApiResponse, ApiTags, Controller, Get, Module

from .auth.auth_module import AuthModule
from .books.books_module import BooksModule
from .chat.chat_module import ChatModule
from .config.config_module import ConfigModule
from .database.database_module import DatabaseModule, MongoHealthService
from .ratelimit.ratelimit_module import RateLimitModule
from .websocket.websocket_module import WebSocketModule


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
    @ApiTags("Health")
    @ApiOperation(
        summary="Check MongoDB",
        description="Pings the configured MongoDB connection.",
    )
    @ApiResponse(200, description="MongoDB is reachable.")
    @ApiResponse(503, description="MongoDB is unavailable.")
    async def database_health(self):
        return await self.mongo_health.check()


@Module(
    imports=(
        AuthModule,
        BooksModule,
        ChatModule,
        DatabaseModule,
        ConfigModule,
        WebSocketModule,
        RateLimitModule,
    ),
    controllers=(AppController,),
)
class AppModule:
    """Compose the application's feature modules."""
