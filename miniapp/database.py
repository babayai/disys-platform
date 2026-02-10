import enum
import os
from dotenv import load_dotenv # Добавили импорт
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, Boolean, BigInteger, Text, Float, Enum, JSON, DateTime
from sqlalchemy.sql import func

# Загружаем переменные окружения
load_dotenv()

# ХИРУРГИЧЕСКАЯ ПРАВКА: Путь берется из .env, по умолчанию - локальный файл
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./shop.db")

engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

class MerchantStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class Merchant(Base):
    __tablename__ = "merchants"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    api_token = Column(String, unique=True, index=True)
    
    # Настройки
    admin_chat_id = Column(BigInteger, nullable=True) 
    spreadsheet_id = Column(String, nullable=True)    
    payme_token = Column(String, nullable=True)
    click_token = Column(String, nullable=True)
    
    # Цвет бренда
    accent_color = Column(String, default="#ff4b8d") 
    
    status = Column(String, default=MerchantStatus.ACTIVE)
    config = Column(JSON, nullable=True) 

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(Integer, index=True)
    name = Column(String, index=True)
    description = Column(Text)
    price = Column(Integer)
    
    image_url = Column(String) 
    gallery = Column(JSON, default=list) 
    video_url = Column(String, nullable=True) 
    
    category = Column(String, index=True)
    is_active = Column(Boolean, default=True)

class Promocode(Base):
    __tablename__ = "promocodes"
    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(Integer, index=True)
    code = Column(String, unique=True, index=True)
    discount = Column(Integer) 
    is_active = Column(Boolean, default=True)

class Banner(Base):
    __tablename__ = "banners"
    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(Integer, index=True)
    image_url = Column(String)
    active = Column(Boolean, default=True)
    action_type = Column(String, nullable=True) 
    action_value = Column(String, nullable=True) 

class Wishlist(Base):
    __tablename__ = "wishlists"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(BigInteger, index=True) 
    product_id = Column(Integer, index=True) 

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(Integer, index=True)
    user_id = Column(BigInteger)
    total_price = Column(Integer)
    items_data = Column(Text)
    phone = Column(String)
    payment_method = Column(String)
    delivery_type = Column(String)
    status = Column(String, default="New")
    comment = Column(Text)
    promo_applied = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()