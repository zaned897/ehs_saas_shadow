import time
import requests

from src.config import Config


class LLMConfigClient:
    def __init__(self):
        self._token = None
        self._expires_at = 0

    def get_access_token(self):
        if self._token and time.time() < self._expires_at:
            return self._token

        if not Config.LLM_CONFIG_EMAIL or not Config.LLM_CONFIG_PASSWORD:
            return None

        url = self._build_url(Config.LLM_CONFIG_TOKEN_PATH)
        payload = {
            "email": Config.LLM_CONFIG_EMAIL,
            "password": Config.LLM_CONFIG_PASSWORD
        }
        response = requests.post(url, json=payload, timeout=Config.LLM_CONFIG_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        token = data.get("access")
        if not token:
            raise ValueError("Response missing access token")

        self._token = token
        self._expires_at = time.time() + (60 * Config.LLM_CONFIG_TOKEN_TTL_MINUTES)
        return self._token

    def fetch_configuration(self, auth_header: str | None = None):
        if not Config.LLM_CONFIG_ENABLED:
            return None

        if Config.AUTH_MODE == "passthrough":
            token = self._token_from_header(auth_header)
        else:
            token = self.get_access_token()
        if not token:
            return None

        url = self._build_url(Config.LLM_CONFIG_ENDPOINT_PATH)
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(url, headers=headers, timeout=Config.LLM_CONFIG_TIMEOUT)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = response.json()
        return self._normalize(data)

    def _build_url(self, path: str):
        base = (Config.LLM_CONFIG_BASE_URL or Config.EHS_AUTH_BASE_URL).rstrip("/")
        if not path.startswith("/"):
            path = "/" + path
        return f"{base}{path}"

    def _token_from_header(self, auth_header: str | None):
        if not auth_header:
            return None
        value = auth_header.strip()
        if value.lower().startswith("bearer "):
            return value[7:].strip()
        return value

    def _normalize(self, config):
        if not isinstance(config, dict):
            return None

        normalized = {"raw": config}

        credentials = config.get("credentials")
        if isinstance(credentials, dict):
            normalized["credentials"] = dict(credentials)
            api_key = credentials.get("api_key")
            if api_key:
                normalized["api_key"] = api_key

        provider = config.get("provider")
        if provider:
            normalized["provider"] = str(provider)

        model = config.get("model")
        if isinstance(model, dict):
            model_name = model.get("model_id") or model.get("name") or model.get("id")
            if model_name:
                normalized["model_name"] = model_name
            if "temperature" in model and model.get("temperature") is not None:
                normalized["temperature"] = float(model.get("temperature"))

        personality = config.get("personality")
        if isinstance(personality, dict):
            prompt = personality.get("prompt")
            if prompt:
                normalized["system_prompt_dynamic"] = prompt
        prompt = config.get("personality_prompt")
        if prompt:
            normalized["system_prompt_dynamic"] = prompt

        if "api_key" in config and config.get("api_key"):
            normalized["api_key"] = config.get("api_key")

        if not normalized or normalized == {"raw": config}:
            return {"raw": config}

        return normalized
