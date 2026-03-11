"""
Docstring for src.utils.init_db
""" 

import time
import psycopg
from langgraph.checkpoint.postgres import PostgresSaver
from src.config import Config

def init_database():
    if Config.CHECKPOINT_BACKEND != "postgres":
        print("Skipping database initialization")
        return
    print("🔄 Initializing LangGraph Database Schema...")
    conn_str = f"postgresql://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}"
    
    max_retries = 5
    for i in range(max_retries):
        try:
            with psycopg.connect(conn_str, autocommit=True) as conn:
                checkpointer = PostgresSaver(conn)
                checkpointer.setup()
            print("✅ Database initialized successfully!")
            return
        except Exception as e:
            print(f"⚠️ Attempt {i+1}/{max_retries} failed: {e}")
            print("⏳ Waiting for Database...")
            time.sleep(2)
    
    print("❌ Could not initialize database after retries.")

if __name__ == "__main__":
    init_database()
