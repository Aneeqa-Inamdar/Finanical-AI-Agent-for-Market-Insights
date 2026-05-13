import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def sentiment_agent(symbol, df):
    try:
        # Extract the latest price and date Context so Gemini doesn't complain about real-time data
        latest_price = float(df["Close"].iloc[-1])
        latest_date = df.index[-1].strftime('%Y-%m-%d')
        
        # Using the latest Gemini 2.5 Flash model
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = (f"Act as a professional financial analyst evaluating {symbol} stock. "
                  f"The stock closed at ${latest_price:.2f} on {latest_date}. "
                  f"Based on this performance context, provide a market sentiment analysis. "
                  f"You MUST return EXACTLY a JSON object with NO markdown formatting, NO backticks. "
                  f"The JSON must have a 'signal' key (values: BUY, SELL, or HOLD) and a 'confidence' key (float between 0.0 and 1.0). "
                  f"Example: {{\"signal\": \"BUY\", \"confidence\": 0.72}}")
        response = model.generate_content(prompt)
        # Parse and return the JSON
        return json.loads(response.text.strip('` \njson'))
    except Exception as e:
        return {"signal": "HOLD", "confidence": 0.0}
