"""
Docstring for src.agent.repository
"""

from typing import List
from psycopg_pool import ConnectionPool

class SessionRepository:
    def __init__(self, pool:ConnectionPool):
        self.pool = pool

    def list_thread_ids(self, limit: int = 20, offset: int = 0) -> List[str]:
        query = """
            SELECT DISTINCT thread_id
            FROM checkpoints
            ORDER BY thread_id DESC
            LIMIT %s OFFSET %s
        """

        try:
            with self.pool.connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, (limit, offset))
                    rows = cur.fetchall()
                    return [row[0] for row in rows]
        except Exception as e:
            print(f"Repository Error: {e}")
            raise e
        
