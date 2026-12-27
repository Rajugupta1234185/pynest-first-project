from pynest import (
    ConfigService,
    Module,
    MongoDBModule,
    Provider,
    get_mongodb_client_token,
    get_mongodb_database_token,
)

from ..config.config_module import ConfigModule


mongo_module = MongoDBModule.for_root_async(
    use_factory=lambda config: config.get_or_raise("DATABASE_URL"),
    database="app",
    name="main",
    inject=(ConfigService,),
    imports=(ConfigModule,),
    is_global=True,
)
database_token = get_mongodb_database_token("main", "app")
mongodb_client_token = get_mongodb_client_token("main")


class MongoHealthService:
    def __init__(self, client):
        self.client = client

    async def check(self):
        from pynest import ping_mongodb

        await ping_mongodb(self.client)
        return {"database": "connected"}

@Module(
    imports=(mongo_module,),
    providers=(
        Provider(
            provide=MongoHealthService,
            use_factory=lambda client: MongoHealthService(client),
            inject=(mongodb_client_token,),
        ),
    ),
    exports=(database_token, mongodb_client_token, MongoHealthService),
)
class DatabaseModule:
    pass
