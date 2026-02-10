import os
from dataclasses import dataclass
from typing import List

@dataclass
class Config:
    # --- Telegram ---
    BOT_TOKEN: str = "8569283096:AAH19JnBHvazrndYrtI4sqdpJpkH7yPY5bI"  # Получи у @BotFather
    ADMIN_IDS: List[int] = (6770563128,)  # Твой ID уже здесь

    # --- Database (PostgreSQL) ---
    # Когда запустим Docker на сервере, адрес будет именно таким
    DATABASE_URL: str = "sqlite+aiosqlite:///./local_test.db"

    # --- Google Sheets ---
    SPREADSHEET_ID: str = "16PNQToT-12cviQsvksIQ4ygWml96yShK4JwhYYY_gIQ" # Из ссылки на таблицу

config = Config()