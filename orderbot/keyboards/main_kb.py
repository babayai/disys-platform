from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def create_main_kb(lang: str = "ru"):
    builder = ReplyKeyboardBuilder()
    
    if lang == "uz":
        builder.row(KeyboardButton(text="📦 Buyurtmalar"))
        builder.row(KeyboardButton(text="🤖 AI Konsultant"))
    else:
        builder.row(KeyboardButton(text="📦 Закупки"))
        builder.row(KeyboardButton(text="🤖 ИИ Консультант"))
        
    return builder.as_markup(resize_keyboard=True)