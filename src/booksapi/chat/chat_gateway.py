from pynest import (
    ConnectedSocket,
    MessageBody,
    SubscribeMessage,
    WebSocketGateway,
    WebSocketGatewayBase,
)

from .chat_service import ChatService


@WebSocketGateway("/chat")
class ChatGateway(WebSocketGatewayBase):
    def __init__(self, chat_service: ChatService):
        self.chat_service = chat_service

    @SubscribeMessage("join_room")
    async def join_room_message(
        self,
        body=MessageBody(),
        client=ConnectedSocket(),
    ):
        room = body.get("room") if isinstance(body, dict) else None
        if not isinstance(room, str) or not room.strip():
            return {"event": "error", "data": {"message": "room is required"}}

        await self.join_room(client, room)
        return {"event": "room.joined", "data": {"room": room}}

    @SubscribeMessage("leave_room")
    async def leave_room_message(
        self,
        body=MessageBody(),
        client=ConnectedSocket(),
    ):
        room = body.get("room") if isinstance(body, dict) else None
        if not isinstance(room, str) or not room.strip():
            return {"event": "error", "data": {"message": "room is required"}}

        await self.leave_room(client, room)
        return {"event": "room.left", "data": {"room": room}}

    @SubscribeMessage("list_rooms")
    async def list_rooms(self, client=ConnectedSocket()):
        rooms = await self.chat_service.list_rooms(client)
        return {"event": "chat.rooms", "data": {"rooms": rooms}}

    @SubscribeMessage("typing")
    async def typing(self, body=MessageBody()):
        if not isinstance(body, dict):
            return {"event": "error", "data": {"message": "message body must be an object"}}

        room = body.get("room")
        is_typing = body.get("is_typing")
        if not isinstance(room, str) or not room.strip():
            return {"event": "error", "data": {"message": "room is required"}}
        if type(is_typing) is not bool:
            return {"event": "error", "data": {"message": "is_typing must be a boolean"}}

        delivered = await self.chat_service.broadcast_typing(room, is_typing)
        return {
            "event": "chat.typing.sent",
            "data": {"room": room, "is_typing": is_typing, "delivered": delivered},
        }

    @SubscribeMessage("send_message")
    async def send_message(
        self,
        body=MessageBody(),
        client=ConnectedSocket(),
    ):
        if not isinstance(body, dict):
            return {"event": "error", "data": {"message": "message body must be an object"}}

        room = body.get("room")
        message = body.get("message")
        if not isinstance(room, str) or not room.strip():
            return {"event": "error", "data": {"message": "room is required"}}
        if not isinstance(message, str) or not message.strip():
            return {"event": "error", "data": {"message": "message is required"}}

        delivered = await self.chat_service.send_message(room, message)
        return {
            "event": "chat.message.sent",
            "data": {"room": room, "delivered": delivered},
        }
