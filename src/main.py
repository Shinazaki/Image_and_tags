from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from database.session import create_db
from routers import admin_tags, admin_users, auth, posts, profile, tags


@asynccontextmanager
async def lifespan(_: FastAPI):
    await create_db()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(posts.router)
app.include_router(tags.router)
app.include_router(admin_tags.router)
app.include_router(admin_users.router)

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
