from pydantic import BaseModel
from fastapi_users import schemas
import uuid

class postCreate(BaseModel):
    title: str
    content: str

class PostCreate(BaseModel):
    title:str
    content:str

class PostResponse(BaseModel):
    title:str
    content:str

class UserRead(schemas.BaseUser[uuid.UUID]):
    username: str

class UserCreate(schemas.BaseUserCreate):
    username: str

class UserUpdate(schemas.BaseUserUpdate):
    pass


