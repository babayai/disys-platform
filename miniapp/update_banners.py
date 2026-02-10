import asyncio
from sqlalchemy import delete
from database import AsyncSessionLocal, Banner

# Твои новые ссылки
NEW_BANNERS = [
    "https://i.ibb.co/x8zJrY7X/banner3.jpg",
    "https://i.ibb.co/0RZQXG0w/banner4.jpg"
]

async def update_visuals():
    print("⏳ Подключение к базе данных...")
    async with AsyncSessionLocal() as session:
        # 1. Удаляем старые баннеры (очистка)
        print("🧹 Удаление старых баннеров...")
        await session.execute(delete(Banner))
        
        # 2. Добавляем новые
        print(f"🖼 Загрузка {len(NEW_BANNERS)} новых баннеров...")
        for url in NEW_BANNERS:
            session.add(Banner(
                merchant_id=1, 
                image_url=url, 
                active=True
            ))
        
        await session.commit()
        print("✅ УСПЕХ! Баннеры обновлены.")
        print("👉 Перезапусти бота или просто обнови Mini App в Telegram.")

if __name__ == "__main__":
    try:
        asyncio.run(update_visuals())
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("Убедитесь, что файл находится в папке с database.py")