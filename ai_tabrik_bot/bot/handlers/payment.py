from aiogram import Router
from aiogram.types import PreCheckoutQuery, Message
from sqlalchemy import select

from database.session import SessionLocal
from database.models import Payment
from database.queries import get_or_create_user
from services.payment_service import PaymentService

router = Router()


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@router.message(lambda message: message.successful_payment is not None)
async def successful_payment(message: Message):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username, message.from_user.full_name)
        payment = (await session.execute(select(Payment).where(Payment.user_id == user.id, Payment.status == "pending").order_by(Payment.id.desc()))).scalar_one_or_none()
        if payment:
            await PaymentService().confirm(session, payment.id, message.successful_payment.telegram_payment_charge_id)
            await message.answer("To‘lov tasdiqlandi. Premium faollashtirildi!", reply_markup=None)
