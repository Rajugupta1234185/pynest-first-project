"""Process-local in-memory rate-limit configuration."""

from pynest import Module, RateLimitModule as PyNestRateLimitModule


rate_limit_config = PyNestRateLimitModule.for_root(
    limit=1,
    ttl=60,
    storage="memory",
    is_global=True,
)


@Module(imports=(rate_limit_config,))
class RateLimitModule:
    pass
    """Configure process-local in-memory rate limits."""


# Route or controller registration:
# from pynest import RateLimitGuard, Throttle, UseGuards
# @UseGuards(RateLimitGuard)
# @Throttle(limit=5, ttl=60, name="login")
#
# To apply the default limit globally, add RateLimitGuard to the
# create_fastapi_app call in main.py:
# from pynest import RateLimitGuard
# app = create_fastapi_app(
#     container=Container(),
#     modules=[AppModule],
#     global_guards=(RateLimitGuard,),
# )
# is_global=True above makes the provider available to the app; it does
# not register the guard globally by itself.
