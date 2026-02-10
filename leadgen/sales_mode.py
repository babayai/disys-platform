import logging
from aiogram import Router, F, Bot
from aiogram.filters import StateFilter, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, 
    ReplyKeyboardMarkup, 
    KeyboardButton,
    ReplyKeyboardRemove
)

from sales_service import SalesService
from sheets_service import sheets_service
from config import config
from keyboards.sales_kb import create_spheres_kb, create_back_kb
from keyboards.main_kb import create_main_kb

router = Router()
logger = logging.getLogger(__name__)

class SalesFSM(StatesGroup):
    sphere = State()
    custom_sphere = State()
    budget = State()
    contact = State()
    analysis_contact = State() # Отдельное состояние для анализа

# --- Клавиатура Тарифов ---
def get_budget_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚀 Старт ($100)"), KeyboardButton(text="💼 Бизнес ($500)")],
            [KeyboardButton(text="💎 Под проект (VIP)"), KeyboardButton(text="⬅️ Назад")]
        ],
        resize_keyboard=True, one_time_keyboard=True
    )

# --- Клавиатура Контакта ---
def get_contact_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Отправить мой номер", request_contact=True)],
            [KeyboardButton(text="⬅️ Назад")]
        ],
        resize_keyboard=True, one_time_keyboard=True
    )

# --- Старт ---
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 **Вас приветствует Disys Syndicate!**\n\n"
        "Мы автоматизируем бизнес в Ташкенте.\n"
        "Выберите, что вас интересует:",
        reply_markup=create_main_kb(),
        parse_mode="Markdown"
    )

# ==========================================
# 🌪 ВОРОНКА 1: ПРОДАЖА (Оставить заявку)
# ==========================================

@router.message(F.text == "🚀 Оставить заявку")
async def start_sales(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "💼 **Настройка системы продаж**\n\n"
        "Выберите сферу вашего бизнеса, чтобы мы подобрали решение:",
        reply_markup=create_spheres_kb(),
        parse_mode="Markdown"
    )
    await state.set_state(SalesFSM.sphere)

@router.message(StateFilter(SalesFSM.sphere))
async def process_sphere(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await cmd_start(message, state)
        return

    selected_sphere = message.text
    if message.text == "✨ ДРУГАЯ ✍️":
        await message.answer("✍️ **Напишите вашу сферу:**", reply_markup=create_back_kb())
        await state.set_state(SalesFSM.custom_sphere)
        return

    await state.update_data(sphere=selected_sphere)
    await show_tariffs(message, state)

@router.message(StateFilter(SalesFSM.custom_sphere))
async def process_custom_sphere(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await start_sales(message, state)
        return
    await state.update_data(sphere=message.text)
    await show_tariffs(message, state)

async def show_tariffs(message: Message, state: FSMContext):
    # Текст с обоснованием цены
    text = (
        "💰 **Выберите подходящий тариф:**\n\n"
        "🚀 **СТАРТ ($100)**\n"
        "• Имиджевый сайт (Landing Page)\n"
        "• Базовый Telegram-бот (Визитка)\n"
        "✅ *Идеально для быстрого запуска.*\n\n"
        "💼 **БИЗНЕС ($500)**\n"
        "• Сайт + Интернет-магазин в Telegram\n"
        "• Лидген-бот (Сбор заявок)\n"
        "• CRM-таблица Google\n"
        "✅ *Полноценная система продаж.*\n\n"
        "💎 **VIP (Индивидуально)**\n"
        "• Сложные интеграции (1C, AmoCRM)\n"
        "• Нестандартные решения."
    )
    await message.answer(text, reply_markup=get_budget_kb(), parse_mode="Markdown")
    await state.set_state(SalesFSM.budget)

@router.message(StateFilter(SalesFSM.budget))
async def process_budget(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await message.answer("💼 Выберите сферу:", reply_markup=create_spheres_kb())
        await state.set_state(SalesFSM.sphere)
        return

    await state.update_data(budget=message.text)
    await message.answer(
        "📞 **Почти готово!**\n\nОставьте номер телефона для связи с менеджером.", 
        reply_markup=get_contact_kb(), 
        parse_mode="Markdown"
    )
    await state.set_state(SalesFSM.contact)

# ==========================================
# 🔍 ВОРОНКА 2: БЕСПЛАТНЫЙ АНАЛИЗ
# ==========================================

@router.message(F.text == "📊 Бесплатный анализ бизнеса")
async def start_analysis(message: Message, state: FSMContext):
    await state.clear()
    await state.update_data(sphere="Audit Request", budget="FREE AUDIT")
    
    await message.answer(
        "📊 **Бесплатный разбор вашего бизнеса**\n\n"
        "Мы проанализируем ваши процессы и подскажем, где вы теряете деньги и как это исправить автоматизацией.\n\n"
        "📞 **Оставьте номер телефона, чтобы мы связались для консультации:**",
        reply_markup=get_contact_kb(),
        parse_mode="Markdown"
    )
    await state.set_state(SalesFSM.analysis_contact)

# ==========================================
# ✅ ФИНАЛ (Общий обработчик контактов)
# ==========================================

@router.message(StateFilter(SalesFSM.contact, SalesFSM.analysis_contact), F.contact | F.text)
async def finish_all(message: Message, state: FSMContext, bot: Bot):
    if message.text == "⬅️ Назад":
        # Если пришли из анализа - назад в главное меню
        current_state = await state.get_state()
        if current_state == SalesFSM.analysis_contact:
             await cmd_start(message, state)
        else:
             await show_tariffs(message, state) # Если из продаж - назад к тарифам
        return

    data = await state.get_data()
    sphere = data.get('sphere', 'Не указано')
    budget = data.get('budget', 'Не указано')
    
    user = message.from_user
    phone = message.contact.phone_number if message.contact else message.text

    # Разные ответы в зависимости от услуги
    if budget == "FREE AUDIT":
        response_text = "✅ **Заявка на анализ принята!**\nМы свяжемся с вами в течение 24 часов."
    else:
        response_text = "✅ **Заявка принята!**\nКоманда Disys свяжется с вами для обсуждения проекта."

    await message.answer(response_text, reply_markup=create_main_kb(), parse_mode="Markdown")

    # Отправка данных (БД + Таблицы + Админ)
    try:
        # БД
        lead_id = await SalesService.create_lead(
            user_id=user.id, username=user.username, full_name=user.full_name,
            phone=phone, sphere=sphere, budget=budget
        )
        
        # Таблицы (Форматируем для красоты)
        sheet_info = f"{budget} | {phone}"
        await sheets_service.add_lead(
            lead_id=lead_id if lead_id else "DB_ERR",
            user_id=user.id, username=user.username,
            sphere=sphere, budget=sheet_info
        )

        # Админ
        admin_msg = (
            f"🔥 **НОВАЯ ЗАЯВКА (#{lead_id})**\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"👤 **Имя:** {user.full_name}\n"
            f"📱 **Тел:** `{phone}`\n"
            f"🔗 **Юзер:** @{user.username}\n\n"
            f"🎯 **Цель:** {sphere}\n"
            f"💰 **Тариф:** {budget}"
        )
        
        for admin_id in config.ADMIN_IDS:
            try:
                await bot.send_message(admin_id, admin_msg, parse_mode="Markdown")
            except Exception as e:
                logger.error(f"Err admin: {e}")

    except Exception as e:
        logger.error(f"CRITICAL ERROR: {e}")

    await state.clear()
