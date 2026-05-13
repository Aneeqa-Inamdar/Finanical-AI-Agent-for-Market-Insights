import ta
import pandas as pd

def add_indicators(df):
    df_copy = df.copy()
    close_col = df_copy["Close"]
        
    df_copy["rsi"] = ta.momentum.RSIIndicator(close_col).rsi()
    df_copy["ma"] = close_col.rolling(window=10).mean()
    macd = ta.trend.MACD(close_col)
    df_copy["macd"] = macd.macd()
    df_copy["volatility"] = close_col.pct_change().rolling(10).std()
    
    df_copy.dropna(inplace=True)
    return df_copy
