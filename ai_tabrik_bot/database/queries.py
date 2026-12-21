from datetime import datetime, timedelta
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User, GreetingHistory, Category, BlockedUser, Subscription, Payment


async def get_or_create_user(session: AsyncSession, telegram_id: int, username: str | None, full_name: str | None) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()
    if user:
        user.username = username
        user.full_name = full_name or user.full_name
        await session.commit()
        return user
    user = User(telegram_id=telegram_id, username=username, full_name=full_name)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def is_blocked(session: AsyncSession, telegram_id: int) -> bool:
    result = await session.execute(select(BlockedUser).join(User).where(User.telegram_id == telegram_id))
    return result.scalar_one_or_none() is not None


async def stats(session: AsyncSession) -> dict:
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    total = await session.scalar(select(func.count(User.id)))
    today_new = await session.scalar(select(func.count(User.id)).where(User.created_at >= today))
    premium = await session.scalar(select(func.count(User.id)).where(User.is_premium == True))
    greetings = await session.scalar(select(func.count(GreetingHistory.id)))
    return {"total_users": total or 0, "today_new": today_new or 0, "premium": premium or 0, "greetings": greetings or 0}


async def has_premium(session: AsyncSession, user: User) -> bool:
    if not user.is_premium:
        return False
    if user.premium_until and user.premium_until < datetime.utcnow():
        user.is_premium = False
        await session.commit()
        return False
    return True


async def daily_usage(session: AsyncSession, user_id: int) -> int:
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    return await session.scalar(select(func.count(GreetingHistory.id)).where(GreetingHistory.user_id == user_id, GreetingHistory.created_at >= today)) or 0
