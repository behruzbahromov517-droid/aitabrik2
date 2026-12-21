import random
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import GreetingTemplate, Category


STYLE_NAMES = {"samimiy":"samimiy", "professional":"professional", "romantik":"romantik", "hazilomuz":"hazilomuz", "taʼsirli":"taʼsirli", "rasmiy":"rasmiy", "oilaviy":"oilaviy", "sheʼriy":"sheʼriy"}


class GreetingGenerator:
    async def generate(self, session: AsyncSession, category_slug: str, name: str, relationship: str,
                       style: str = "samimiy", length: str = "short", wishes: str = "") -> str:
        try:
            category = await session.scalar(select(Category).where(Category.slug == category_slug))
        except AttributeError:
            category = None

        templates = (await session.execute(select(GreetingTemplate).where(
            GreetingTemplate.category_id == category.id,
            GreetingTemplate.style == style,
            GreetingTemplate.length == length,
            GreetingTemplate.is_active == True,
        ))).scalars().all() if category else []

        if not templates:
            templates = (await session.execute(select(GreetingTemplate).where(
                GreetingTemplate.category_id == category.id,
                GreetingTemplate.is_active == True,
            ))).scalars().all() if category else []

        if templates:
            base = random.choice(templates).text
        else:
            base = "{name}, ushbu muborak kun bilan samimiy muborakbod etaman! Hayotingiz baxt, sog‘lik va muvaffaqiyat bilan to‘lsin."

        name = (name or "aziz inson").strip()
        text = base.replace("{name}", name)
        if relationship:
            text = f"{relationship.capitalize()} {name} uchun: {text}"
        if wishes:
            text += f"\nTilak: {wishes.strip()}"
        if length == "long" and len(text) < 260:
            text += "\nHar bir yangi kun sizga umid, tinchlik va insoniy mehrni olib kelsin. Orzularingizga ishonib, ularga sabr va qat'iyat bilan intiling."
        return text.strip()
