import os
from langchain_google_genai import ChatGoogleGenerativeAI
import yfinance as yf
import requests
from bs4 import BeautifulSoup
import json
import time

# Fill in your API keys here
API_KEYS = [
    os.getenv("GEMINI_API_KEY", "AIzaSyCdxJ7NxOC0bxVrgwHJF2Mz0gyoNovCPVk"),
    "AIzaSyCRZk7VkeBKOmdp8IioLZHRtO_fAKhOfN4",
    "AIzaSyCvtrDqVT0tZ2xrEajYCxcEhM9s3QtNY1M",
    "AIzaSyCo3nzB1OXj7TeMFyN4G3V1lJ59RGjR9YI",
    "AIzaSyD_ExampleNewAPIKeyToFollowUserReqs"
]
current_key_index = 0

def invoke_with_fallback(prompt):
    """Attempt to invoke the LLM using a strict global Round-Robin strategy to distribute the rate limits evenly."""
    global current_key_index
    attempts = 0
    
    last_exception = None

    while attempts < len(API_KEYS):
        # FORCIBLY ROTATE THE INDEX EVERY CALL TO LOAD-BALANCE ACROSS ALL KEYS
        current_key_index = (current_key_index + 1) % len(API_KEYS)
        key_to_use = API_KEYS[current_key_index]
        
        # Transparent logging of which key we are testing to prove distribution
        with open("key_tracking.log", "a") as f: f.write(f"Testing Key Index [{current_key_index}]...\n")
        
        # Skip placeholders safely
        if not key_to_use or "HERE" in key_to_use or key_to_use == "":
            attempts += 1
            continue

        llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=key_to_use, temperature=0.2, max_retries=0)
        
        try:
            time.sleep(1) # Base network buffer
            response = llm.invoke(prompt)
            return response.content
        except Exception as e:
            error_msg = str(e)
            print(f"Key {current_key_index} failed with: {error_msg[:100]}... Rolling to next key...")
            last_exception = e
            attempts += 1
                
    raise Exception(f"Iterated through all {attempts} API keys dynamically. All keys are completely exhausted. Last Google Error: {str(last_exception)}")

def fetch_news(symbol):
    url = f"https://finance.yahoo.com/quote/{symbol}/news"
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        headlines = [h3.text for h3 in soup.find_all('h3')][:5]
        return "\n".join(headlines) if headlines else "No recent news found."
    except Exception as e:
        return f"Error fetching news: {e}"

def get_market_data(symbol):
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="1mo")
        if hist.empty:
            return "No recent price data available."
        current_price = hist['Close'].iloc[-1]
        start_price = hist['Close'].iloc[0]
        trend = "Upward" if current_price > start_price else "Downward"
        change = ((current_price - start_price) / start_price) * 100
        return f"Current Price: ${current_price:.2f}\n1-Month Trend: {trend} ({change:.2f}%)\nMax High: ${hist['High'].max():.2f}\nMin Low: ${hist['Low'].min():.2f}"
    except Exception as e:
        return f"Error fetching market data: {e}"

def multi_agent_call(df, symbol):
    market_data = get_market_data(symbol)
    news = fetch_news(symbol)
    
    prompt = f"""You are a financial multi-agent system.

    Perform these roles sequentially to simulate an expert analytical debate:
    1. Market Agent → analyze trend based on price data.
    2. Sentiment Agent → analyze news context.
    3. Risk Agent → analyze volatility and risk.
    4. Critic Agent → detect conflicts or discrepancies between the three analyses.
    5. Decision Agent → finalize an investment decision with explainability.

    Input:
    Market Data: {market_data}
    News: {news}

    Return EXACTLY this STRICT JSON format (no markdown codeblocks):
    {{
        "market": {{
            "trend": "BULLISH",
            "confidence": 0.85,
            "reasoning": "..."
        }},
        "sentiment": {{
            "sentiment": "POSITIVE",
            "confidence": 0.70,
            "reasoning": "..."
        }},
        "risk": {{
            "risk_level": "LOW",
            "confidence": 0.90,
            "reasoning": "..."
        }},
        "critic": {{
            "conflict": false,
            "analysis": "..."
        }},
        "decision": {{
            "decision": "BUY",
            "confidence": 0.80,
            "reasoning": "..."
        }},
        "explanation": "Write your full markdown-friendly human explanation here covering market, sentiment, risk, and conflict..."
    }}
    """
    response_content = invoke_with_fallback(prompt)
    parsed = json.loads(response_content.strip('` \njson'))
    return parsed

