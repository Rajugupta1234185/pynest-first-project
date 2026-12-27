from pynest import Injectable, WebSocketManager


@Injectable()
class ChatService:
    def __init__(self, websocket_manager: WebSocketManager):
        self.websocket_manager = websocket_manager

    async def send_message(self, room: str, message: str) -> int:
        return await self.websocket_manager.emit_to_room(
            room=room,
            event="chat.message",
            data={"message": message},
            namespace="/chat",
        )
