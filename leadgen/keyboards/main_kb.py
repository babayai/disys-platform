from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def create_main_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚀 Оставить заявку")],
            [KeyboardButton(text="📊 Бесплатный анализ бизнеса")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие"
    )
