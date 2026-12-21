from datetime import datetime, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User, BlockedUser, AdminLog


async def set_premium(session: AsyncSession, telegram_id: int, days: int, admin_id: int) -> bool:
    user = await session.scalar(select(User).where(User.telegram_id == telegram_id))
    if not user:
        return False
    base = user.premium_until if user.is_premium and user.premium_until and user.premium_until > datetime.utcnow() else datetime.utcnow()
    user.is_premium = True
    user.premium_until = base + timedelta(days=days)
    session.add(AdminLog(admin_id=admin_id, action="premium_grant", target_type="user", target_id=str(telegram_id), details=f"{days} kun"))
    await session.commit()
    return True


async def cancel_premium(session: AsyncSession, telegram_id: int, admin_id: int) -> bool:
    user = await session.scalar(select(User).where(User.telegram_id == telegram_id))
    if not user:
        return False
    user.is_premium = False
    user.premium_until = None
    session.add(AdminLog(admin_id=admin_id, action="premium_cancel", target_type="user", target_id=str(telegram_id)))
    await session.commit()
    return True


async def set_blocked(session: AsyncSession, telegram_id: int, blocked: bool, admin_id: int, reason: str = "") -> bool:
    user = await session.scalar(select(User).where(User.telegram_id == telegram_id))
    if not user:
        return False
    existing = await session.scalar(select(BlockedUser).where(BlockedUser.user_id == user.id))
    if blocked and existing is None:
        session.add(BlockedUser(user_id=user.id, reason=reason, blocked_by=admin_id))
        action = "block_user"
    elif not blocked and existing:
        await session.delete(existing)
        action = "unblock_user"
    else:
        return True
    session.add(AdminLog(admin_id=admin_id, action=action, target_type="user", target_id=str(telegram_id), details=reason))
    await session.commit()
    return True
