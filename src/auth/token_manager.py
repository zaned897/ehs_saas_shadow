"""
Docstring for src.auth.token_manager
"""

import time
import json
from typing import Optional
import requests

from src.config import Config


class TokenManager:
    def __init__(self, auth_mode: Optional[str] = None):
        self._token = None
        self._expires_at = 0
        self._auth_url = self._build_url(Config.EHS_AUTH_TOKEN_PATH)
        self._auth_mode = auth_mode or Config.AUTH_MODE

    def get_token(self, passthrough_auth_header: Optional[str] = None):
        if self._auth_mode == "passthrough":
            return self._token_from_header(passthrough_auth_header)
        if self._auth_mode == "static_token":
            return self._token_from_header(Config.API_AUTH_TOKEN)

        if self._token and time.time() < self._expires_at:
            print("Using cached token")
            return self._token

        print("Getting new token")

        headers = {
            "accept": "application/json",
            "Content-Type": "application/json"
        }
        if Config.API_CSRF_TOKEN:
            headers["X-CSRFTOKEN"] = Config.API_CSRF_TOKEN
        payload = {
            "email": Config.API_EMAIL,
            "password": Config.API_PASSWORD
        }

        try:
            response = requests.post(self._auth_url, headers=headers, data=json.dumps(payload))
            response.raise_for_status()
            data = response.json()
            self._token = data.get("access")

            if not self._token:
                raise ValueError("Response missing access token")

            self._expires_at = time.time() + (60 * 50)
            print("Token renewed")

            return self._token

        except Exception as e:
            print(f"Auth error: {e}")
            return None

    def _token_from_header(self, auth_header: Optional[str]):
        if not auth_header:
            return None
        value = auth_header.strip()
        if value.lower().startswith("bearer "):
            return value[7:].strip()
        return value

    def _build_url(self, path: str):
        base = Config.EHS_AUTH_BASE_URL.rstrip("/")
        if not path.startswith("/"):
            path = "/" + path
        return f"{base}{path}"

    def verify_token(self, auth_header: Optional[str]):
        token = self._token_from_header(auth_header)
        if not token:
            return False
        url = self._build_url(Config.EHS_AUTH_VERIFY_PATH)
        try:
            response = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                data=json.dumps({"token": token}),
                timeout=10
            )
            if response.status_code == 200:
                return True
            fallback = requests.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                timeout=10
            )
            return fallback.status_code == 200
        except Exception:
            return False
 