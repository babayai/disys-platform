import asyncio
from sqlalchemy import delete
# ДОБАВЛЕН ИМПОРТ Banner
from database import AsyncSessionLocal, engine, Base, Product, Merchant, Banner

# --- FINAL EDITION: Твои именованные фото + Продающие описания + ГАЛЕРЕЯ ---
products_data = [
    {
        "name": "Скраб Шелкопряд & Кокос",
        "price": 120000,
        "category": "Уход за телом",
        "desc": "✨ Шелковая кожа. Натуральный скраб с коконами шелкопряда глубоко очищает и полирует кожу.",
        "image": "https://i.ibb.co/1fQv4sZ9/scrubbody.jpg",
        "gallery": ["https://i.ibb.co/1fQv4sZ9/scrubbody.jpg", "https://i.ibb.co/dsgbGbcn/tropicanaoil.jpg"],
        "video": None
    },
    {
        "name": "Крем для рук Tropicana Coconut",
        "price": 80000,
        "category": "Красота и уход",
        "desc": "🥥 Нежность кокоса. Органическое масло мгновенно впитывается, убирает сухость и не липнет.",
        "image": "https://i.ibb.co/ffgwJ9n/organicoil.jpg",
        "gallery": ["https://i.ibb.co/ffgwJ9n/organicoil.jpg"],
        "video": None
    },
    {
        "name": "Дезодорант-спрей GRACE",
        "price": 122000,
        "category": "Красота и уход",
        "desc": "🌿 Свежесть 24/7. Натуральные квасцы. Не закупоривает поры, без спирта и следов на одежде.",
        "image": "https://i.ibb.co/QjcJ0nmH/gracespray.jpg",
        "gallery": ["https://i.ibb.co/QjcJ0nmH/gracespray.jpg"],
        "video": None
    },
    {
        "name": "Маникюрный набор (Pro)",
        "price": 150000,
        "category": "Аксессуары",
        "desc": "💅 Салон дома. Полный комплект инструментов из прочной стали в стильном чехле.",
        "image": "https://i.ibb.co/cpDwmgD/nabor.jpg",
        "gallery": ["https://i.ibb.co/cpDwmgD/nabor.jpg"],
        "video": None
    },
    {
        "name": "Крем для лица AR Vitamin E",
        "price": 100000,
        "category": "Уход за лицом",
        "desc": "💧 Витаминный заряд. Увлажняет, выравнивает тон и идеально подходит как база под макияж.",
        "image": "https://i.ibb.co/rRk0tS18/vitamine.jpg",
        "gallery": ["https://i.ibb.co/rRk0tS18/vitamine.jpg"],
        "video": None
    },
    {
        "name": "Скраб Лаванда & Кокос",
        "price": 50000,
        "category": "Уход за телом",
        "desc": "🌸 Релакс-терапия. Аромат лаванды успокаивает, а кокосовое волокно обновляет кожу.",
        "image": "https://i.ibb.co/ynBF75d5/coconutscrub.jpg",
        "gallery": ["https://i.ibb.co/ynBF75d5/coconutscrub.jpg"],
        "video": None
    },
    {
        "name": "Маска Horse Oil (Восстановление)",
        "price": 195000,
        "category": "Уход за лицом",
        "desc": "🐴 SOS-средство. Глубоко питает, разглаживает мелкие морщинки и дает эффект сияния.",
        "image": "https://i.ibb.co/HfqgTGnM/horseoil.jpg",
        "gallery": ["https://i.ibb.co/HfqgTGnM/horseoil.jpg"],
        "video": None
    },
    {
        "name": "Кокосовое масло Virgin (500 мл)",
        "price": 410000,
        "category": "Масла",
        "desc": "🏆 Золото тропиков. 100% холодный отжим. Для волос, тела, загара и массажа.",
        "image": "https://i.ibb.co/dsgbGbcn/tropicanaoil.jpg",
        "gallery": ["https://i.ibb.co/dsgbGbcn/tropicanaoil.jpg", "https://i.ibb.co/ffgwJ9n/organicoil.jpg"],
        "video": None
    },
    {
        "name": "Черное мыло K.Brothers",
        "price": 55000,
        "category": "Очищение",
        "desc": "🖤 Детокс. Уголь вытягивает загрязнения, сужает поры и матирует кожу.",
        "image": "https://i.ibb.co/5hY2Wvg2/blacksoap.jpg",
        "gallery": ["https://i.ibb.co/5hY2Wvg2/blacksoap.jpg"],
        "video": None
    },
    {
        "name": "Тайский бальзам (Яд змеи)",
        "price": 80000,
        "category": "Здоровье",
        "desc": "🐍 Скорая помощь. Мгновенно снимает боль в мышцах, суставах и спине. Мощный разогрев.",
        "image": "https://i.ibb.co/sJ2wPzgT/potassium.jpg",
        "gallery": ["https://i.ibb.co/sJ2wPzgT/potassium.jpg"],
        "video": None
    }
]

async def load_data():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        print("🧹 Очистка старой витрины...")
        await session.execute(delete(Product))
        # ОЧИЩАЕМ СТАРЫЕ БАННЕРЫ
        await session.execute(delete(Banner))
        
        # Проверка/создание мерчанта
        merchant = await session.get(Merchant, 1)
        if not merchant:
            session.add(Merchant(id=1, name="Amaliya Beauty", api_token="main"))
        
        # --- БЛОК ЗАГРУЗКИ БАННЕРОВ ---
        print("🖼 Загрузка рекламных баннеров...")
        session.add_all([
            # Баннер 1: Ведет на категорию "Уход за телом"
            Banner(
                merchant_id=1, 
                image_url="https://i.ibb.co/1fQv4sZ9/scrubbody.jpg", 
                active=True, 
                action_type="category", 
                action_value="Уход за телом"
            ),
            # Баннер 2: Активирует промокод
            Banner(
                merchant_id=1, 
                image_url="https://i.ibb.co/dsgbGbcn/tropicanaoil.jpg", 
                active=True, 
                action_type="promo", 
                action_value="START2026"
            )
        ])
        # ------------------------------

        print(f"📦 Загрузка {len(products_data)} товаров с поддержкой ГАЛЕРЕИ...")
        for item in products_data:
            session.add(Product(
                merchant_id=1, 
                name=item["name"], 
                price=item["price"],
                category=item["category"], 
                description=item["desc"],
                image_url=item["image"],
                # Новые поля
                gallery=item.get("gallery", [item["image"]]), 
                video_url=item.get("video"),
                is_active=True
            ))
        await session.commit()
        print("🚀 УСПЕХ! Баннеры и товары загружены (v2.1 Complete).")

if __name__ == "__main__":
    asyncio.run(load_data())