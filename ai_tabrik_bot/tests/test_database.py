import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from database.models import Base, User


@pytest.mark.asyncio
async def test_create_and_get_user(tmp_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_maker = async_sessionmaker(engine, expire_on_commit=False)
    async with session_maker() as session:
        user = User(telegram_id=123456, username="test", full_name="Test User")
        session.add(user)
        await session.commit()
        await session.refresh(user)
        assert user.telegram_id == 123456
    await engine.dispose()
