from fastapi import APIRouter

from src.config import settings as service_settings
from src.api.models import ConfigUpdate

router = APIRouter(tags=["Config"])


@router.get("/config")
def get_config():
    return {
        "model_name": service_settings.model_name,
        "temperature": service_settings.temperature,
        "system_prompt_dynamic": service_settings.system_prompt_dynamic,
        "base_url": service_settings.base_url,
    }


@router.post("/config")
def update_config(config: ConfigUpdate):
    if config.model_name:
        service_settings.model_name = config.model_name
    if config.temperature is not None:
        service_settings.temperature = config.temperature
    if config.system_prompt_dynamic is not None:
        service_settings.system_prompt_dynamic = str(config.system_prompt_dynamic)
    if config.base_url is not None:
        service_settings.base_url = str(config.base_url)
    return {"status": "updated", "current_settings": get_config()}
