import asyncio
from database import AsyncSessionLocal, Promocode, Banner
async def go():
    async with AsyncSessionLocal() as db:
        db.add(Promocode(merchant_id=1, code="START", discount=10))
        db.add(Banner(merchant_id=1, image_url="https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?auto=format&fit=crop&w=800&q=80"))
        await db.commit()
if __name__ == "__main__": asyncio.run(go())