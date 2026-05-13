def decision_agent(trend, sentiment, risk, rl_action=None):
    weights = {
        "trend": 0.3,
        "sentiment": 0.2,
        "risk": 0.2,
        "rl": 0.3
    }
    
    def get_signal_value(signal_str):
        if not signal_str: return 0
        if signal_str.upper() == "BUY": return 1
        if signal_str.upper() == "SELL": return -1
        return 0
        
    trend_score = get_signal_value(trend.get("signal", "HOLD")) * trend.get("confidence", 0.0) * weights["trend"]
    sentiment_score = get_signal_value(sentiment.get("signal", "HOLD")) * sentiment.get("confidence", 0.0) * weights["sentiment"]
    risk_score = get_signal_value(risk.get("signal", "HOLD")) * risk.get("confidence", 0.0) * weights["risk"]
    
    # RL agent has no explicit confidence returned right now, assuming 1.0
    rl_score = get_signal_value(rl_action) * 1.0 * weights["rl"]
    
    final_score = trend_score + sentiment_score + risk_score + rl_score
    
    if final_score > 0.2:
        decision = "BUY"
    elif final_score < -0.2:
        decision = "SELL"
    else:
        decision = "HOLD"
        
    return {
        "decision": decision,
        "final_score": round(final_score, 3)
    }

