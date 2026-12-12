import asyncio
import uvicorn
from fastapi import FastAPI

from database.session import create_db
from routers import auth

app = FastAPI()
app.include_router(auth.router)

if __name__ == "__main__":
    asyncio.run(create_db())
    uvicorn.run("main:app", reload=True)
