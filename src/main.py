from fastapi import FastAPI
from Routers import Users

import asyncio
import uvicorn

from DataBase.Models.models import create_db

app = FastAPI()
app.include_router(Users.router)

if __name__ == "__main__":
    asyncio.run(create_db())
    uvicorn.run("main:app",reload=True)