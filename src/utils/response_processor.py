"""
Docstring for src.utils.response_processor
"""

import json
from typing import Any

KEYS_TO_IGNORE = {
    "createdAt", "updatedAt", "created", "updated", 
    "color", "textColor", "daysRemainingColor", 
    "logo", "logoFile", "icon", "file",
    "modifiedBy", "permissions", 
    "hasModal", "modalName", "hasMailer", "mailerName"
}

def compress_api_response(data: Any, max_list_items: int = 3, depth: int = 0) -> Any:
    """
    Remove unnecessary details from API responses to create a concise summary.
    """
    
    if isinstance(data, list):
        current_limit = max_list_items if depth == 0 else 1 
        
        if len(data) == 0:
            return []
            
        if len(data) > current_limit:
            preview = [compress_api_response(item, max_list_items, depth + 1) for item in data[:current_limit]]
            return {
                "list_summary": f"({len(data)} items total)",
                "items": preview
            }
        return [compress_api_response(item, max_list_items, depth + 1) for item in data]

    elif isinstance(data, dict):
        summary = {}
        if depth == 0 and "totalCount" in data:
            summary["_META_TOTAL_COUNT"] = data["totalCount"]
            
        clean_dict = {}
        for k, v in data.items():
            if k in KEYS_TO_IGNORE:
                continue
                
            if v is None or v == "" or v == []:
                continue
            
            if depth > 2 and isinstance(v, (dict, list)):
                clean_dict[k] = "..."
                continue

            clean_dict[k] = compress_api_response(v, max_list_items, depth + 1)
            
        return {**summary, **clean_dict}

    return data

def smart_json_dumps(data: Any) -> str:
    compressed = compress_api_response(data)
    return json.dumps(compressed, ensure_ascii=False)


if __name__ == "__main__":
    mock_big_response = {
        "pageNumber": 1,
        "pageSize": 50,
        "totalCount": 842,
        "data": [{"id": i, "status": "Expired", "null_field": None, "empty": ""} for i in range(100)] # 100 items
    }

    print("--- ORIGINAL JSON (Simulated 100 items) ---")
    print(f"Items in data: {len(mock_big_response['data'])}")

    print("\n--- COMPRESSED JSON (What the Agent will see) ---")
    print(smart_json_dumps(mock_big_response))
