import json

import requests
from fastapi import APIRouter, HTTPException

from src.config import Config
from src.api.models import LoginRequest, LoginResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


def _ehs_auth_token_url():
    base = (Config.EHS_AUTH_BASE_URL or "").rstrip("/")
    path = (Config.EHS_AUTH_TOKEN_PATH or "/api/token/").strip()
    if not path.startswith("/"):
        path = "/" + path
    return f"{base}{path}"


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest):
    try:
        url = _ehs_auth_token_url()
        payload = {"email": body.email, "password": body.password}
        headers = {"accept": "application/json", "Content-Type": "application/json"}
        resp = requests.post(url, data=json.dumps(payload), headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        access = data.get("access")
        if not access:
            raise HTTPException(status_code=502, detail="EHS auth did not return access token")
        return LoginResponse(access=access)
    except requests.RequestException as e:
        if hasattr(e, "response") and e.response is not None and e.response.status_code == 401:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        raise HTTPException(status_code=502, detail=str(e))
