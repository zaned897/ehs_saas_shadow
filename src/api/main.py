import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import Config
from src.api.routers import sessions, config, auth, chat, health
from src.api.static_mount import mount_static_if_local

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s:     %(message)s",
)

app_config = Config()

_cors_origins_raw = os.getenv("CORS_ORIGINS", "*").strip()
CORS_ORIGINS = ["*"] if _cors_origins_raw == "*" else [o.strip() for o in _cors_origins_raw.split(",") if o.strip()]
CORS_CREDENTIALS = CORS_ORIGINS != ["*"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app_config.validate()
    yield


app = FastAPI(title="EHS AI Agent API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health.router)
app.include_router(sessions.router)
app.include_router(config.router)
app.include_router(auth.router)
app.include_router(chat.router)
mount_static_if_local(app)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
