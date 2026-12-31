import asyncio
import logging
import re
from contextlib import asynccontextmanager
from pathlib import Path

# FastAPI Imports
from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

# Absolute Imports
from src import service
from src.crypto import check_key
from src.db import init_db, is_db_up
from src.routes import router

PURGE_INTERVAL_SECONDS = 60
logger = logging.getLogger("vaultdrop")
TOKEN_IN_PATH = re.compile(r"/(drops|open)/[\w-]{20,}")


class RedactToken(logging.Filter):
    def filter(self, record):
        args = list(record.args)
        args[2] = TOKEN_IN_PATH.sub(r"/\1/***", args[2])
        record.args = tuple(args)
        return True


logging.getLogger("uvicorn.access").addFilter(RedactToken())


async def _purge_loop():
    """Cleaner Function to remove expired tokens"""
    while True:
        try:
            # runs the purge in a different thread
            await asyncio.to_thread(service.purge_expired)
        except Exception:
            logger.exception("Purge failed")
        # wait 60 secs (this function only) and restart
        await asyncio.sleep(PURGE_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Starts the app and keeps it running"""
    check_key()  # checks for valid DROP_KEY
    init_db()
    task = asyncio.create_task(_purge_loop())
    yield
    task.cancel()  # ends everything cleanly


app = FastAPI(title="VaultDrop", lifespan=lifespan)
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=400, content={"detail": "Invalid input"})


@app.get("/health")
def health(response: Response):
    if is_db_up():
        return {"status": "ok"}
    response.status_code = 503
    return {"status": "unavailable"}


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
