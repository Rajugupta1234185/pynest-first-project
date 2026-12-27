from pynest import Module

from ..websocket.websocket_module import WebSocketModule
from .chat_gateway import ChatGateway
from .chat_service import ChatService


@Module(
    imports=(WebSocketModule,),
    providers=(ChatService, ChatGateway),
    exports=(ChatService,),
)
class ChatModule:
    """Chat behavior and its WebSocket gateway."""
