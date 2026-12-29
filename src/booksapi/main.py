"""PyNest application entry point and OpenAPI configuration."""

from pynest import Container, RateLimitGuard, create_fastapi_app

from .app_module import AppModule
from .validation import ValidationPipe

app = create_fastapi_app(
    container=Container(),
    modules=(AppModule,),
    pipes=(ValidationPipe,),
    global_guards=(RateLimitGuard,),
    title="Books API",
    version="1.0.0",
    description=(
        "A PyNest reference API for accounts, personal book libraries, "
        "rate limiting, and real-time WebSocket events."
    ),
    openapi_tags=(
        {
            "name": "Authentication",
            "description": "Register, sign in, and rotate access tokens.",
        },
        {
            "name": "Account",
            "description": "Read and update the authenticated account profile.",
        },
        {
            "name": "Books",
            "description": "Manage books in the signed-in user's library.",
        },
        {
            "name": "Health",
            "description": "Check API and MongoDB availability.",
        },
    ),
)
