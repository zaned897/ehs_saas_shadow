"""
src/utils/callbacks.py
"""
import logging
from typing import Any, Dict, List

from langchain_core.callbacks.base import BaseCallbackHandler
from langchain_core.outputs import LLMResult

logger = logging.getLogger(__name__)


class AgentThoughtLogger(BaseCallbackHandler):
    """Registra la cadena de pensamiento y acciones del agente."""

    def on_llm_start(
        self, serialized: Dict[str, Any], prompts: List[str], **kwargs: Any
    ) -> None:
        logger.info("Agente analizando contexto y planeando...")
        logger.debug(f"Prompts inyectados: {prompts}")

    def on_tool_start(
        self, serialized: Dict[str, Any], input_str: str, **kwargs: Any
    ) -> None:
        tool_name = serialized.get("name", "Unknown")
        logger.info(f"️Ejecutando herramienta: {tool_name} | Input: {input_str}")

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        logger.info("Ciclo de pensamiento del LLM completado.")
