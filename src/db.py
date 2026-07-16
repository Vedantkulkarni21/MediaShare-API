from collections.abc import AsyncGenerator
import uuid
from sqlalchemy import Column, Text, String, DateTime, ForeignKey
from sqlalchemy import UUID
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime, UTC
from sqlalchemy import Integer

DATABASE_URL = "mysql+aiomysql://root:password@localhost:3306/crud_fastapi" 

class Base(DeclarativeBase):
    pass

class Post(Base):
    __tablename__ = "posts"

    # id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    id = Column(Integer, primary_key=True, default=lambda: str(uuid.uuid4()))
    caption = Column(Text)
    url = Column(String(200), nullable = False)
    file_type = Column(String(200), nullable=False)
    file_name = Column(String(200), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))


engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session