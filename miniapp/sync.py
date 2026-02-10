import logging
from sqlalchemy import select, update, delete
from sqlalchemy.dialects.sqlite import insert
from database import AsyncSessionLocal, Product, Merchant, Banner
from sheets_service import sheets_service

logger = logging.getLogger(__name__)

async def sync_google_to_db(merchant_id: int = 1):
    """
    Синхронизирует товары И баннеры из Google Таблицы.
    """
    logger.info("⏳ Начинаю синхронизацию...")
    
    # 1. Получаем данные из Google Sheets (Товары + Баннеры)
    try:
        rows = await sheets_service.get_products()
        banners_rows = await sheets_service.get_banners() # ✅ НОВОЕ
    except Exception as e:
        logger.error(f"Ошибка чтения Гугл Таблицы: {e}")
        return 0, f"❌ Ошибка доступа к таблице: {e}"

    if not rows:
        return 0, "⚠️ Таблица товаров пуста или нет вкладки 'products'"

    updated_count = 0
    banner_count = 0 # ✅ НОВОЕ
    
    async with AsyncSessionLocal() as db:
        # --- БЛОК 1: ТОВАРЫ (Логика без изменений) ---
        
        # "Выключаем свет" — скрываем ВСЕ товары
        await db.execute(
            update(Product)
            .where(Product.merchant_id == merchant_id)
            .values(is_active=False)
        )
        
        # Включаем только те, что есть в таблице
        for row in rows:
            if not row.get('id') or row.get('id') == 'id':
                continue

            try:
                p_id = int(row.get('id'))
                name = row.get('name', 'Без названия')
                
                # Чистка цены
                price_raw = str(row.get('price', 0)).replace(' ', '').replace(',', '').replace('UZS', '')
                price = int(float(price_raw)) if price_raw else 0
                
                # Поля
                category = row.get('category', 'Разное') 
                description = row.get('description', '')
                image_url = row.get('image_url', '')
                
                # Статус активности
                raw_active = str(row.get('is_active', '1')).lower()
                is_active_in_sheet = raw_active in ['1', 'true', 'yes', 'да', '+']

                product_data = {
                    "id": p_id,
                    "merchant_id": merchant_id,
                    "name": name,
                    "description": description,
                    "price": price,
                    "category": category,
                    "image_url": image_url,
                    "is_active": is_active_in_sheet
                }

                # Вставляем или обновляем
                stmt = insert(Product).values(product_data)
                stmt = stmt.on_conflict_do_update(
                    index_elements=['id'],
                    set_=product_data
                )
                await db.execute(stmt)
                updated_count += 1

            except Exception as e:
                logger.error(f"Ошибка в строке товара ID {row.get('id')}: {e}")
                continue

        # --- БЛОК 2: БАННЕРЫ (✅ НОВОЕ) ---
        
        # 1. Удаляем старые баннеры магазина (полная перезапись)
        await db.execute(delete(Banner).where(Banner.merchant_id == merchant_id))
        
        # 2. Записываем новые, если они есть
        if banners_rows:
            for brow in banners_rows:
                # Если нет картинки — пропускаем
                if not brow.get('image_url'): 
                    continue
                
                # Читаем активность баннера
                raw_active = str(brow.get('is_active', '1')).lower()
                is_active = raw_active in ['1', 'true', 'yes', 'да', '+']
                
                # Добавляем в базу
                new_banner = Banner(
                    merchant_id=merchant_id,
                    image_url=brow.get('image_url'),
                    active=is_active,
                    action_type=brow.get('type', 'none'), # promo / category / product
                    action_value=str(brow.get('value', ''))
                )
                db.add(new_banner)
                banner_count += 1

        await db.commit()
        
    logger.info(f"✅ Синхронизация завершена. Товаров: {updated_count}, Баннеров: {banner_count}")
    return updated_count, f"✅ Успех!\nТоваров: {updated_count}\nБаннеров: {banner_count}"