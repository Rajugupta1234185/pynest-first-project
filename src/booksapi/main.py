"""PyNest application entry point."""

from pynest import Container, create_fastapi_app

from .app_module import AppModule
from .validation import ValidationPipe
from pynest import RateLimitGuard

app = create_fastapi_app(
    container=Container(),
    modules=[AppModule],
    pipes= [ValidationPipe],
    global_guards=(RateLimitGuard,)
)
