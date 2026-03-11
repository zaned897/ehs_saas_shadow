"""
Docstring for src.utils.response_processor
"""

import json
from langchain_community.utilities.requests import TextRequestsWrapper
from src.utils.response_processor import smart_json_dumps

class SmartRequestsWrapper(TextRequestsWrapper):
    """
    Wrapper for making smart HTTP requests with response processing.
    """
    
    def get(self, url: str, **kwargs) -> str:
        print(f"📡 SMART REQUEST: Intercepting GET {url}")
        try:
            response_text = super().get(url, **kwargs)
            
            try:
                data = json.loads(response_text)
                
                compressed_json = smart_json_dumps(data)
                
                orig_len = len(response_text)
                new_len = len(compressed_json)
                print(f"COMPRESSION: {orig_len} chars -> {new_len} chars (Saved {orig_len - new_len})")
                
                return compressed_json
                
            except json.JSONDecodeError:
                return response_text
                
        except Exception as e:
            return f"❌ Error executing request: {str(e)}"

    def _sanitize_kwargs(self, kwargs):
        if not kwargs:
            return {}
        safe = {}
        for key, value in kwargs.items():
            if key == "headers" and isinstance(value, dict):
                safe_headers = {}
                for hk, hv in value.items():
                    if hk.lower() == "authorization":
                        safe_headers[hk] = "Bearer ***"
                    else:
                        safe_headers[hk] = hv
                safe[key] = safe_headers
            else:
                safe[key] = value
        return safe
