import logging
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from database.models import Base  # Исправлено: убрали core.
from config import config         # Исправлено: убрали core.

logger = logging.getLogger(__name__)

engine = create_async_engine(
    config.DATABASE_URL, 
    echo=False,
    pool_pre_ping=True
)

session_maker = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

async def create_db():
    """Создает таблицы при старте"""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ БД Disys (SQLite/Postgres) инициализирована")
    except Exception as e:
        logger.critical(f"❌ Ошибка БД: {e}")