import sys
import os

sys.path.append(os.getcwd())

from src.agent.core import build_agent_executor

def test_execution():
    print("\n--- 🤖 Testing Phase 2: Agent Core ---")
    
    try:

        print("⚙️ Building Agent...")
        agent = build_agent_executor()
        print("✅ Agent Built Successfully.")
        
        question = "List the first 3 permits available."
        
        print(f"❓ Query: {question}")
        response = agent.invoke({"input": question})
        
        print("\n--- 🏁 Result ---")
        print(response.get('output'))
        
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    test_execution()
