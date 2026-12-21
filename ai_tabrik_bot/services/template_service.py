from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Category, ImageTemplate, VideoTemplate, AudioTemplate


async def list_categories(session: AsyncSession) -> list[Category]:
    result = await session.execute(select(Category).where(Category.is_active == True).order_by(Category.id))
    return list(result.scalars().all())


async def list_image_templates(session: AsyncSession, is_premium: bool = False) -> list[ImageTemplate]:
    q = select(ImageTemplate)
    if not is_premium:
        q = q.where(ImageTemplate.is_premium == False)
    return list((await session.execute(q)).scalars().all())


async def list_video_templates(session: AsyncSession, is_premium: bool = False) -> list[VideoTemplate]:
    q = select(VideoTemplate)
    if not is_premium:
        q = q.where(VideoTemplate.is_premium == False)
    return list((await session.execute(q)).scalars().all())
