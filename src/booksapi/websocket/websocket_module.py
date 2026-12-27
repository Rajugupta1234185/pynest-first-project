"""Expose PyNest's application-wide WebSocket infrastructure to features."""

from pynest import (
    Module,
    WebSocketManager,
    WebSocketModule as PyNestWebSocketModule,
)


@Module(
    imports=(PyNestWebSocketModule,),
    exports=(WebSocketManager,),
)
class WebSocketModule:
    """Shared WebSocket infrastructure for booksapi feature modules."""
