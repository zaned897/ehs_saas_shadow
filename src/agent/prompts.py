"""
Docstring for src/agent/prompts.py
"""

from src.config import settings
from typing import Optional

class PromptManager:
    @staticmethod
    def get_system_prompt(dynamic_instructions: Optional[str] = None) -> str:
        """
        Docstring for get_system_prompt method.
        """
        
        business_logic = dynamic_instructions or settings.system_prompt_dynamic
        
        url_enforcement = (
            f"\n\nCRITICAL CONFIGURATION:\n"
            f"**BASE URL:** {settings.base_url}\n"
            f"**NEVER use 'api.example.com'. ALWAYS start every request with {settings.base_url}**\n"
        )

        full_prompt = (
            f"{settings.system_prompt_base}\n"
            f"{url_enforcement}\n"
            f"--- BUSINESS LOGIC ---\n"
            f"{business_logic}"
        )
        
        return full_prompt
