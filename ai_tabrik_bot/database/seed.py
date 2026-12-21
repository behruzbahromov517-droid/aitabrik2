from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Category, GreetingTemplate

CATEGORIES = [
("birthday", "Tug‘ilgan kun", "🎂"), ("wedding", "To‘y va nikoh", "💍"),
("love", "Sevgi va romantik tabriklar", "❤️"), ("mother", "Ona uchun", "🌸"),
("father", "Ota uchun", "👔"), ("brother", "Aka va uka uchun", "🤝"),
("sister", "Opa va singil uchun", "🌷"), ("friend", "Do‘stlar uchun", "🫶"),
("spouse", "Turmush o‘rtoq uchun", "💑"), ("children", "Farzandlar uchun", "🧒"),
("grandparents", "Bobo va buvi uchun", "👴"), ("relatives", "Qarindoshlar uchun", "👨‍👩‍👧"),
("graduation", "Bitiruv va diplom", "🎓"), ("teacher", "Ustoz va o‘qituvchilar uchun", "📚"),
("student", "O‘quvchilar uchun", "✏️"), ("university", "Talabalar uchun", "🏛️"),
("new_job", "Yangi ish uchun", "💼"), ("colleague", "Hamkasblar uchun", "🤝"),
("leader", "Rahbarlar uchun", "🏆"), ("achievement", "G‘alaba va yutuqlar uchun", "🥇"),
("ramadan", "Ramazon", "🌙"), ("eid_ramadan", "Ramazon hayiti", "🌙"),
("eid_adha", "Qurbon hayiti", "🕌"), ("new_year", "Yangi yil", "🎄"),
("navruz", "Navro‘z", "🌿"), ("independence", "Mustaqillik kuni", "🇺🇿"),
("profession", "Kasb bayramlari", "🛠️"), ("special", "Boshqa maxsus bayramlar", "✨")]

TEMPLATE_LINES = [
"{name}, tug‘ilgan kuningiz muborak bo‘lsin! Hayotingiz baxt, sog‘lik va muvaffaqiyat bilan to‘lsin.",
"Hurmatli {name}, sizni ulug‘langan bayram bilan samimiy muborakbod etaman.",
"Sevimli {name}, hayotingiz yorqin lahzalarga, qalbingiz ezgu tilaklarga to‘lsin!",
"{name}, muborak kuningiz bilan! Kelajak orzu va maqsadlaringizga to‘liq yetasiz deb tilayman."]


async def seed_database(session: AsyncSession) -> None:
    for slug, name, emoji in CATEGORIES:
        exists = await session.scalar(select(Category).where(Category.slug == slug))
        if not exists:
            session.add(Category(slug=slug, name=name, emoji=emoji, is_active=True))
    await session.commit()

    for slug, _, _ in CATEGORIES:
        category = await session.scalar(select(Category).where(Category.slug == slug))
        count = await session.scalar(select(Category.id).where(Category.id == category.id).limit(1))
        template_count = await session.scalar(select(GreetingTemplate.id).where(GreetingTemplate.category_id == category.id).limit(1))
        if template_count is None:
            for style in ("samimiy", "professional", "romantik", "hazilomuz", "taʼsirli", "rasmiy", "oilaviy", "sheʼriy"):
                for length in ("short", "long"):
                    text = TEMPLATE_LINES[(len(slug) + len(style) + len(length)) % len(TEMPLATE_LINES)]
                    session.add(GreetingTemplate(category_id=category.id, style=style, length=length, text=text))
    await session.commit()
