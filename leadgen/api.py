import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sales_service import SalesService
from sheets_service import sheets_service
from config import config
from aiogram import Bot, Dispatcher
from sales_mode import router as sales_router
import asyncio

# Логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота
bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()
dp.include_router(sales_router)

# Инициализация FastAPI
app = FastAPI()

# --- РАЗРЕШАЕМ ДОСТУП САЙТУ (CORS) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Разрешаем любые источники
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WebLead(BaseModel):
    name: str
    phone: str
    type: str
    source: str = "website"

@app.on_event("startup")
async def on_startup():
    logger.info("🚀 Disys LeadGen System Starting...")
    from database import init_db
    try:
        await init_db()
        logger.info("🗄 DB Init Success")
    except Exception as e:
        logger.error(f"DB Error: {e}")
    
    asyncio.create_task(dp.start_polling(bot))

@app.post("/api/v1/lead")
async def create_lead(lead: WebLead):
    try:
        # 1. БД
        lead_id = await SalesService.create_lead(
            user_id=0, username="web_user", full_name=lead.name,
            phone=lead.phone, sphere=lead.type, budget=lead.source
        )
        # 2. Таблицы
        await sheets_service.add_lead(
            lead_id=lead_id if lead_id else 0, user_id=0, username="website",
            sphere=lead.type, budget=f"{lead.source} | {lead.phone}"
        )
        # 3. Уведомление
        msg = f"⚡️ **ЗАЯВКА С САЙТА**\n👤 {lead.name}\n📱 \n📦 {lead.type}"
        for admin_id in config.ADMIN_IDS:
            try:
                await bot.send_message(admin_id, msg, parse_mode="Markdown")
            except: pass
            
        return {"status": "ok"}
    except Exception as e:
        logger.error(f"Web Lead Error: {e}")
        return {"status": "error", "message": str(e)}
