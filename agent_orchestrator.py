from agents.llm_agents import multi_agent_call
from agents.mock_agents import market_agent, sentiment_agent, risk_agent, critic_agent, synthesizer_agent
import logging
import json
import os
import csv
from datetime import datetime
from rl_agent import get_rl_action, train_agent_from_trades

logging.basicConfig(filename='system_evaluation.log', level=logging.INFO, format='%(asctime)s - %(message)s')

def _combine_scores(llm_decision, llm_conf, rl_action):
    def to_score(dec, conf):
        if dec == "BUY": return conf
        if dec == "SELL": return -conf
        return 0.0
        
    llm_score = to_score(llm_decision, llm_conf)
    rl_score = to_score(rl_action, 1.0)
    
    final_score = 0.7 * llm_score + 0.3 * rl_score
    
    if final_score > 0.3:
        return "BUY", final_score
    elif final_score < -0.3:
        return "SELL", abs(final_score)
    else:
        return "HOLD", 1.0 - abs(final_score)

def _save_trade_log(symbol, decision, confidence, current_price):
    os.makedirs("data", exist_ok=True)
    trade_log_path = os.path.join("data", "trade_log.csv")
    file_exists = os.path.exists(trade_log_path)
    with open(trade_log_path, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["stock", "decision", "confidence", "price_at_decision", "date"])
        writer.writerow([symbol, decision, confidence, current_price, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])

def run_agents(df, symbol, use_mock=False):
    if use_mock:
        return _run_mock(df, symbol)
        
    try:
        response = multi_agent_call(df, symbol)
        
        llm_decision = response.get("decision", {}).get("decision", "HOLD")
        llm_conf = float(response.get("decision", {}).get("confidence", 0.0))
        
        rl_action = get_rl_action(df, symbol)
        final_decision, final_conf = _combine_scores(llm_decision, llm_conf, rl_action)

        results = {
            "market": response.get("market", {"trend": "CONSOLIDATING", "reasoning": "Fallback"}),
            "sentiment": response.get("sentiment", {"sentiment": "NEUTRAL", "reasoning": "Fallback"}),
            "risk": response.get("risk", {"risk_level": "MEDIUM", "reasoning": "Fallback"}),
            "critic": response.get("critic", {"conflict": False, "analysis": "Fallback"}),
            "final_decision": final_decision,
            "explanation": response.get("explanation", "No explanation available due to backend limits.") + f"\n\nRL Suggestion: {rl_action}",
            "confidence": final_conf * 100
        }
        logging.info(f"LLM Orchestrator | Symbol: {symbol} | Results: {json.dumps(results)}")
        
        current_price = df.iloc[-1]['Close'] if not df.empty else 0.0
        _save_trade_log(symbol, final_decision, results["confidence"], current_price)
        
        # Automatically update the RL model with the new trade history
        train_agent_from_trades()
        
        return results
    except Exception as e:
        print(f"API Failed, automatically falling back to mock... {e}")
        return _run_mock(df, symbol)

def _run_mock(df, symbol):
    m = market_agent(df, symbol)
    s = sentiment_agent(symbol)
    r = risk_agent(df, symbol)
    c = critic_agent(m, s, r)
    syn = synthesizer_agent(m, s, r, c)
    
    rl_action = get_rl_action(df, symbol)
    llm_decision = syn['decision']
    llm_conf = float(syn['confidence']) / 100.0
    final_decision, final_conf = _combine_scores(llm_decision, llm_conf, rl_action)
    
    results = {
        "market": {"trend": m['trend'], "reasoning": m['reasoning']},
        "sentiment": {"sentiment": s['sentiment'], "reasoning": s['reasoning']},
        "risk": {"risk_level": r['risk_level'], "reasoning": r['reasoning']},
        "critic": {"conflict": "CONFLICT" in c.get('report', ''), "analysis": c.get('report', '')},
        "final_decision": final_decision,
        "explanation": syn['explanation'] + f"\n\nRL Suggestion: {rl_action}",
        "confidence": final_conf * 100
    }
    logging.info(f"Mock Orchestrator | Symbol: {symbol} | Results: {json.dumps(results)}")
    
    current_price = df.iloc[-1]['Close'] if not df.empty else 0.0
    _save_trade_log(symbol, final_decision, results["confidence"], current_price)
    
    # Automatically update the RL model with the new trade history
    train_agent_from_trades()
    
    return results
