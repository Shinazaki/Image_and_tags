import asyncio
from contextlib import asynccontextmanager, suppress

import uvicorn
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from database.session import create_db
from routers import admin_tags, admin_users, auth, posts, profile, tags
from utils.cleanup import cleanup_unverified_users_loop


@asynccontextmanager
async def lifespan(_: FastAPI):
    await create_db()
    cleanup_task = asyncio.create_task(cleanup_unverified_users_loop())
    try:
        yield
    finally:
        cleanup_task.cancel()
        with suppress(asyncio.CancelledError):
            await cleanup_task


app = FastAPI(lifespan=lifespan)
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(posts.router)
app.include_router(tags.router)
app.include_router(admin_tags.router)
app.include_router(admin_users.router)

VALIDATION_MSG_PREFIXES = (
    "Value error, ",
    "Assertion failed, ",
    "value is not a valid email address: ",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    cleaned_errors = []
    for err in exc.errors():
        item = dict(err)
        msg = item.get("msg")
        if isinstance(msg, str):
            for prefix in VALIDATION_MSG_PREFIXES:
                if msg.startswith(prefix):
                    item["msg"] = msg[len(prefix):]
                    break
        cleaned_errors.append(item)
    return JSONResponse(
        status_code=422,
        content={"detail": jsonable_encoder(cleaned_errors, custom_encoder={Exception: str})},
    )

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
