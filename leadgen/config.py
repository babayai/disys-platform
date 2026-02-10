import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Config:
    # Токен бота
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    
    # ID администраторов (кому слать заявки)
    # Используем твой ID: 6770563128
    ADMIN_IDS = [
        int(id_str) for id_str in os.getenv("ADMIN_IDS", "6770563128").split(",") if id_str
    ]
    
    # Ссылка на базу данных
    DB_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:pass@localhost/disys_db")
    
    # Путь к файлу ключей Google (нужен для таблицы)
    GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "google_creds.json")
    
    # ID Google Таблицы (из URL таблицы)
    SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")

config = Config()