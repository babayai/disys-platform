import logging
import os
from config import config

logger = logging.getLogger(__name__)

class GoogleSheetsService:
    def __init__(self):
        self.sheet = None

    async def connect(self):
        # Проверяем наличие файла перед подключением
        if not os.path.exists(config.GOOGLE_CREDENTIALS_PATH):
            logger.warning(f"⚠️ Файл {config.GOOGLE_CREDENTIALS_PATH} не найден. Работаем без Google Sheets.")
            return False
        
        try:
            import gspread
            from google.oauth2.service_account import Credentials
            
            scope = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
            creds = Credentials.from_service_account_file(config.GOOGLE_CREDENTIALS_PATH, scopes=scope)
            client = gspread.authorize(creds)
            self.sheet = client.open_by_key(config.SPREADSHEET_ID).sheet1
            logger.info("✅ Google Sheets подключены.")
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к Sheets: {e}")
            return False

    async def add_lead(self, **kwargs):
        if not self.sheet:
            # Пробуем подключиться, если файл вдруг появился
            if not await self.connect():
                return # Просто выходим, не ломая бота
        
        try:
            # Логика добавления строки (как в прошлом сообщении)
            self.sheet.append_row(list(kwargs.values()))
        except Exception as e:
            logger.error(f"⚠️ Не удалось записать в таблицу: {e}")

sheets_service = GoogleSheetsService()