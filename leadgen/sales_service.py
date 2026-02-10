from sqlalchemy import select
from database import async_session, Lead, init_db
import logging

logger = logging.getLogger(__name__)

class SalesService:
    @staticmethod
    async def create_lead(user_id, username, full_name, phone, sphere, budget):
        async with async_session() as session:
            try:
                # Создаем новую запись
                new_lead = Lead(
                    user_id=user_id,
                    username=username,
                    full_name=full_name,
                    phone=phone,
                    sphere=sphere,
                    budget=budget
                )
                session.add(new_lead)
                await session.commit()
                # Получаем ID созданной записи
                return new_lead.id
            except Exception as e:
                logger.error(f"Ошибка БД: {e}")
                await session.rollback()
                return None

# Запускаем создание таблиц при импорте (или можно в on_startup)
# Но лучше делать это явно. Пока оставим так.
