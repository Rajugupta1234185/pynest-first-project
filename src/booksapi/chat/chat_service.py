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

    async def list_rooms(self, client) -> list[str]:
        rooms = await self.websocket_manager.get_rooms(client)
        return sorted(rooms)

    async def broadcast_typing(self, room: str, is_typing: bool) -> int:
        return await self.websocket_manager.emit_to_room(
            room=room,
            event="chat.typing",
            data={"room": room, "is_typing": is_typing},
            namespace="/chat",
        )
