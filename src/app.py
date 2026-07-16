import tempfile

from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from .schemas import postCreate

from src.db import Post, create_db_and_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession 
from contextlib import asynccontextmanager
from sqlalchemy import select
from .image import imagekit
import shutil
import os
import uuid
import tempfile

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)


@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session)
    ):

    temp_file_path = None
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_file_path = temp_file.name
        with open(temp_file_path, "rb") as f:
            upload_result = imagekit.files.upload(
                file = f,   
                file_name = file.filename,
                folder = "/uploads",
                tags=["Backend-upload"]
            )
            
        post = Post(
            caption=caption,
            url=upload_result.url,
            file_type="photo",
            file_name="dummy_name"
        )
        session.add(post)
        await session.commit()
        await session.refresh(post)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()

@app.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session)
    ):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.all()]

    posts_data = []
    for post in posts:
        posts_data.append(
            {
                "id": post.id,
                "caption": post.caption,
                "url": post.url,
                "file_type": post.file_type,
                "file_name": post.file_name,
                "created_at": post.created_at.isoformat()
            }
        )
    return {"posts": posts_data}

# text_posts = {
#     1: {"title": "Introduction to Python", "content": "Python is a versatile programming language."},
#     2: {"title": "Getting Started with FastAPI", "content": "FastAPI helps build APIs quickly."},
#     3: {"title": "Understanding REST APIs", "content": "REST is an architectural style for web services."},
#     4: {"title": "Working with Databases", "content": "Databases store and manage application data."},
#     5: {"title": "Learning SQLAlchemy", "content": "SQLAlchemy is a powerful Python ORM."},
#     6: {"title": "Async Programming", "content": "Async code improves performance for I/O tasks."},
#     7: {"title": "Deploying to GCP", "content": "Google Cloud Platform offers scalable hosting."},
#     8: {"title": "Using Docker", "content": "Docker packages applications into containers."},
#     9: {"title": "Authentication Basics", "content": "Authentication verifies user identity."},
#     10: {"title": "API Security", "content": "Secure APIs using tokens and proper validation."}
# }

# @app.get("/")
# def home():
#     return {"message": "Welcome to the Text Posts API!"}

# @app.get("/get_all_posts")
# def get_all_posts():
#     return text_posts

# @app.get("/get_post/{post_id}")
# def get_post(post_id: int):
#     if(post_id not in text_posts):
#         raise HTTPException(status_code=404, detail="Post not found")
#     return text_posts.get(post_id)

# # if query parameter is set to =None it becomes optional.
# @app.get("/get_limit_posts")
# def get_limit_posts(limit: int = None):
#     if limit:
#         return list(text_posts.values())[:limit]
#     return text_posts
 
# @app.post("/create_post")
# def create_post(post: postCreate):
#     new_post = {"title": post.title, "content": post.content}
#     text_posts[max(text_posts.keys()) + 1] = new_post
#     return {
#     "post": new_post,
#     "message": "Post created successfully!"
#     }

# @app.delete("/delete_post/{post_id}")
# def dete_post(post_id: int):
#     if(post_id not in text_posts):
#         raise HTTPException(status_code=404, detail="Post not found")
#     del text_posts[post_id] 
#     return {"message": "post deleted sucessfully"}