"""
Docstring for tests.tests_foundations
"""

import sys
import os

sys.path.append(os.getcwd())

from src.config import Config
from src.auth.token_manager import TokenManager
from src.utils.openapi_loader import load_and_filter_spec

def run_tests():

    try:
        Config.validate()
        print("Config vars are present, this is not guarantee for OpenAI api key")
    except Exception as e:
        print(f"! Config error: {e}")
        return
    
    tm = TokenManager()
    token = tm.get_token()
    if token and len(token) > 20:
        print("Auth: Token retrieved successfully.")
    else:
        print("! Auth: Failed to retrieve a token")


    spec = load_and_filter_spec(
        Config.OPENAPI_PATH,
        "https://api-staging.napsehs.com"
        )
    
    if spec and "paths" in spec:
        print("Spec: Structure Valid.")
    else: 
        print("! Spec: Structure Invalid.")


if __name__ == "__main__":
    run_tests()
