import asyncio
import logging
from contextlib import asynccontextmanager
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel

from aiogram import Bot, Dispatcher, Router
from aiogram.types import Message, WebAppInfo, MenuButtonWebApp
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.client.default import DefaultBotProperties

# --- LOCAL IMPORTS ---
from config import config
# ✅ ДОБАВЛЕНО: Banner
from database import engine, Base, AsyncSessionLocal, get_db, Merchant, Product, Order, Promocode, Banner
from sync import sync_google_to_db
from sheets_service import sheets_service

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("StoreBox")

# --- МОДЕЛИ ДАННЫХ ---
class OrderItem(BaseModel):
    product_id: int
    name: str
    price: int
    quantity: int

class OrderCreate(BaseModel):
    merchant_id: int
    user_id: int
    username: str
    phone: str
    items: List[OrderItem]
    total_price: int
    payment_method: str
    delivery_type: str
    comment: Optional[str] = ""
    lat: Optional[float] = None
    lon: Optional[float] = None

class PromoCheck(BaseModel):
    code: str

class WishlistToggle(BaseModel):
    user_id: int
    product_id: int

# --- ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ---
bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
router = Router()

# --- LIFESPAN ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. БД
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 2. Инициализация
    async with AsyncSessionLocal() as db:
        m = await db.get(Merchant, 1)
        if not m:
            db.add(Merchant(id=1, name="Disys Store", api_token="main", accent_color="#ff4b8d"))
        else:
            m.accent_color = "#ff4b8d"
            if not m.admin_chat_id and config.ADMIN_IDS:
                m.admin_chat_id = config.ADMIN_IDS[0]
        
        if not (await db.execute(select(Promocode))).scalars().first():
            db.add(Promocode(merchant_id=1, code="START2026", discount=10))
            
        await db.commit()
    
    logger.info("✅ Database & System Ready")

    # 3. Запуск бота
    polling_task = asyncio.create_task(dp.start_polling(bot))
    
    yield
    
    # 4. Остановка
    logger.info("🛑 Stopping bot...")
    polling_task.cancel()
    try:
        await polling_task
    except asyncio.CancelledError:
        pass
    await bot.session.close()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
#              STATIC FILES
# ==========================================
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

# ==========================================
#              API ENDPOINTS
# ==========================================

# ✅ ОБНОВЛЕНО: Теперь отдает баннеры!
@app.get("/api/init_data")
async def init_data(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Эндпоинт инициализации. Отдает настройки пользователя и список баннеров.
    """
    logger.info(f"Init request from user: {user_id}")
    
    # Загружаем активные баннеры
    result = await db.execute(
        select(Banner).where(Banner.merchant_id == 1, Banner.active == True)
    )
    banners_db = result.scalars().all()
    
    # Превращаем в формат для фронтенда
    banners_list = [
        {
            "image": b.image_url, 
            "type": b.action_type, 
            "value": b.action_value
        } for b in banners_db
    ]

    return {
        "status": "ok", 
        "user_id": user_id,
        "banners": banners_list
    }

@app.get("/api/products/{merchant_id}")
async def get_products(merchant_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product).where(Product.merchant_id == merchant_id, Product.is_active == True)
    )
    products = result.scalars().all()
    
    if not products:
        await sync_google_to_db(merchant_id)
        result = await db.execute(
            select(Product).where(Product.merchant_id == merchant_id, Product.is_active == True)
        )
        products = result.scalars().all()
        
    return products

@app.post("/api/check_promo")
async def check_promo(data: PromoCheck, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Promocode).where(Promocode.code == data.code))
    promo = result.scalars().first()
    
    if promo and promo.is_active:
        return {"valid": True, "discount": promo.discount}
    return {"valid": False, "discount": 0}

@app.get("/api/my_orders")
async def my_orders(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(desc(Order.id))
        .limit(20)
    )
    orders = result.scalars().all()
    
    output = []
    for o in orders:
        date_str = getattr(o, "created_at", datetime.now()).strftime("%d.%m.%Y %H:%M")
        output.append({
            "id": o.id,
            "status": o.status,
            "date": date_str,
            "items": o.items_data,
            "total": o.total_price
        })
    return output

@app.post("/api/wishlist/toggle")
async def toggle_wishlist(data: WishlistToggle):
    return {"status": "added", "product_id": data.product_id}

@app.post("/api/orders")
async def create_order(order_data: OrderCreate, db: AsyncSession = Depends(get_db)):
    items_summary = "\n".join([f"{i.name} x{i.quantity}" for i in order_data.items])
    
    new_order = Order(
        merchant_id=order_data.merchant_id,
        user_id=order_data.user_id,
        total_price=order_data.total_price,
        items_data=items_summary,
        phone=order_data.phone,
        payment_method=order_data.payment_method,
        delivery_type=order_data.delivery_type,
        comment=order_data.comment,
        status="New"
    )
    db.add(new_order)
    await db.commit()
    await db.refresh(new_order)

    try:
        await sheets_service.add_shop_order(
            order_id=new_order.id,
            user_id=order_data.user_id,
            username=order_data.username,
            phone=order_data.phone,
            items_summary=items_summary,
            total_price=order_data.total_price,
            payment_method=order_data.payment_method,
            delivery_type=order_data.delivery_type,
            lat=order_data.lat,
            lon=order_data.lon,
            comment=order_data.comment
        )
    except Exception as e:
        logger.error(f"Sheets error: {e}")

    admin_text = (
        f"🔔 <b>Новый заказ #{new_order.id}</b>\n"
        f"👤 {order_data.username} ({order_data.phone})\n"
        f"💰 <b>{order_data.total_price:,} сум</b>\n\n"
        f"{items_summary}\n\n"
        f"📍 {order_data.delivery_type}\n"
        f"💬 {order_data.comment or ''}"
    )
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(chat_id=admin_id, text=admin_text)
        except:
            continue

    return {"status": "ok", "order_id": new_order.id}

# ==========================================
#              BOT COMMANDS
# ==========================================

@router.message(Command("start"))
async def cmd_start(message: Message):
    # ✅ FIX: Добавил ?v=3 для сброса кэша на устройствах
    web_app_info = WebAppInfo(url=f"{config.WEBAPP_URL}/?v=3")
    await message.answer(
        "👋 <b>Добро пожаловать!</b>\nЖмите кнопку ниже для покупок.",
        reply_markup=None
    )
    await bot.set_chat_menu_button(
        chat_id=message.chat.id,
        menu_button=MenuButtonWebApp(text="🛍 Открыть Магазин", web_app=web_app_info)
    )

@router.message(Command("update"))
async def cmd_update(message: Message):
    if message.from_user.id not in config.ADMIN_IDS:
        return

    status_msg = await message.answer("⏳ Синхронизация...")
    try:
        count, report = await sync_google_to_db(merchant_id=1)
        await status_msg.edit_text(report)
    except Exception as e:
        logger.error(f"Sync Error: {e}")
        await status_msg.edit_text(f"❌ Ошибка: {e}")

dp.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)