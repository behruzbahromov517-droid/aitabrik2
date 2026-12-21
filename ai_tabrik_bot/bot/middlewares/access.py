from typing import Any, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message

from config.settings import settings


class AccessMiddleware(BaseMiddleware):
    async def __call__(self, handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]], event: TelegramObject, data: dict[str, Any]):
        if isinstance(event, Message):
            user_id = event.from_user.id
            if not await self._is_active(user_id):
                return await event.answer("⛔ Botning kirish xizmati vaqtincha yopilgan yoki siz bloklangansiz.")
        return await handler(event, data)

    async def _is_active(self, user_id: int) -> bool:
        from database.session import SessionLocal
        from database.queries import is_blocked
        async with SessionLocal() as session:
            return not await is_blocked(session, user_id)
