import asyncio
from database import AsyncSessionLocal, engine, Base, Merchant, Product, MerchantStatus
from sqlalchemy import delete

async def seed():
    # Создаем таблицы, если их нет
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        print("🧹 Очистка данных...")
        await session.execute(delete(Product))
        await session.execute(delete(Merchant))
        await session.commit()

        # Создаем мерчанта (Disys Shop)
        merchant = Merchant(
            name="Lidhub Coffee Tashkent",
            api_token="demo", # Этот токен должен совпадать с тем, что шлет фронтенд
            status=MerchantStatus.ACTIVE
        )
        session.add(merchant)
        await session.flush() 

        # Загружаем товары
        products = [
            Product(merchant_id=merchant.id, name="Капучино", price=22000, category="Coffee", image_url="https://cdn-icons-png.flaticon.com/512/924/924514.png"),
            Product(merchant_id=merchant.id, name="Латте", price=25000, category="Coffee", image_url="https://cdn-icons-png.flaticon.com/512/924/924514.png"),
            Product(merchant_id=merchant.id, name="Бургер Disys", price=45000, category="Food", image_url="https://cdn-icons-png.flaticon.com/512/3075/3075977.png")
        ]
        
        session.add_all(products)
        await session.commit()
        print(f"✅ Готово! Загружено товаров: {len(products)}")

if __name__ == "__main__":
    asyncio.run(seed())