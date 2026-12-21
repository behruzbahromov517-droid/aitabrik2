import os
import logging
from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile, LabeledPrice

from config.settings import settings
from database.session import SessionLocal
from database.queries import get_or_create_user, is_blocked, has_premium, daily_usage
from database.models import GreetingHistory, Favorite, User
from database.seed import seed_database
from bot.states.flows import GreetingFlow
from bot.keyboards.main import main_menu, category_keyboard, style_keyboard, length_keyboard, result_keyboard
from services.template_service import list_categories
from services.greeting_generator import GreetingGenerator
from services.image_generator import ImageGenerator
from services.voice_generator import VoiceGenerator
from services.video_generator import VideoGenerator
from services.file_service import FileService
from services.payment_service import PaymentService

router = Router()


async def start_flow(message: Message, state: FSMContext, mode: str = "text"):
    await state.clear()
    await state.set_state(GreetingFlow.choosing_category)
    await state.update_data(output_mode=mode)
    async with SessionLocal() as session:
        categories = await list_categories(session)
    await message.answer("🎉 Tabrik kategoriyasini tanlang:", reply_markup=category_keyboard(categories))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    async with SessionLocal() as session:
        await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
        await seed_database(session)
    await message.answer("🎉 <b>AI TABRIK BOT</b>ga xush kelibsiz!", reply_markup=main_menu(), parse_mode="HTML")


@router.message(F.text == "🎂 Tabrik yaratish")
async def create_text(message: Message, state: FSMContext):
    await start_flow(message, state, "text")


@router.message(F.text == "🖼 Rasmli tabrik")
async def create_image(message: Message, state: FSMContext):
    await start_flow(message, state, "image")


@router.message(F.text == "🎙 Ovozli tabrik")
async def create_voice(message: Message, state: FSMContext):
    await start_flow(message, state, "voice")


@router.message(F.text == "🎬 Video tabrik")
async def create_video(message: Message, state: FSMContext):
    await start_flow(message, state, "video")


@router.callback_query(F.data.startswith("cat:"))
async def choose_category(call: CallbackQuery, state: FSMContext):
    category = call.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(GreetingFlow.entering_name)
    await call.message.edit_text("✍️ Tabrik kimga mo‘ljallangan? Foydalanuvchining ismini yozing:")
    await call.answer()


@router.message(GreetingFlow.entering_name)
async def enter_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await message.answer("Iltimos, 2–100 belgidan iborat ism kiriting.")
        return
    await state.update_data(name=name)
    await state.set_state(GreetingFlow.entering_relationship)
    await message.answer("👥 Qaysi munosabat bilan? Masalan: do‘st, onam, ustoz, hamkasb:")


@router.message(GreetingFlow.entering_relationship)
async def enter_relationship(message: Message, state: FSMContext):
    relationship = message.text.strip()
    if len(relationship) > 100:
        await message.answer("Munosabat matni 100 belgidan oshmasligi kerak.")
        return
    await state.update_data(relationship=relationship)
    await state.set_state(GreetingFlow.choosing_style)
    await message.answer("🎨 Tabrik uslubini tanlang:", reply_markup=style_keyboard())


@router.callback_query(GreetingFlow.choosing_style, F.data.startswith("style:"))
async def choose_style(call: CallbackQuery, state: FSMContext):
    await state.update_data(style=call.data.split(":", 1)[1])
    await state.set_state(GreetingFlow.choosing_length)
    await call.message.edit_text("📏 Tabrik uzunligini tanlang:", reply_markup=length_keyboard())
    await call.answer()


@router.callback_query(GreetingFlow.choosing_length, F.data.startswith("length:"))
async def choose_length(call: CallbackQuery, state: FSMContext):
    await state.update_data(length=call.data.split(":", 1)[1])
    await state.set_state(GreetingFlow.entering_wishes)
    await call.message.edit_text("✨ Qo‘shimcha tilak bormi? Bo‘lmasa ‘yo‘q’ deb yozing:")
    await call.answer()


@router.message(GreetingFlow.entering_wishes)
async def enter_wishes(message: Message, state: FSMContext):
    wishes = "" if message.text.strip().lower() in {"yo‘q", "yoq", "-"} else message.text.strip()
    if len(wishes) > 300:
        await message.answer("Qo‘shimcha tilak 300 belgidan oshmasligi kerak.")
        return
    await state.update_data(wishes=wishes)
    await generate_and_reply(message, state)


async def generate_and_reply(message: Message, state: FSMContext):
    data = await state.get_data()
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
        premium = await has_premium(session, user)
        used = await daily_usage(session, user.id)
        limit = settings.premium_daily_limit if premium else settings.free_daily_limit
        if used >= limit:
            await message.answer("Kunlik limit tugadi. Premium bilan limit kengayadi yoki ertaga yana urinib ko‘ring.")
            await state.clear()
            return
        text = await GreetingGenerator().generate(session, data["category"], data["name"], data["relationship"], data["style"], data["length"], data["wishes"])
        history = GreetingHistory(user_id=user.id, recipient_name=data["name"], greeting_text=text,
                                  format=data.get("output_mode", "text"), category_id=None)
        session.add(history)
        await session.commit()
        await session.refresh(history)
        await state.update_data(greeting=text, history_id=history.id)
        await state.set_state(GreetingFlow.ready)

    await message.answer(text, reply_markup=result_keyboard())


@router.callback_query(GreetingFlow.ready, F.data.startswith("result:"))
async def result_action(call: CallbackQuery, state: FSMContext):
    action = call.data.split(":", 1)[1]
    data = await state.get_data()
    text = data["greeting"]
    name = data["name"]

    if action == "another":
        await generate_and_reply(call.message, state)
        await call.answer()
        return

    try:
        if action == "image":
            path = await ImageGenerator(settings.storage_path).create(name, text, "telegram", data["category"])
            await call.message.answer_photo(FSInputFile(path), caption="🖼 Sizning rasmli tabrikingiz")
        elif action == "voice":
            path = await VoiceGenerator(settings.tts_enabled).create(text, os.path.join(settings.storage_path, "audio", f"voice_{call.from_user.id}.wav"))
            await call.message.answer_voice(FSInputFile(path), caption="🎙 Sizning ovozli tabrikingiz")
        elif action == "video":
            async with SessionLocal() as session:
                user = await get_or_create_user(session, call.from_user.id, call.from_user.username, call.from_user.full_name)
                if not await has_premium(session, user):
                    await call.answer("Video yaratish Premium imkoniyatidir.", show_alert=True)
                    return
            if not settings.video_enabled:
                await call.answer("Video yaratish hozir o‘chirilgan.", show_alert=True)
                return
            path = await VideoGenerator(settings.storage_path).create(name, text, "720p", True)
            await call.message.answer_video(FSInputFile(path), caption="🎬 Sizning video tabrikingiz")
        elif action == "favorite":
            async with SessionLocal() as session:
                user = await get_or_create_user(session, call.from_user.id, call.from_user.username, call.from_user.full_name)
                session.add(Favorite(user_id=user.id, history_id=data["history_id"]))
                await session.commit()
            await call.answer("Sevimlilarga qo‘shildi!", show_alert=True)
    except Exception as exc:
        logging.exception("Media generation failed")
        await call.message.answer(f"❌ {str(exc) or 'Fayl yaratishda xatolik yuz berdi.'}")
    await call.answer()


@router.message(F.text == "📚 Mening tabriklarim")
async def history(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
        from sqlalchemy import select
        items = (await session.execute(select(GreetingHistory).where(GreetingHistory.user_id == user.id).order_by(GreetingHistory.created_at.desc()).limit(10))).scalars().all()
    if not items:
        await message.answer("Hozircha saqlangan tabriklar yo‘q.")
        return
    await message.answer("\n\n".join(f"{i+1}. {x.greeting_text}" for i, x in enumerate(items)))


@router.message(F.text == "❤️ Sevimlilar")
async def favorites(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
        from sqlalchemy import select
        from database.models import Favorite
        items = (await session.execute(select(GreetingHistory).join(Favorite, Favorite.history_id == GreetingHistory.id).where(Favorite.user_id == user.id).limit(10))).scalars().all()
    if not items:
        await message.answer("Sevimlilar ro‘yxati bo‘sh.")
    else:
        await message.answer("\n\n".join(x.greeting_text for x in items))


@router.message(F.text == "⭐ Premium")
async def premium(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
        premium_active = await has_premium(session, user)
    if premium_active:
        await message.answer(f"Siz Premium a’zosiz. Amal qilish muddati: {user.premium_until}")
        return
    if settings.telegram_provider_token:
        async with SessionLocal() as session:
            user = await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
            await PaymentService().record_pending(session, user, 4900000)
        await message.answer_invoice(title="AI TABRIK BOT Premium", description="30 kunlik Premium obuna", payload="premium_30",
                                    provider_token=settings.telegram_provider_token, currency="UZS",
                                    prices=[LabeledPrice(label="Premium 30 kun", amount=4900000)])
    else:
        await message.answer("Premium to‘lov provayderi hozir sozlanmagan. Admin bilan bog‘laning: /help")


@router.message(F.text == "ℹ️ Bot haqida")
async def about(message: Message):
    await message.answer("AI TABRIK BOT — o‘zbek tabriklarini matn, rasm, lokal ovoz va FFmpeg video ko‘rinishida yaratadigan professional platforma. Asosiy generator tashqi AI API ishlatmaydi.")


@router.message(F.text == "📞 Yordam")
@router.message(Command("help"))
async def help_text(message: Message):
    await message.answer("Tabrik yaratish uchun menyudan kerakli formatni tanlang. Ishlamasa botni /start orqali qayta ishga tushiring.")
