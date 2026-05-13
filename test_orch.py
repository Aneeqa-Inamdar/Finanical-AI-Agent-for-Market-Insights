import sys
import os

# Ensure imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from agent_orchestrator import run_agents
    from data_pipeline import load_data, add_indicators

    # Mock or fetch a tiny dataframe
    try:
        df = load_data("AAPL", period="1y", interval="1d")
        df = add_indicators(df)
        print("Data loaded. Running agents...")
        res = run_agents(df, "AAPL")
        print("\nSUCCESS! Parsed Output:")
        print(res)
    except Exception as e:
        import traceback
        print("\nERROR IN ORCHESTRATOR OR DATA:")
        traceback.print_exc()

except Exception as e:
    import traceback
    print("FATAL ERROR:")
    traceback.print_exc()
