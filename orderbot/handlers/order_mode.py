import logging
import asyncio
from aiogram import Router, F, Bot
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from config import config
from services.order_service import OrderService
from services.sheets_service import sheets_service
from keyboards.order_kb import (
    create_order_menu, create_category_kb, create_suppliers_kb,
    create_delivery_kb, create_back_kb, create_currency_kb, 
    create_admin_decision_kb, create_quantity_kb, create_link_kb, 
    create_confirm_kb, create_unit_kb,
    BTN_CREATE_REQUEST, BTN_MY_REQUESTS, BTN_BACK_MENU, BTN_STEP_BACK,
    BTN_NO_LINK, BTN_CONFIRM, BTN_CANCEL
)
from keyboards.main_kb import create_main_kb

router = Router()
logger = logging.getLogger(__name__)

# ==========================================
# 🏁 МАШИНА СОСТОЯНИЙ (FSM)
# ==========================================
class OrderFSM(StatesGroup):
    category = State()          
    choosing_supplier = State() 
    new_sup_name = State()
    new_sup_contact = State()
    item_name = State()         
    delivery = State()          
    quantity = State()
    unit = State()       
    price = State()
    currency = State()
    link = State()
    confirmation = State() 

class AdminFSM(StatesGroup):
    waiting_for_reason = State()

# ==========================================
# 🛠 ФОНОВЫЕ ЗАДАЧИ
# ==========================================
async def _notify_admins_task(bot: Bot, order, data, total_sum):
    if not config.ADMIN_IDS: return
    qty_str = f"{data['quantity']} {data.get('unit', 'шт')}"
    msg = (
        f"🔔 **НОВАЯ ЗАЯВКА #{order.id}**\n"
        f"➖➖➖➖➖➖➖➖\n"
        f"👤 **Инициатор:** @{order.username}\n"
        f"🏢 **Категория:** {data['category']}\n"
        f"📦 **Товар:** {data['item_name']}\n"
        f"🔢 **Кол-во:** {qty_str}\n"
        f"💰 **Цена:** {data['price']:,.0f} {data['currency']}\n"
        f"💵 **ИТОГО:** {total_sum:,.0f} {data['currency']}\n"
        f"🏭 **Поставщик:** {data['supplier_name']}\n"
        f"➖➖➖➖➖➖➖➖\n"
        f"🔗 **Ссылка:** {order.link}"
    )
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(admin_id, msg, reply_markup=create_admin_decision_kb(order.id))
        except Exception as e:
            logger.error(f"Не удалось отправить уведомление админу {admin_id}: {e}")

# ==========================================
# 🔙 НАВИГАЦИЯ
# ==========================================
@router.message(StateFilter(OrderFSM), F.text == BTN_STEP_BACK)
async def process_order_back(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state == OrderFSM.category.state:
        await state.clear()
        await message.answer("Меню заявок:", reply_markup=create_order_menu())
    elif current_state == OrderFSM.unit.state:
        await state.set_state(OrderFSM.quantity)
        await message.answer("🔢 Введите количество:", reply_markup=create_quantity_kb())
    elif current_state == OrderFSM.currency.state:
        await state.set_state(OrderFSM.price)
        await message.answer("💰 Цена за единицу:", reply_markup=create_back_kb())
    elif current_state == OrderFSM.confirmation.state:
        await state.set_state(OrderFSM.link)
        await message.answer("🔗 Ссылка на товар:", reply_markup=create_link_kb())
    else:
        await state.clear()
        await message.answer("Отмена оформления.", reply_markup=create_order_menu())

@router.message(F.text.in_({"📦 Закупки", "📦 Buyurtmalar"})) 
async def open_order_menu(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🔧 **Управление закупками**", reply_markup=create_order_menu())

@router.message(F.text == BTN_CREATE_REQUEST)
async def start_order_process(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(OrderFSM.category)
    await message.answer("📂 Категория расходов:", reply_markup=create_category_kb())

# ==========================================
# 📝 ПРОЦЕСС ОФОРМЛЕНИЯ
# ==========================================
@router.message(StateFilter(OrderFSM.category))
async def process_category(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    await state.update_data(category=message.text)
    suppliers = await OrderService.get_all_suppliers()
    await message.answer("🏭 Выберите поставщика:", reply_markup=create_suppliers_kb(suppliers))
    await state.set_state(OrderFSM.choosing_supplier)

@router.callback_query(StateFilter(OrderFSM.choosing_supplier), F.data.startswith("sup_"))
async def process_supplier_select(callback: CallbackQuery, state: FSMContext):
    if callback.data == "sup_add_new":
        await callback.message.answer("✍️ Введите название нового поставщика:", reply_markup=create_back_kb())
        await state.set_state(OrderFSM.new_sup_name)
    else:
        sup_id = int(callback.data.split("_")[2])
        sup = await OrderService.get_supplier(sup_id)
        if sup:
            await state.update_data(supplier_id=sup_id, supplier_name=sup.name)
            await callback.message.answer(f"✅ Выбран: **{sup.name}**\n📝 Что закупаем?", reply_markup=create_back_kb())
            await state.set_state(OrderFSM.item_name)
        else:
            await callback.answer("Ошибка поставщика", show_alert=True)
    await callback.answer()

@router.message(StateFilter(OrderFSM.item_name))
async def process_item(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    await state.update_data(item_name=message.text)
    await message.answer("🚚 Нужна доставка?", reply_markup=create_delivery_kb())
    await state.set_state(OrderFSM.delivery)

@router.message(StateFilter(OrderFSM.delivery))
async def process_delivery(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    delivery_needed = True if "Нужна" in message.text else False
    await state.update_data(delivery_needed=delivery_needed)
    await message.answer("🔢 Введите количество:", reply_markup=create_quantity_kb())
    await state.set_state(OrderFSM.quantity)

@router.message(StateFilter(OrderFSM.quantity))
async def process_qty(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    if not message.text.isdigit():
        await message.answer("⚠️ Пожалуйста, введите целое число!")
        return
    await state.update_data(quantity=int(message.text))
    await message.answer("📐 Выберите единицу измерения:", reply_markup=create_unit_kb())
    await state.set_state(OrderFSM.unit)

@router.message(StateFilter(OrderFSM.unit))
async def process_unit(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    await state.update_data(unit=message.text)
    await message.answer("💰 Цена за единицу (число):", reply_markup=create_back_kb())
    await state.set_state(OrderFSM.price)

@router.message(StateFilter(OrderFSM.price))
async def process_price(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    try:
        clean_price = message.text.replace(" ", "").replace(",", ".")
        price = float(clean_price)
        await state.update_data(price=price)
        await message.answer("💱 Валюта:", reply_markup=create_currency_kb())
        await state.set_state(OrderFSM.currency)
    except ValueError:
        await message.answer("⚠️ Введите корректную цену!")

@router.message(StateFilter(OrderFSM.currency))
async def process_currency(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    await state.update_data(currency=message.text)
    await message.answer("🔗 Ссылка / Фото:", reply_markup=create_link_kb())
    await state.set_state(OrderFSM.link)

@router.message(StateFilter(OrderFSM.link))
async def process_link_and_summary(message: Message, state: FSMContext):
    if message.text == BTN_STEP_BACK: return
    link_val = "-" if message.text == BTN_NO_LINK else message.text
    await state.update_data(link=link_val)
    data = await state.get_data()
    total = data['quantity'] * data['price']
    summary = (
        f"📋 **ПРОВЕРКА ДАННЫХ:**\n"
        f"➖➖➖➖➖➖➖➖\n"
        f"📦 **Товар:** {data['item_name']}\n"
        f"🔢 **Кол-во:** {data['quantity']} {data['unit']}\n"
        f"💰 **Цена:** {data['price']:,.0f} {data['currency']}\n"
        f"💵 **Сумма:** {total:,.0f} {data['currency']}\n"
        f"🏭 **Поставщик:** {data['supplier_name']}\n"
        f"🔗 **Ссылка:** {link_val}\n"
        f"➖➖➖➖➖➖➖➖\n"
        f"Всё верно?"
    )
    await message.answer(summary, reply_markup=create_confirm_kb())
    await state.set_state(OrderFSM.confirmation)

@router.message(StateFilter(OrderFSM.confirmation))
async def process_final_submission(message: Message, state: FSMContext):
    if message.text == BTN_CANCEL:
        await state.clear()
        await message.answer("❌ Заявка отменена.", reply_markup=create_order_menu())
        return
    if message.text == BTN_CONFIRM:
        data = await state.get_data()
        user = message.from_user
        total_sum = data['quantity'] * data['price']
        await message.answer("🚀 Отправляю...", reply_markup=create_order_menu())
        final_item_name = f"{data['item_name']} ({data['unit']})"
        try:
            order = await OrderService.create_internal_order(
                user.id, user.username, data['category'], data['supplier_id'], 
                final_item_name, data['quantity'], data['delivery_needed'], data['link']
            )
            asyncio.create_task(sheets_service.add_internal_order(
                order.id, user.id, user.username, data['category'], 
                data['supplier_name'], final_item_name, data['quantity'], 
                data['price'], data['currency'], data['delivery_needed'], data['link']
            ))
            asyncio.create_task(_notify_admins_task(message.bot, order, data, total_sum))
            await message.answer(f"✅ **Заявка #{order.id} на согласовании.**")
        except Exception as e:
            logger.error(f"Critical Order Error: {e}")
            await message.answer("❌ Ошибка сохранения.")
        await state.clear()
    else:
        await message.answer("Используйте кнопки снизу 👇")

# --- ЛОГИКА АДМИНИСТРАТОРА (Без изменений) ---
@router.callback_query(F.data.startswith("order_"))
async def admin_decision_start(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    action, o_id = parts[1], int(parts[2])
    if action == "approve":
        admin_name = callback.from_user.full_name
        updated_order = await OrderService.update_status(o_id, "approved", "OK")
        asyncio.create_task(sheets_service.update_order_status(str(o_id), "approved", admin_name, "Одобрено"))
        try:
            await callback.bot.send_message(updated_order.user_id, f"✅ **ЗАЯВКА #{o_id} ОДОБРЕНА!**\n👨‍💼 {admin_name}")
        except: pass
        await callback.message.edit_text(f"{callback.message.text}\n\n✅ **ОДОБРЕНО** ({admin_name})")
        await callback.answer()
    elif action == "reject":
        await state.update_data(reject_order_id=o_id, msg_id=callback.message.message_id, txt=callback.message.text)
        await state.set_state(AdminFSM.waiting_for_reason)
        await callback.message.answer("📝 **Укажите причину отказа:**")
        await callback.answer()

@router.message(StateFilter(AdminFSM.waiting_for_reason))
async def admin_reject_reason(message: Message, state: FSMContext):
    data = await state.get_data()
    o_id = data['reject_order_id']
    reason = message.text
    admin_name = message.from_user.full_name
    updated_order = await OrderService.update_status(o_id, "rejected", reason)
    asyncio.create_task(sheets_service.update_order_status(str(o_id), "rejected", admin_name, reason))
    try:
        await message.bot.send_message(updated_order.user_id, f"❌ **ЗАЯВКА #{o_id} ОТКЛОНЕНА**\n💬 {reason}")
    except: pass
    try:
        await message.bot.edit_message_text(chat_id=message.chat.id, message_id=data['msg_id'], text=f"{data['txt']}\n\n❌ **ОТКЛОНЕНО** ({admin_name})\n💬 {reason}")
    except: pass
    await message.answer("✅ Отказ зафиксирован.", reply_markup=create_order_menu())
    await state.clear()

@router.message(F.text == BTN_MY_REQUESTS)
async def my_orders(message: Message):
    orders = await OrderService.get_user_orders(message.from_user.id)
    if not orders:
        await message.answer("📭 Список ваших заявок пуст.")
        return
    res = "📂 **Ваши последние заявки:**\n\n"
    for o in orders:
        status_icon = "✅" if o.status == "approved" else "❌" if o.status == "rejected" else "⏳"
        res += f"🔹 **#{o.id}** {status_icon} | {o.item_name}\n"
    await message.answer(res)