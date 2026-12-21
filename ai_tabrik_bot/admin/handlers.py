import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from config.settings import settings
from database.session import SessionLocal
from database.queries import stats
from database.models import Category, BotSetting, User, AdminLog
from admin.keyboards import admin_menu
from admin.services import set_premium, cancel_premium, set_blocked
from bot.states.flows import BroadcastFlow, AdminCategoryFlow, AdminUserFlow

router = Router()


def is_admin(user_id: int) -> bool:
    return settings.super_admin_id != 0 and user_id == settings.super_admin_id


@router.message(Command("admin"))
async def admin_entry(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Bu panel faqat super admin uchundir.")
        return
    await message.answer("👑 SUPER ADMIN PANEL", reply_markup=admin_menu())


@router.callback_query(F.data.startswith("admin:"))
async def admin_actions(call: CallbackQuery, state: FSMContext):
    if not is_admin(call.from_user.id):
        await call.answer("Ruxsat yo‘q", show_alert=True)
        return
    action = call.data.split(":", 1)[1]
    async with SessionLocal() as session:
        if action == "stats":
            data = await stats(session)
            text = (f"📊 Statistika\nFoydalanuvchilar: {data['total_users']}\nBugun: {data['today_new']}\n"
                    f"Premium: {data['premium']}\nJami tabriklar: {data['greetings']}")
        elif action == "users":
            from sqlalchemy import select
            users = (await session.execute(select(User).order_by(User.created_at.desc()).limit(20))).scalars().all()
            text = "👥 So‘nggi foydalanuvchilar:\n" + "\n".join(f"{u.telegram_id} — @{u.username or '-'} — {'Premium' if u.is_premium else 'Free'}" for u in users)
        elif action == "categories":
            from sqlalchemy import select
            cats = (await session.execute(select(Category).order_by(Category.id))).scalars().all()
            text = "🎉 Kategoriyalar:\n" + "\n".join(f"{c.id}. {c.emoji} {c.name} ({c.slug})" for c in cats)
            text += "\n\nQo‘shish: /catadd slug | nom | emoji"
        elif action == "broadcast":
            await state.set_state(BroadcastFlow.entering_text)
            await call.message.answer("📢 Ommaviy xabarning matnini yuboring:")
            await call.answer()
            return
        elif action == "premium":
            text = "Premium boshqaruvi:\n/premiumadd TELEGRAM_ID 30\n/premiumcancel TELEGRAM_ID"
        elif action == "blocked":
            text = "Blok boshqaruvi:\n/block TELEGRAM_ID sabab\n/unblock TELEGRAM_ID"
        elif action == "templates":
            text = "📝 Shablonlar database orqali /catadd bilan kategoriya qo‘shiladi. Yangi shablonlar GreetingTemplate modeli va /docs orqali boshqariladi."
        elif action == "images":
            text = "🖼 Rasm dizayni real Pillow generatori ishlaydi. Maxsus JPG/PNG assetlarini assets/backgrounds ga yuklang."
        elif action == "videos":
            text = "🎬 Video generator FFmpeg yordamida ishlaydi. FFmpeg o‘rnatilganini tekshiring: ffmpeg -version"
        elif action == "audio":
            text = "🎙 Lokal TTS: pyttsx3. Windows SAPI5 ovozlarini sozlang. TTS_ENABLED=true .env parametri."
        elif action == "message":
            text = "Shaxsiy xabar: /msg TELEGRAM_ID matn"
        elif action == "settings":
            text = f"⚙️ Sozlamalar\nPremium: {settings.premium_enabled}\nTTS: {settings.tts_enabled}\nVideo: {settings.video_enabled}\nBoshqa sozlamalar .env orqali o‘zgaradi."
        elif action == "activity":
            data = await stats(session)
            text = f"📈 Faollik: {data['greetings']} ta yaratilgan tabrik, {data['today_new']} ta bugungi yangi foydalanuvchi."
        else:
            text = "Ushbu bo‘lim tayyor, batafsil buyruqlar yordamida boshqariladi."
    await call.message.answer(text)
    session.add(AdminLog(admin_id=call.from_user.id, action=f"admin_view_{action}"))
    await session.commit()
    await call.answer()


@router.message(BroadcastFlow.entering_text)
async def broadcast(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await state.clear()
        return
    text = message.text.strip()
    if len(text) > 4000:
        await message.answer("Xabar 4000 belgidan oshmasligi kerak.")
        return
    async with SessionLocal() as session:
        from sqlalchemy import select
        users = (await session.execute(select(User.telegram_id).where(User.is_active == True))).scalars().all()
    sent = 0
    for telegram_id in users:
        try:
            await message.bot.send_message(telegram_id, f"📢 <b>E’lon</b>\n{text}", parse_mode="HTML")
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            logging.exception("Broadcast failed for user %s", telegram_id)
    await state.clear()
    await message.answer(f"Xabar {sent} ta foydalanuvchiga yuborildi.")


@router.message(Command("catadd"))
async def add_category(message: Message):
    if not is_admin(message.from_user.id):
        return
    raw = message.text.partition(" ")[2]
    parts = [p.strip() for p in raw.split("|")]
    if len(parts) != 3:
        await message.answer("Format: /catadd slug | Nom | emoji")
        return
    async with SessionLocal() as session:
        exists = await session.scalar(__import__("sqlalchemy").select(Category).where(Category.slug == parts[0]))
        if exists:
            await message.answer("Bunday kategoriya mavjud.")
            return
        session.add(Category(slug=parts[0], name=parts[1], emoji=parts[2]))
        session.add(AdminLog(admin_id=message.from_user.id, action="category_add", target_type="category", target_id=parts[0]))
        await session.commit()
    await message.answer("Kategorya qo‘shildi.")


@router.message(Command("premiumadd"))
async def premium_add(message: Message):
    if not is_admin(message.from_user.id):
        return
    try:
        _, telegram_id, days = message.text.split()
        telegram_id, days = int(telegram_id), int(days)
    except ValueError:
        await message.answer("Format: /premiumadd TELEGRAM_ID kun")
        return
    async with SessionLocal() as session:
        ok = await set_premium(session, telegram_id, days, message.from_user.id)
    await message.answer("Premium berildi." if ok else "Foydalanuvchi topilmadi.")


@router.message(Command("premiumcancel"))
async def premium_cancel(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer("Format: /premiumcancel TELEGRAM_ID")
        return
    async with SessionLocal() as session:
        ok = await cancel_premium(session, int(parts[1]), message.from_user.id)
    await message.answer("Premium bekor qilindi." if ok else "Foydalanuvchi topilmadi.")


@router.message(Command("block"))
async def block_user(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.answer("Format: /block TELEGRAM_ID sabab")
        return
    async with SessionLocal() as session:
        ok = await set_blocked(session, int(parts[1]), True, message.from_user.id, parts[2] if len(parts) > 2 else "")
    await message.answer("Foydalanuvchi bloklandi." if ok else "Topilmadi.")


@router.message(Command("unblock"))
async def unblock_user(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) != 2:
        await message.answer("Format: /unblock TELEGRAM_ID")
        return
    async with SessionLocal() as session:
        ok = await set_blocked(session, int(parts[1]), False, message.from_user.id)
    await message.answer("Blokdan chiqarildi." if ok else "Topilmadi.")


@router.message(Command("msg"))
async def direct_message(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("Format: /msg TELEGRAM_ID matn")
        return
    try:
        await message.bot.send_message(int(parts[1]), parts[2])
        await message.answer("Xabar yuborildi.")
    except Exception as exc:
        await message.answer(f"Xabar yuborilmadi: {exc}")
