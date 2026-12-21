from datetime import datetime, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Payment, Subscription, User


class PaymentService:
    async def record_pending(self, session: AsyncSession, user: User, amount: int, currency: str = "UZS") -> Payment:
        payment = Payment(user_id=user.id, provider="telegram", amount=amount, currency=currency, status="pending")
        session.add(payment)
        await session.commit()
        await session.refresh(payment)
        return payment

    async def confirm(self, session: AsyncSession, payment_id: int, provider_payment_id: str, days: int = 30) -> bool:
        payment = await session.get(Payment, payment_id)
        if not payment or payment.status == "completed":
            return False
        payment.status = "completed"
        payment.provider_payment_id = provider_payment_id
        user = await session.get(User, payment.user_id)
        base = user.premium_until if user.is_premium and user.premium_until and user.premium_until > datetime.utcnow() else datetime.utcnow()
        user.is_premium = True
        user.premium_until = base + timedelta(days=days)
        session.add(Subscription(user_id=user.id, starts_at=datetime.utcnow(), ends_at=user.premium_until))
        await session.commit()
        return True
