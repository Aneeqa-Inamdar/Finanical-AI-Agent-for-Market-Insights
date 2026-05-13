import yfinance as yf
import pandas as pd

def load_data(symbol="AAPL", period="60d", interval="5m"):
    # Fetch live up-to-the-minute data spanning the latest periods
    df = yf.download(symbol, period=period, interval=interval)
    
    # yfinance sometimes returns MultiIndex columns. Flatten if necessary
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
        
    df.dropna(inplace=True)
    return df

if __name__ == "__main__":
    df = load_data()
    print("Data Loader output:")
    print(df.tail())
