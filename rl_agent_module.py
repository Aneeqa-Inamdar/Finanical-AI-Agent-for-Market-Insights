import pandas as pd

class RLAgent:
    def __init__(self):
        # Initialize model architecture here (e.g., loading a stable-baselines3 model)
        pass
        
    def get_action(self, state_row: pd.Series) -> str:
        """
        Given the current state with indicators, return 'Buy', 'Sell', or 'Hold'.
        
        Note: This is a placeholder heuristic to demonstrate the flow. 
        In production, replace with: action = self.model.predict(state_row)
        """
        rsi = state_row.get('RSI', 50)
        
        if isinstance(rsi, pd.Series):
            rsi = rsi.iloc[0]
            
        if pd.isna(rsi):
            return "Hold"
        elif rsi < 30:
            return "Buy"
        elif rsi > 70:
            return "Sell"
        else:
            return "Hold"
