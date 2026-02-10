import asyncio
import logging
from sheets_service import sheets_service

# Настройка простого логгера, чтобы видеть результат в консоли
logging.basicConfig(level=logging.INFO)

async def test_sync():
    print("⏳ --- НАЧАЛО ТЕСТА ---")
    print("📡 Стучимся в Гугл Таблицу во вкладку 'products'...")
    
    # Вызываем ту самую новую функцию
    products = await sheets_service.get_products_from_sheet()
    
    if products:
        print(f"\n✅ УСПЕХ! Прочитано товаров: {len(products)}")
        print("-" * 30)
        print(f"📦 Первый найденный товар:")
        print(f"ID: {products[0]['id']}")
        print(f"Название: {products[0]['name']}")
        print(f"Цена: {products[0]['price']}")
        print(f"Активен: {products[0]['is_active']}")
        print("-" * 30)
    else:
        print("\n⚠️ ВНИМАНИЕ: Список пуст.")
        print("Возможные причины:")
        print("1. Нет вкладки 'products'")
        print("2. В таблице нет строк с товарами")
        print("3. В столбце 'is_active' не стоит '1'")

if __name__ == "__main__":
    asyncio.run(test_sync())
