from fastapi import FastAPI,Depends
from Routers import Users

from DataBase.Models.models import create_db

import asyncio
import uvicorn

app = FastAPI()
app.include_router(Users.router)

if __name__ == "__main__":
    asyncio.run(create_db())
    uvicorn.run("main:app",reload=True)