from fastapi import FastAPI
from pydantic import BaseModel
from agents.llm_agents import market_agent, sentiment_agent, risk_agent, critic_agent, synthesizer_agent
import yfinance as yf

app = FastAPI(title="Financial AI Agent API")

class AnalysisRequest(BaseModel):
    symbol: str

@app.post("/api/analyze")
def analyze_stock(request: AnalysisRequest):
    symbol = request.symbol
    # Fetch placeholder or minimal data to satisfy agent interfaces
    # In full app, we would load historical data correctly here.
    
    # 1. Independent Agents
    market_result = market_agent(None, symbol)
    sentiment_result = sentiment_agent(symbol)
    risk_result = risk_agent(None, symbol)
    
    # 2. Critic layer
    critic_result = critic_agent(market_result, sentiment_result, risk_result)
    
    # 3. Final Decision
    final_decision = synthesizer_agent(market_result, sentiment_result, risk_result, critic_result)
    
    return {
        "agents": {
            "market": market_result,
            "sentiment": sentiment_result,
            "risk": risk_result,
            "critic": critic_result
        },
        "final_decision": final_decision
    }
