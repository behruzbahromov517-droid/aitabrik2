from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def admin_menu() -> InlineKeyboardMarkup:
    items = [
        ("📊 Statistika", "admin:stats"), ("👥 Foydalanuvchilar", "admin:users"),
        ("💎 Premium boshqaruvi", "admin:premium"), ("🎉 Tabrik kategoriyalari", "admin:categories"),
        ("📝 Tabrik shablonlari", "admin:templates"), ("🖼 Rasm dizaynlari", "admin:images"),
        ("🎬 Video shablonlari", "admin:videos"), ("🎙 Audio boshqaruvi", "admin:audio"),
        ("📢 Reklama yuborish", "admin:broadcast"), ("📩 Xabar yuborish", "admin:message"),
        ("🚫 Bloklangan foydalanuvchilar", "admin:blocked"), ("⚙️ Bot sozlamalari", "admin:settings"),
        ("📈 Faollik statistikasi", "admin:activity"),
    ]
    rows = [[InlineKeyboardButton(text=text, callback_data=data)] for text, data in items]
    return InlineKeyboardMarkup(inline_keyboard=rows)
