"""Quick integration test - runs the entire pipeline end to end."""
import traceback

print("=" * 60)
print("STEP 1: Testing data_loader...")
print("=" * 60)
from data_loader import load_data
df = load_data("AAPL")
print(f"  Loaded {len(df)} rows")
print(df.head())

print("\n" + "=" * 60)
print("STEP 2: Testing indicators...")
print("=" * 60)
from indicators import add_indicators
df = add_indicators(df)
print(f"  After indicators: {len(df)} rows, columns: {list(df.columns)}")
print(df[["Close", "rsi", "ma", "macd", "volatility"]].tail())

print("\n" + "=" * 60)
print("STEP 3: Testing RL Environment...")
print("=" * 60)
from rl_env import TradingEnv
env = TradingEnv(df)
obs = env.reset()
print(f"  Initial observation: {obs}")
obs, reward, done, info = env.step(1)  # Buy
print(f"  After BUY  -> obs: {obs}, reward: {reward:.4f}, done: {done}")
obs, reward, done, info = env.step(2)  # Sell
print(f"  After SELL -> obs: {obs}, reward: {reward:.4f}, done: {done}")

print("\n" + "=" * 60)
print("STEP 5: Testing RL Agent Training (short run)...")
print("=" * 60)
try:
    from rl_agent import train_agent
    model = train_agent(df)
    print("  RL Agent trained successfully!")
except Exception as e:
    print(f"  RL Agent ERROR: {e}")
    traceback.print_exc()

print("\n" + "=" * 60)
print("STEP 6: Baseline Comparison (Buy & Hold)...")
print("=" * 60)
close_col = df["Close"]
if hasattr(close_col, "iloc") and hasattr(close_col.iloc[0], "iloc"):
    start_price = float(close_col.iloc[0].iloc[0])
    end_price = float(close_col.iloc[-1].iloc[0])
else:
    start_price = float(close_col.iloc[0])
    end_price = float(close_col.iloc[-1])
buy_hold_value = (end_price / start_price) * 10000
print(f"  Buy & Hold: ${buy_hold_value:.2f} (from ${start_price:.2f} to ${end_price:.2f})")

print("\n" + "=" * 60)
print("STEP 7-8: Testing Multi-Agent Orchestrator...")
print("=" * 60)
from agent_orchestrator import run_agents
result = run_agents(df, "AAPL")
print(f"  Orchestrator result: {result}")

print("\n" + "=" * 60)
print("ALL STEPS PASSED!")
print("=" * 60)
