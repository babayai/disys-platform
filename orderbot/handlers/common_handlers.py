import logging
from aiogram import Router, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from sqlalchemy import select

from database.engine import session_maker
from database.models import User
from keyboards.main_kb import create_main_kb

router = Router()
logger = logging.getLogger(__name__)

# Состояние для выбора языка
class LangFSM(StatesGroup):
    choosing = State()

def get_lang_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🇷🇺 Русский"), KeyboardButton(text="🇺🇿 O'zbekcha")]
    ], resize_keyboard=True, one_time_keyboard=True)

@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    tg_user = message.from_user
    logger.info(f"👤 START: {tg_user.id} (@{tg_user.username})")

    async with session_maker() as session:
        # Проверяем, есть ли юзер в базе
        result = await session.execute(select(User).where(User.user_id == tg_user.id))
        user = result.scalar_one_or_none()

        if user:
            # Если есть, сразу показываем меню на его языке
            await message.answer(
                f"👋 С возвращением, {tg_user.first_name}!" if user.language == 'ru' else f"👋 Xush kelibsiz, {tg_user.first_name}!",
                reply_markup=create_main_kb(user.language)
            )
        else:
            # Если нет, начинаем регистрацию с выбора языка
            await message.answer(
                "🌍 Выберите язык / Tilni tanlang:",
                reply_markup=get_lang_kb()
            )
            await state.set_state(LangFSM.choosing)

@router.message(LangFSM.choosing, F.text.in_({"🇷🇺 Русский", "🇺🇿 O'zbekcha"}))
async def language_chosen(message: types.Message, state: FSMContext):
    tg_user = message.from_user
    selected_lang = "ru" if message.text == "🇷🇺 Русский" else "uz"
    
    async with session_maker() as session:
        # Регистрируем нового пользователя
        new_user = User(
            user_id=tg_user.id,
            username=tg_user.username,
            full_name=tg_user.full_name or "User",
            language=selected_lang,
        )
        session.add(new_user)
        await session.commit()

    await state.clear()

    # Показываем главное меню
    if selected_lang == "uz":
        await message.answer("✅ Til o'rnatildi. Quyidagi menyudan foydalaning:", reply_markup=create_main_kb("uz"))
    else:
        await message.answer("✅ Язык установлен. Используйте меню ниже:", reply_markup=create_main_kb("ru"))