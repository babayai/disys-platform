import os
import logging
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

class Config:
    # --- БЕЗОПАСНОСТЬ И РЕЖИМ РАБОТЫ ---
    SECRET_KEY = os.getenv("SECRET_KEY", "default_unsafe_key")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # --- БАЗА ДАННЫХ ---
    DATABASE_URL = os.getenv("DATABASE_URL")

    # --- ТЕЛЕГРАМ ---
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    
    # ВАЖНО: Ссылка на Mini App (которой не хватало)
    # Берем из системы или ставим по умолчанию наш домен
    WEBAPP_URL = os.getenv("WEBAPP_URL", "https://shop.disys.uz")
    
    # Администраторы
    admin_ids_str = os.getenv("ADMIN_IDS", "")
    ADMIN_IDS = [int(x.strip()) for x in admin_ids_str.split(",") if x.strip().isdigit()]
    
    # --- GOOGLE SHEETS ---
    SPREADSHEET_ID = "1c4EvXrJVxI8mzTcVJw-ofcxFIG925Mh2GSC4-Y6Jb9Q"
    GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "google_creds.json")

# Создаем объект настроек
config = Config()