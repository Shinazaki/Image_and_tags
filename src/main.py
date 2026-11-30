from fastapi import FastAPI
import uvicorn

from Handlers import Users

app = FastAPI()
app.include_router(Users.router)

if __name__ == "__main__":
    uvicorn.run("main:app",reload=True)