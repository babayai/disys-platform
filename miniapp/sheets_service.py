import logging
import asyncio
from datetime import datetime
from typing import List, Dict, Any

import gspread_asyncio
from google.oauth2.service_account import Credentials
from gspread.exceptions import WorksheetNotFound

from config import config

# Настройка логирования
logger = logging.getLogger(__name__)

def get_creds():
    """
    Создает объект Credentials для доступа к Google Sheets.
    Использует файл google_creds.json.
    """
    scopes = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive",
        "https://www.googleapis.com/auth/spreadsheets"
    ]
    try:
        creds = Credentials.from_service_account_file("google_creds.json")
        scoped = creds.with_scopes(scopes)
        return scoped
    except Exception as e:
        logger.critical(f"❌ Ошибка авторизации Google (проверьте google_creds.json): {e}")
        raise e

class GoogleSheetsService:
    def __init__(self):
        self.agcm = gspread_asyncio.AsyncioGspreadClientManager(get_creds)

    async def _get_spreadsheet(self):
        """
        Внутренний метод: подключается к таблице по ID из config.py.
        """
        try:
            client = await self.agcm.authorize()
            return await client.open_by_key(config.SPREADSHEET_ID)
        except Exception as e:
            logger.error(f"❌ Не удалось открыть таблицу {config.SPREADSHEET_ID}: {e}")
            raise e

    async def _get_or_create_worksheet(self, ss, title: str, headers: List[str]):
        """
        Ищет вкладку по имени. Если нет — создает её и прописывает заголовки.
        """
        try:
            return await ss.worksheet(title)
        except WorksheetNotFound:
            logger.warning(f"⚠️ Вкладка '{title}' не найдена. Создаю новую...")
            ws = await ss.add_worksheet(title=title, rows=1000, cols=len(headers) + 2)
            await ws.append_row(headers)
            return ws

    async def get_products(self) -> List[Dict[str, Any]]:
        """
        Скачивает список товаров из вкладки 'products'.
        """
        try:
            ss = await self._get_spreadsheet()
            expected_headers = ["id", "category", "name", "description", "price", "image_url", "is_active"]
            ws = await self._get_or_create_worksheet(ss, "products", expected_headers)
            records = await ws.get_all_records()
            if not records:
                logger.warning("Вкладка 'products' пуста.")
            return records
        except Exception as e:
            logger.error(f"❌ Ошибка при получении товаров: {e}")
            return []

    # ✅ НОВОЕ: Функция для получения баннеров
    async def get_banners(self) -> List[Dict[str, Any]]:
        """
        Скачивает список баннеров из вкладки 'banners'.
        Колонки: image_url, type, value, is_active
        """
        try:
            ss = await self._get_spreadsheet()
            # Заголовки для новой вкладки
            expected_headers = ["image_url", "type", "value", "is_active"]
            ws = await self._get_or_create_worksheet(ss, "banners", expected_headers)
            
            records = await ws.get_all_records()
            if not records:
                logger.warning("Вкладка 'banners' пуста.")
            return records
        except Exception as e:
            logger.error(f"❌ Ошибка при получении баннеров: {e}")
            return []

    async def add_shop_order(self, order_id, user_id, username, phone, items_summary, total_price, payment_method, delivery_type, lat=None, lon=None, comment=""):
        """
        Сохраняет новый заказ во вкладку 'orders'.
        """
        try:
            ss = await self._get_spreadsheet()
            headers = [
                "Order ID", "Date", "User ID", "Username", "Phone", 
                "Items", "Total Price", "Payment", "Delivery", 
                "Latitude", "Longitude", "Comment"
            ]
            ws = await self._get_or_create_worksheet(ss, "orders", headers)
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            row_data = [
                order_id, now_str, str(user_id), f"@{username}" if username else "",
                phone, items_summary, total_price, payment_method, delivery_type,
                str(lat) if lat else "", str(lon) if lon else "", comment
            ]
            await ws.append_row(row_data)
            logger.info(f"✅ Заказ #{order_id} успешно записан в Google Таблицу.")
        except Exception as e:
            logger.error(f"❌ Не удалось записать заказ #{order_id} в таблицу: {e}")

# Создаем единственный экземпляр сервиса
sheets_service = GoogleSheetsService()