import asyncio
from sqlalchemy import select
from database import AsyncSessionLocal, Merchant

async def manage():
    print("\n👑 DISYS OWNER MANAGER")
    async with AsyncSessionLocal() as session:
        # Получаем мерчанта Amaliya (ID 1)
        m = await session.get(Merchant, 1)
        if not m:
            print("Магазин не найден. Сначала запустите load_products.py")
            return

        print(f"Магазин: {m.name}")
        print(f"Текущий владелец (ID Telegram): {m.admin_chat_id}")
        
        new_id = input("\nВведите Telegram ID нового владельца (например, 6770563128): ")
        if new_id:
            m.admin_chat_id = int(new_id)
            await session.commit()
            print("✅ Владелец успешно назначен! Теперь уведомления приходят только ему.")

if __name__ == "__main__":
    asyncio.run(manage())