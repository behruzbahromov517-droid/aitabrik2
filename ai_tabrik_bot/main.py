import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import PreCheckoutQuery, Message
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config.settings import settings
from config.logging import setup_logging
from database.session import init_db, SessionLocal
from database.seed import seed_database
from bot.handlers.user import router as user_router
from bot.handlers.payment import router as payment_router
from admin.handlers import router as admin_router
from bot.middlewares.access import AccessMiddleware
from services.file_service import FileService


dp = Dispatcher()


def register_routers() -> None:
    dp.message.middleware(AccessMiddleware())
    dp.callback_query.middleware(AccessMiddleware())
    dp.include_router(user_router)
    dp.include_router(payment_router)
    dp.include_router(admin_router)


async def cleanup_files() -> None:
    removed = FileService(settings.storage_path).cleanup_old(days=2)
    logging.info("Temporary files cleaned: %s", removed)


async def on_startup(bot: Bot) -> None:
    await init_db()
    async with SessionLocal() as session:
        await seed_database(session)
    scheduler = AsyncIOScheduler()
    scheduler.add_job(cleanup_files, "interval", hours=12)
    scheduler.start()
    bot_info = await bot.get_me()
    logging.info("Bot started: @%s", bot_info.username)


@dp.errors()
async def global_error(event):
    logging.exception("Unhandled Telegram update error", exc_info=event.exception)


async def main() -> None:
    setup_logging(settings.log_level)
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN .env faylida belgilanmagan.")
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    register_routers()
    await on_startup(bot)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
