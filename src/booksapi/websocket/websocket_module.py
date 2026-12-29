"""Expose PyNest's application-wide WebSocket infrastructure to features."""

from pynest import (
    Module,
    WebSocketManager,
    WebSocketModule as PyNestWebSocketModule,
)


@Module(
    imports=(
        PyNestWebSocketModule.for_root(
            playground=True,
            playground_path="/websocket",
        ),
    ),
    exports=(WebSocketManager,),
)
class WebSocketModule:
    """Shared WebSocket infrastructure and its development playground."""
