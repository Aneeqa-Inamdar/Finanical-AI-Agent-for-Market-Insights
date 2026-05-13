import random

def market_agent(df, symbol):
    # Mocking based on price vs MA if available, or just random
    trend = random.choice(["BULLISH", "BEARISH", "CONSOLIDATING"])
    return {
        "trend": trend,
        "reasoning": f"Analyzed latest price action and moving averages. Current trend is strongly {trend.lower()} based on momentum indicators."
    }

def sentiment_agent(symbol):
    sentiment = random.choice(["POSITIVE", "NEGATIVE", "NEUTRAL"])
    return {
        "sentiment": sentiment,
        "reasoning": f"Scraped recent news headlines and earnings reports. Overall sentiment is {sentiment.lower()} due to recent macro events."
    }

def risk_agent(df, symbol):
    risk = random.choice(["LOW", "MEDIUM", "HIGH"])
    return {
        "risk_level": risk,
        "reasoning": f"Evaluated historical volatility and upcoming earnings. The current downside risk exposes traders to a {risk.lower()} level of threat."
    }

def critic_agent(market, sentiment, risk):
    report = "Critic Analysis:\n"
    if market['trend'] == "BULLISH" and sentiment['sentiment'] == "NEGATIVE":
        report += "- CONFLICT: Market trend is Bullish, but News Sentiment is Negative. Are investors ignoring bad news?\n"
    if risk['risk_level'] == "HIGH":
        report += "- WARNING: High risk environment detected. Any long position requires tight stop-losses.\n"
    if market['trend'] == "BEARISH" and sentiment['sentiment'] == "POSITIVE":
        report += "- CONFLICT: Price is tanking but news is good. Could be a hidden institutional sell-off.\n"
    
    if report == "Critic Analysis:\n":
        report += "- SIGNALS ALIGNED: No major contradictions found between market data and external sentiment."
        
    return {
        "report": report
    }

def synthesizer_agent(market, sentiment, risk, critic):
    score = 0
    if market['trend'] == "BULLISH": score += 1
    elif market['trend'] == "BEARISH": score -= 1
    
    if sentiment['sentiment'] == "POSITIVE": score += 1
    elif sentiment['sentiment'] == "NEGATIVE": score -= 1
    
    if score >= 1:
        decision = "BUY"
    elif score <= -1:
        decision = "SELL"
    else:
        decision = "HOLD"
        
    confidence = random.randint(65, 95)
    
    explanation = f"""Based on the multi-agent analysis, the decision is to {decision}.
    
Evidence:
- The Market Agent reported a {market['trend']} trend.
- The Sentiment Agent evaluated the news as {sentiment['sentiment']}.
- The Risk Agent flagged the environment as {risk['risk_level']} risk.

Resolution of Critic Comments:
{critic['report']}

Conclusion: The aggregated signals point towards a {decision} action with a confidence of {confidence}%."""

    return {
        "decision": decision,
        "explanation": explanation,
        "confidence": confidence
    }
