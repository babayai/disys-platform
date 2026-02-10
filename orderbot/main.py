import sys
import asyncio
import logging
import socket

# ==========================================
# 🛠 СЕТЕВОЙ ПАТЧ (FORCE IPv4)
# ==========================================
# Исправляет ошибку "getaddrinfo failed" на Windows/Localhost
old_getaddrinfo = socket.getaddrinfo

def new_getaddrinfo(*args, **kwargs):
    responses = old_getaddrinfo(*args, **kwargs)
    return [response for response in responses if response[0] == socket.AF_INET]

socket.getaddrinfo = new_getaddrinfo
# ==========================================

# Настройка базового логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

print(">>> [DEBUG] Система инициализирована, начинаю импорт модулей...", flush=True)

try:
    from aiogram import Bot, Dispatcher
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    
    from config import config
    from database.engine import create_db
    from handlers import common_handlers, order_mode
    
    print(">>> [DEBUG] Все модули успешно импортированы!", flush=True)
except Exception as e:
    logger.critical(f"❌ КРИТИЧЕСКАЯ ОШИБКА ИМПОРТА: {e}")
    sys.exit(1)

async def main():
    print(">>> [DEBUG] Шаг 1: Работа с базой данных...", flush=True)
    try:
        await create_db()
        logger.info("✅ База данных подключена и проверена.")
    except Exception as e:
        logger.critical(f"❌ Ошибка подключения к БД: {e}")
        return

    print(">>> [DEBUG] Шаг 2: Проверка токена и связи с Telegram...", flush=True)
    
    # Инициализация бота
    bot = Bot(
        token=config.BOT_TOKEN, 
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    
    # Проверка связи
    try:
        me = await bot.get_me()
        logger.info(f"✅ Бот @{me.username} успешно авторизован!")
    except Exception as e:
        logger.critical(f"❌ Ошибка авторизации бота: {e}")
        return

    # Инициализация диспетчера и роутеров
    dp = Dispatcher()
    dp.include_router(common_handlers.router)
    dp.include_router(order_mode.router)

    print("🚀 DISYS ORDERBOT ЗАПУЩЕН И ГОТОВ К РАБОТЕ!", flush=True)
    
    # Удаляем вебхуки (важно для polling) и запускаем
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("👋 Бот остановлен вручную.")
    except Exception as e:
        logger.critical(f"💥 Необработанная ошибка при запуске: {e}")