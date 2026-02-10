from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

# --- КОНСТАНТЫ КНОПОК ---
BTN_CREATE_REQUEST = "➕ Новая заявка"
BTN_MY_REQUESTS = "📋 Мои заявки"
BTN_BACK_MENU = "⬅️ В меню"
BTN_STEP_BACK = "🔙 Назад"
BTN_NO_LINK = "⛔️ Нет ссылки"
BTN_CONFIRM = "✅ Отправить заявку"
BTN_CANCEL = "❌ Отменить"

# --- ГЛАВНОЕ МЕНЮ ---
def create_order_menu():
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text=BTN_CREATE_REQUEST), KeyboardButton(text=BTN_MY_REQUESTS))
    builder.row(KeyboardButton(text=BTN_BACK_MENU))
    return builder.as_markup(resize_keyboard=True)

# --- КНОПКА НАЗАД ---
def create_back_kb():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=BTN_STEP_BACK)]], resize_keyboard=True)

# --- КАТЕГОРИИ ---
def create_category_kb():
    cats = ["💻 IT", "🏢 Офис", "🛠 Стройка", "📢 Маркетинг", "🛒 Хозтовары", "📝 Услуги"]
    builder = ReplyKeyboardBuilder()
    for c in cats: builder.button(text=c)
    builder.adjust(2)
    builder.row(KeyboardButton(text=BTN_STEP_BACK))
    return builder.as_markup(resize_keyboard=True)

# --- ПОСТАВЩИКИ (Inline) ---
def create_suppliers_kb(suppliers):
    builder = InlineKeyboardBuilder()
    for s in suppliers: 
        builder.button(text=s.name, callback_data=f"sup_select_{s.id}")
    builder.button(text="➕ Добавить нового", callback_data="sup_add_new")
    builder.adjust(1)
    return builder.as_markup()

# --- ДОСТАВКА ---
def create_delivery_kb():
    builder = ReplyKeyboardBuilder()
    builder.button(text="🚚 Нужна")
    builder.button(text="🏃 Не нужна")
    builder.row(KeyboardButton(text=BTN_STEP_BACK))
    return builder.as_markup(resize_keyboard=True)

# --- КОЛИЧЕСТВО (Пресеты) ---
def create_quantity_kb():
    builder = ReplyKeyboardBuilder()
    presets = ["1", "2", "3", "4", "5", "10", "20", "50", "100"]
    for p in presets:
        builder.button(text=p)
    builder.adjust(3)
    builder.row(KeyboardButton(text=BTN_STEP_BACK))
    return builder.as_markup(resize_keyboard=True)

# --- НОВОЕ: ЕДИНИЦЫ ИЗМЕРЕНИЯ ---
def create_unit_kb():
    builder = ReplyKeyboardBuilder()
    units = ["шт", "кг", "л", "упак", "м", "компл"]
    for u in units:
        builder.button(text=u)
    builder.adjust(3)
    builder.row(KeyboardButton(text=BTN_STEP_BACK))
    return builder.as_markup(resize_keyboard=True)

# --- ВАЛЮТА ---
def create_currency_kb():
    builder = ReplyKeyboardBuilder()
    builder.button(text="🇺🇿 UZS")
    builder.button(text="💵 USD")
    builder.row(KeyboardButton(text=BTN_STEP_BACK))
    return builder.as_markup(resize_keyboard=True)

# --- ССЫЛКА ---
def create_link_kb():
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text=BTN_NO_LINK))
    builder.row(KeyboardButton(text=BTN_STEP_BACK))
    return builder.as_markup(resize_keyboard=True)

# --- ПОДТВЕРЖДЕНИЕ ---
def create_confirm_kb():
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text=BTN_CONFIRM))
    builder.row(KeyboardButton(text=BTN_CANCEL))
    return builder.as_markup(resize_keyboard=True)

# --- АДМИН ПАНЕЛЬ ---
def create_admin_decision_kb(oid):
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Одобрить", callback_data=f"order_approve_{oid}")
    builder.button(text="❌ Отклонить", callback_data=f"order_reject_{oid}")
    return builder.as_markup()