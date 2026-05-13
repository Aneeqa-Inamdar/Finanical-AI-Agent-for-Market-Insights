import numpy as np
import pandas as pd

def compute_performance_metrics(portfolio_values, trades_profits):
    """
    Computes quantitative performance metrics for system validation.
    
    Args:
        portfolio_values (list or np.array): Time-series of portfolio total value.
        trades_profits (list): List of realized profits/losses from individual closed trades.
        
    Returns:
        dict: A dictionary containing the computed metrics.
    """
    if not isinstance(portfolio_values, np.ndarray):
        portfolio_values = np.array(portfolio_values)
        
    if len(portfolio_values) == 0:
        return {"Error": "No portfolio data provided."}
        
    # 1. Total Profit
    initial_balance = portfolio_values[0]
    final_balance = portfolio_values[-1]
    total_profit = final_balance - initial_balance
    
    # 2. Win Rate
    if len(trades_profits) > 0:
        winning_trades = sum(1 for p in trades_profits if p > 0)
        win_rate = winning_trades / len(trades_profits)
    else:
        win_rate = 0.0
        
    # 3. Max Drawdown
    running_max = np.maximum.accumulate(portfolio_values)
    # Prevent division by zero if running_max is somehow 0
    with np.errstate(divide='ignore', invalid='ignore'):
        drawdowns = np.where(running_max > 0, (running_max - portfolio_values) / running_max, 0)
    max_drawdown = drawdowns.max() if len(drawdowns) > 0 else 0.0
        
    # 4. Simple Risk-Adjusted Return (Total Return / Max Drawdown)
    # Also known as a simplified Calmar Ratio
    total_return_pct = total_profit / initial_balance if initial_balance > 0 else 0
    if max_drawdown > 0:
        risk_adjusted_return = total_return_pct / max_drawdown
    else:
        risk_adjusted_return = total_return_pct

    return {
        "Total Profit ($)": round(total_profit, 2),
        "Win Rate (%)": round(win_rate * 100, 2),
        "Max Drawdown (%)": round(max_drawdown * 100, 2),
        "Risk-Adjusted Return": round(risk_adjusted_return, 3)
    }
