import sys
import os

# Ensure project structure allows imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.llm_agents import invoke_with_fallback

print("Testing Fallback router...")
try:
    res = invoke_with_fallback("Respond simply with 'Hello!'")
    print(f"\nSUCCESS! Result: {res}")
except Exception as e:
    print(f"\nFAILURE! {e}")
