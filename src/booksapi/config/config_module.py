from pynest import ConfigModule, Module


@Module(imports=(ConfigModule.for_root(env_file=".env", is_global=True),))
class ConfigModule:
    pass