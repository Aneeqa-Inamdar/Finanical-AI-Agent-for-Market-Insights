import pandas as pd

class LLMAgent:
    def __init__(self, api_key=None):
        self.api_key = api_key
        # Initialize your OpenAI / Gemini client here
        
    def explain_action(self, ticker: str, action: str, state_row: pd.Series) -> str:
        """
        Produce a human-readable explanation for the RL agent's action.
        """
        close = state_row.get('Close', 'N/A')
        rsi = state_row.get('RSI', 'N/A')
        macd = state_row.get('MACD', 'N/A')
        
        # Handle potential pandas Series (if yfinance returns MultiIndex)
        if isinstance(close, pd.Series): close = close.iloc[0]
        if isinstance(rsi, pd.Series): rsi = rsi.iloc[0]
        if isinstance(macd, pd.Series): macd = macd.iloc[0]

        # Template for mock explanation
        explanation = f"**Agent Decision:** Based on the current input state, the policy output is **{action}** for {ticker}.\n\n"
        explanation += f"**Reasoning based on observed features:**\n"
        
        if isinstance(close, (int, float)) and not pd.isna(close):
            explanation += f"- **Current Price Context:** The asset closed at ${close:.2f}.\n"
            
        if isinstance(rsi, (int, float)) and not pd.isna(rsi):
            explanation += f"- **Momentum (RSI):** The RSI is currently {rsi:.2f}. "
            if rsi < 30:
                explanation += "This is typically considered 'oversold', suggesting potential upward price correction.\n"
            elif rsi > 70:
                explanation += "This is typically considered 'overbought', suggesting potential downward price correction.\n"
            else:
                explanation += "This reflects a neutral momentum state, not strongly biased heavily in either direction.\n"
        
        if isinstance(macd, (int, float)) and not pd.isna(macd):
            explanation += f"- **Trend (MACD):** The MACD value is {macd:.2f}.\n"
            
        explanation += "\n> *Note: This explanation is simulated by a rule-based mock LLM to demonstrate the pipeline. Connect a real LLM for complex context synthesis.*"
        
        return explanation
