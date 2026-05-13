import pandas as pd
import numpy as np

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add technical indicators like RSI and MACD to the dataframe.
    """
    if df.empty:
        return df
        
    df_copy = df.copy()
    
    # yfinance sometimes returns MultiIndex columns if multiple tickers are passed, 
    # but for a single ticker 'Close' is usually a single column or part of MultiIndex. 
    # We will try to handle a simple dataframe structure.
    
    close_series = df_copy['Close']
    if isinstance(close_series, pd.DataFrame):
        close_series = close_series.iloc[:, 0]
    
    # Calculate simple RSI
    delta = close_series.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ema_up = up.ewm(com=13, adjust=False).mean()
    ema_down = down.ewm(com=13, adjust=False).mean()
    rs = ema_up / ema_down
    df_copy['RSI'] = 100 - (100 / (1 + rs))

    # Calculate MACD
    exp1 = close_series.ewm(span=12, adjust=False).mean()
    exp2 = close_series.ewm(span=26, adjust=False).mean()
    macd = exp1 - exp2
    signal = macd.ewm(span=9, adjust=False).mean()
    df_copy['MACD'] = macd
    df_copy['MACD_Signal'] = signal

    return df_copy
