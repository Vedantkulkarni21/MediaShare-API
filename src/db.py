from collections.abc import AsyncGenerator
import uuid
from fastapi import Depends
from sqlalchemy import UUID
from sqlalchemy import Column, Text, String, DateTime, ForeignKey
from sqlalchemy import UUID
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime, UTC
from sqlalchemy import Integer
from fastapi_users.db import SQLAlchemyBaseUserTable, SQLAlchemyBaseUserTableUUID, SQLAlchemyUserDatabase


# DATABASE_URL = "mysql+aiomysql://root:password@localhost:3306/crud_fastapi" 
DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/crud_fastapi"

class Base(DeclarativeBase):
    pass

class User(Base, SQLAlchemyBaseUserTableUUID):
    username = Column(String(50), unique=True, nullable=False)
    posts = relationship("Post", back_populates="user")

    
class Post(Base):
    __tablename__ = "posts"

    # id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    id = Column(UUID(as_uuid=True), primary_key=True, default=lambda: uuid.uuid4())
    username = Column(String(50), nullable=False)
    user_id=Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    caption = Column(Text)
    url = Column(String(200), nullable = False)
    file_type = Column(String(200), nullable=False)
    file_name = Column(String(200), nullable=False)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC))
    user = relationship("User", back_populates="posts")

engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session

async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, User)