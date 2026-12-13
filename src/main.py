import asyncio
import uvicorn
from fastapi import FastAPI

from database.session import create_db
from routers import admin_tags, auth, posts, tags

app = FastAPI()
app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(tags.router)
app.include_router(admin_tags.router)

if __name__ == "__main__":
    asyncio.run(create_db())
    uvicorn.run("main:app", reload=True)
