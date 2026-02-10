import logging
from sqlalchemy import select, update
from database.engine import session_maker
from database.models import PurchaseOrder, Supplier

logger = logging.getLogger(__name__)

class OrderService:
    @staticmethod
    async def get_all_suppliers():
        async with session_maker() as session:
            result = await session.execute(select(Supplier))
            return result.scalars().all()

    @staticmethod
    async def get_supplier(sup_id: int):
        async with session_maker() as session:
            return await session.get(Supplier, sup_id)

    @staticmethod
    async def add_supplier(name: str, contact: str):
        async with session_maker() as session:
            existing = await session.execute(select(Supplier).where(Supplier.name == name))
            if existing.scalar():
                return existing.scalar()
            new_sup = Supplier(name=name, contact_info=contact)
            session.add(new_sup)
            await session.commit()
            return new_sup

    @staticmethod
    async def create_internal_order(user_id, username, category, supplier_id, item, qty, delivery, link):
        async with session_maker() as session:
            order = PurchaseOrder(
                user_id=user_id, username=username, category=category,
                supplier_id=supplier_id, item_name=item, quantity=qty,
                delivery_needed=delivery, link=link, status="pending"
            )
            session.add(order)
            await session.commit()
            return order

    @staticmethod
    async def update_status(order_id: int, new_status: str, comment: str = None):
        """Обновляет статус и комментарий"""
        async with session_maker() as session:
            await session.execute(
                update(PurchaseOrder)
                .where(PurchaseOrder.id == order_id)
                .values(status=new_status, admin_comment=comment)
            )
            await session.commit()
            return await session.get(PurchaseOrder, order_id)

    @staticmethod
    async def get_user_orders(user_id: int):
        async with session_maker() as session:
            result = await session.execute(
                select(PurchaseOrder)
                .where(PurchaseOrder.user_id == user_id)
                .order_by(PurchaseOrder.id.desc())
                .limit(10)
            )
            return result.scalars().all()