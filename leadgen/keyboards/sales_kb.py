from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def create_spheres_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛒 Маркетплейсы / E-com"), KeyboardButton(text="🏗 Строительство / Ремонт")],
            [KeyboardButton(text="🎓 Образование / Курсы"), KeyboardButton(text="🍔 Общепит / Доставка")],
            [KeyboardButton(text="💊 Медицина / Красота"), KeyboardButton(text="✨ ДРУГАЯ ✍️")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Выберите сферу бизнеса"
    )

def create_back_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="⬅️ Назад")]],
        resize_keyboard=True
    )
