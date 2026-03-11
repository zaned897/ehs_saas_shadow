import sys
import os

sys.path.append(os.getcwd())

from src.config import settings
from src.agent.core import build_agent_executor

print("Iniciando inspección del estado de la sesión...")
print("todos los imports correctos")
TARGET_SESSION_ID = "sess_thtijheai_1770350346663"

def inspect():

    print(f" Inspecting session {TARGET_SESSION_ID}...")

    try:
        adapter = build_agent_executor(model_name="gpt-4o")
    except Exception as e:
        print(f"Error conectado a db o api: {e}")
        return

    snapshot = adapter.graph.get_state(
        config = {"configurable": {"thread_id": TARGET_SESSION_ID}}
    )

    if not snapshot.values:
        print("La session existe per el estado esta vacio none.")
        return
    
    print("Estado recuperado estas son las claves dispinivoesoj")
    print("--"*20)
    print(f"KEYS: {snapshot.values.keys()}")
    print("--"*20)


    if "messages" in snapshot.values:
        msgs = snapshot.values["messages"]
        print(f"se encontrí la clave 0messages' con la {len(msgs)} mensajes")
        print(f"  topi de l primer mnesajes: {type(msgs[0])}")
        print(f"  conteniod dle primer menwsajes : {msgs[0].content[:50]}")
    else:
        print(" nose encontró la clave 'messages'")
    
    if "message_history" in snapshot.values:
        print("se encontrí la clave 'message_history'")
    else:
        print(" no existe 'message_history'.")

if __name__ == "__main__":
    inspect()
