from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🎂 Tabrik yaratish")],
        [KeyboardButton(text="🖼 Rasmli tabrik"), KeyboardButton(text="🎙 Ovozli tabrik")],
        [KeyboardButton(text="🎬 Video tabrik")],
        [KeyboardButton(text="❤️ Sevimlilar"), KeyboardButton(text="📚 Mening tabriklarim")],
        [KeyboardButton(text="⭐ Premium")],
        [KeyboardButton(text="ℹ️ Bot haqida", ), KeyboardButton(text="📞 Yordam")],
    ], resize_keyboard=True)


def category_keyboard(categories: list) -> InlineKeyboardMarkup:
    rows = []
    for category in categories:
        rows.append([InlineKeyboardButton(text=f"{category.emoji} {category.name}", callback_data=f"cat:{category.slug}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def style_keyboard() -> InlineKeyboardMarkup:
    styles = ["samimiy", "professional", "romantik", "hazilomuz", "taʼsirli", "rasmiy", "oilaviy", "sheʼriy"]
    rows = [[InlineKeyboardButton(text=s.capitalize(), callback_data=f"style:{s}")] for s in styles]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def length_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Qisqa", callback_data="length:short"),
        InlineKeyboardButton(text="Uzun", callback_data="length:long"),
    ]])


def result_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🔄 Boshqa variant", callback_data="result:another"),
        InlineKeyboardButton(text="🖼 Rasm", callback_data="result:image"),
    ], [
        InlineKeyboardButton(text="🎙 Ovoz", callback_data="result:voice"),
        InlineKeyboardButton(text="🎬 Video", callback_data="result:video"),
    ], [InlineKeyboardButton(text="❤️ Sevimlilar", callback_data="result:favorite")]])
