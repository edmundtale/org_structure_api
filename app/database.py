from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

# Создаем асинхронный движок (подключение к БД)
engine = create_async_engine(settings.DATABASE_URL, echo=False)

# Создаем фабрику сессий
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# Базовый класс для всех моделей
class Base(DeclarativeBase):
    pass

# Эта функция понадобится нам позже для API
async def get_async_session():
    async with async_session_maker() as session:
        yield session