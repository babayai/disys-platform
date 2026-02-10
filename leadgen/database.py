from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, String, BigInteger
from config import config

# Создаем движок подключения (берем URL из конфига)
engine = create_async_engine(config.DB_URL, echo=False)

# Фабрика сессий
async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

# Базовый класс для моделей
class Base(DeclarativeBase):
    pass

# --- Модель Лида (Таблица в БД) ---
class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(BigInteger, nullable=False)
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=True)
    phone = Column(String, nullable=False)
    sphere = Column(String, nullable=True)
    budget = Column(String, nullable=True)
    status = Column(String, default="new")

# Функция инициализации БД (создает таблицы, если их нет)
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
