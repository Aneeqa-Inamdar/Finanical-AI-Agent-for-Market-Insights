from data_module import fetch_data
from indicators_module import add_indicators
from rl_agent_module import RLAgent
from llm_module import LLMAgent

def run_system(ticker="AAPL", start_date="2023-01-01", end_date="2023-10-01"):
    print(f"--- Running Financial AI System for {ticker} ---")
    
    print("1. Fetching data...")
    df = fetch_data(ticker, start_date, end_date)
    
    print("2. Calculating indicators...")
    df = add_indicators(df)
    
    # Get the latest day's data
    latest_state = df.iloc[-1]
    
    print("3. RL Agent analyzing...")
    rl_agent = RLAgent()
    action = rl_agent.get_action(latest_state)
    
    print("4. LLM Agent formatting explanation...")
    llm_agent = LLMAgent()
    explanation = llm_agent.explain_action(ticker, action, latest_state)
    
    print("\n=== DASHBOARD MOCK OUTPUT ===")
    print(f"Decision: {action}")
    print("Explanation:\n" + explanation)
    print("===============================\n")
    
if __name__ == "__main__":
    run_system()
