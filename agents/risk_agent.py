def risk_agent(data):
    volatility = data["volatility"].iloc[-1]
    
    # Calculate confidence based on deviation from threshold
    deviation = abs(volatility - 0.02)
    confidence = round(min(0.5 + (deviation / 0.02) * 0.49, 0.99), 2)
    
    if volatility > 0.02:
        return {"signal": "SELL", "confidence": confidence}
    return {"signal": "BUY", "confidence": confidence}
