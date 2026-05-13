def trend_agent(data):
    close_price = data["Close"].iloc[-1]
    ma_price = data["ma"].iloc[-1]
    
    # Calculate confidence based on deviation from moving average
    deviation = abs(close_price - ma_price) / ma_price
    confidence = round(min(0.5 + (deviation / 0.05) * 0.49, 0.99), 2)
    
    if close_price > ma_price:
        return {"signal": "BUY", "confidence": confidence}
    return {"signal": "SELL", "confidence": confidence}
