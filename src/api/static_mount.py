import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles


def mount_static_if_local(app: FastAPI) -> None:
    if os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
        return
    static_dir = os.path.join(os.getcwd(), "static")
    if os.path.exists(static_dir):
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
