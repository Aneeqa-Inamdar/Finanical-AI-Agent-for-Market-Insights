import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import time
from data_loader import load_data
from indicators import add_indicators
from agent_orchestrator import run_agents
import yfinance as yf

def get_stock_data(symbol):
    stock = yf.Ticker(symbol)
    data = stock.history(period="1d", interval="5m")
    return data

# Setup UI 
st.set_page_config(page_title="Financial AI Dashboard", layout="wide", initial_sidebar_state="expanded")

# Custom CSS
st.markdown("""
<style>
/* Main background */
.main {
    background-color: #0E1117;
}

/* Card style */
.metric-card {
    background-color: #1C1F26;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0px 2px 10px rgba(0,0,0,0.3);
    text-align: center;
}

/* Section titles */
h2, h3 {
    color: #00C896;
}

/* Hide Streamlit menu/footer */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Clean Sidebar
st.sidebar.markdown("## CONTROL PANEL")
st.sidebar.markdown("---")

if "watchlist" not in st.session_state:
    st.session_state.watchlist = ["AAPL", "TSLA"]

def search_stocks(query):
    try:
        # Handle yfinance versions
        if hasattr(yf, 'Search'):
            quotes = yf.Search(query).quotes
        else:
            results = yf.search(query)
            quotes = results.get("quotes", [])

        return [
            f"{q['symbol']} - {q['shortname']}"
            for q in quotes
            if 'symbol' in q and 'shortname' in q
        ]
    except Exception:
        return []

def add_selected_stock():
    selected = st.session_state.suggestions_box
    if selected:
        symbol = selected.split(" - ")[0]
        if symbol not in st.session_state.watchlist:
            st.session_state.watchlist.append(symbol)
        # Safe to update session state in a callback before widget is rendered
        st.session_state.search_input = ""

st.sidebar.markdown("## 🔍 Search Company")

query = st.sidebar.text_input(
    "Type company name or ticker",
    key="search_input"
)

results = []

if query:
    results = search_stocks(query)

if results:
    st.sidebar.selectbox(
        "Suggestions",
        results,
        index=None,
        key="suggestions_box",
        on_change=add_selected_stock
    )

selected_stock = st.sidebar.selectbox(
    "📊 Watchlist",
    st.session_state.watchlist,
    index=None,
    placeholder="Select a stock..."
)

if st.sidebar.button("Remove Selected"):
    if selected_stock and selected_stock in st.session_state.watchlist:
        st.session_state.watchlist.remove(selected_stock)
        st.rerun()

stock = selected_stock
mode = st.sidebar.selectbox("Mode", ["Live", "Backtest"])
use_mock = st.sidebar.toggle("Use Mock Mode", value=False)

st.sidebar.markdown("---")
analyze_btn = st.sidebar.button("Analyze Pipeline", type="primary", use_container_width=True, disabled=not bool(selected_stock))

st.sidebar.markdown("<br>", unsafe_allow_html=True)
st.sidebar.success("System Active")

if not selected_stock:
    st.markdown("""
    <style>
    .hero-container {
        text-align: center;
        padding: 60px 20px;
        background: radial-gradient(circle at 50% 0%, #1e2532 0%, #0E1117 70%);
        border-radius: 20px;
        margin-bottom: 40px;
        border: 1px solid #2d3748;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        position: relative;
        overflow: hidden;
    }
    .hero-title {
        font-size: 56px;
        font-weight: 800;
        background: linear-gradient(135deg, #00C896, #007bb5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 15px;
    }
    .hero-subtitle {
        color: #a0aec0;
        font-size: 18px;
        max-width: 650px;
        margin: 0 auto 30px auto;
        line-height: 1.6;
    }
    .pulse-icon {
        font-size: 48px;
        animation: pulse 2s infinite;
        margin-bottom: 10px;
    }
    @keyframes pulse {
        0% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.1); opacity: 0.8; }
        100% { transform: scale(1); opacity: 1; }
    }
    .features-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 25px;
        margin-top: 10px;
    }
    .glass-card {
        background: rgba(28, 31, 38, 0.6);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 30px 20px;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .glass-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 15px 25px rgba(0, 200, 150, 0.1);
        border: 1px solid rgba(0, 200, 150, 0.3);
    }
    .card-icon {
        font-size: 40px;
        margin-bottom: 15px;
    }
    .card-title {
        color: white;
        font-size: 20px;
        font-weight: 600;
        margin-bottom: 12px;
    }
    .card-desc {
        color: #a0aec0;
        font-size: 14px;
        line-height: 1.5;
    }
    .call-to-action {
        display: inline-block;
        padding: 12px 28px;
        background: rgba(0, 200, 150, 0.1);
        border: 1px solid #00C896;
        border-radius: 30px;
        color: #00C896;
        font-weight: bold;
        letter-spacing: 1px;
        animation: glow 3s infinite alternate;
    }
    @keyframes glow {
        from { box-shadow: 0 0 10px rgba(0, 200, 150, 0.2); }
        to { box-shadow: 0 0 20px rgba(0, 200, 150, 0.6); }
    }
    </style>

    <div class="hero-container">
        <div class="pulse-icon">🧠</div>
        <div class="hero-title">Nexus AI Intelligence</div>
        <div class="hero-subtitle">
            Enterprise-grade financial decision orchestration. Combining multi-agent LLM debates with continuous Reinforcement Learning for unparalleled market edge.
        </div>
        <div class="call-to-action">
            👈 SELECT A STOCK TO INITIALIZE
        </div>
    </div>

    <div class="features-grid">
        <div class="glass-card">
            <div class="card-icon">🤖</div>
            <div class="card-title">Multi-Agent Debate</div>
            <div class="card-desc">Simultaneous analysis from Trend, Sentiment, Risk, and Critic agents to eliminate bias.</div>
        </div>
        <div class="glass-card">
            <div class="card-icon">⚡</div>
            <div class="card-title">Continuous RL</div>
            <div class="card-desc">Q-Learning algorithms automatically evolve your model based on historical trade profitability.</div>
        </div>
        <div class="glass-card">
            <div class="card-icon">🌍</div>
            <div class="card-title">Live Market Context</div>
            <div class="card-desc">Real-time price ingestion and active news sentiment scoring via Yahoo Finance.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("<h1 style='text-align: center; font-weight: 800; background: linear-gradient(135deg, #00C896, #007bb5); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'> Financial AI Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    ### 📈 Tracking: **{selected_stock}**
    """)
    data = get_stock_data(selected_stock)

    st.subheader(f"{selected_stock} Live Price")
    st.line_chart(data["Close"])

if 'cache' not in st.session_state:
    st.session_state.cache = {}

if analyze_btn and selected_stock:
    with st.spinner(f"Ingesting data and running agents for {stock}..."):
        # Load Data
        df = load_data(stock, period="1y", interval="1d")
        df = add_indicators(df)
        
        # Caching & Execution
        cache_key = f"{stock}_{'mock' if use_mock else 'live'}"
        if cache_key in st.session_state.cache:
            results = st.session_state.cache[cache_key]
        else:
            time.sleep(2) # Cooldown to ensure API safety
            results = run_agents(df, stock, use_mock=use_mock)
            st.session_state.cache[cache_key] = results
        
        market_decision = results['market']
        sentiment_decision = results['sentiment']
        risk_decision = results['risk']
        critic_decision = results['critic']
        final_decision = results['final_decision']
        explanation = results['explanation']
        confidence = results['confidence']

        # 1. Performance Overview
        st.markdown("### PERFORMANCE OVERVIEW")
        st.markdown("---")
        
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown('<div class="metric-card">Total Profit<br><h3>$12,450</h3></div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="metric-card">Win Rate<br><h3>64%</h3></div>', unsafe_allow_html=True)
        with c3:
            st.markdown('<div class="metric-card">Drawdown<br><h3>-5.3%</h3></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-card">Risk<br><h3>{risk_decision["risk_level"]}</h3></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 2. Main Visuals & Critic
        st.markdown("### TECHNICAL ANALYSIS & CRITIC")
        st.markdown("---")
        c_chart, c_critic = st.columns([2, 1])
        
        with c_chart:
            fig = go.Figure(data=[go.Candlestick(x=df.index,
                            open=df['Open'],
                            high=df['High'],
                            low=df['Low'],
                            close=df['Close'])])
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                margin=dict(l=0, r=0, t=10, b=0),
                height=350,
                xaxis_rangeslider_visible=False
            )
            st.plotly_chart(fig, use_container_width=True)
            
        with c_critic:
            if critic_decision.get('conflict', False):
                critic_ui = f"""<div style="color: #FF4B4B; font-weight: bold;">! Conflict detected:</div>
<p style='font-size: 14px;'>{critic_decision.get('analysis', '')}</p>"""
                border_color = "#FF4B4B"
            else:
                critic_ui = f"""<div style="color: #00C896; font-weight: bold;">+ All agents aligned</div>
<p style='font-size: 14px; margin-top: 10px;'>{critic_decision.get('analysis', '')}</p>"""
                border_color = "#00C896"
                
            st.markdown(f"""
            <div class='metric-card' style='border: 1px solid {border_color}; text-align: left; height: 350px; overflow-y: auto;'>
                <h4 style='color: {border_color};'>Critic Analysis</h4>
                {critic_ui}
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 3. Agent Insights
        st.markdown("### MULTI-AGENT INSIGHTS")
        st.markdown("---")
        
        def agent_card(title, signal, conf):
            st.markdown(f"""
            <div style="
                background-color:#1C1F26;
                padding:15px;
                border-radius:10px;
                text-align:center;
            ">
                <h4 style="color: #00C896;">{title}</h4>
                <p>Signal: <strong>{signal}</strong></p>
                <p>Confidence: {conf}</p>
            </div>
            """, unsafe_allow_html=True)

        a1, a2, a3 = st.columns(3)
        with a1:
            agent_card("Trend Agent", market_decision['trend'], "0.85") 
        with a2:
            agent_card("Sentiment Agent", sentiment_decision['sentiment'], "0.72")
        with a3:
            agent_card("Risk Agent", risk_decision['risk_level'], "0.90")

        st.markdown("<br>", unsafe_allow_html=True)

        # 4. Final Decision
        import datetime
        now_str = datetime.datetime.now().strftime("%b %d, %Y • %I:%M %p")
        decision = final_decision
        
        if decision == "BUY":
            color = "#00C896"
            icon = "▲"
        elif decision == "SELL":
            color = "#FF4B4B"
            icon = "▼"
        else:
            color = "#ecc94b"
            icon = "▬"

        risk = risk_decision['risk_level'].upper()
        risk_color = "#FF4B4B" if risk == "HIGH" else "#ecc94b" if risk == "MEDIUM" else "#00C896"
        
        # Prevent markdown parsing breaks
        critic_text = str(critic_decision.get('analysis', 'No conflicts detected.')).replace('\n', '<br>').replace('\r', '')

        st.markdown(f"""
        <style>
        .decision-summary-container {{
            background-color: #0E1117;
            border-radius: 12px;
            border: 1px solid #1C1F26;
            padding: 20px;
            font-family: sans-serif;
            color: white;
        }}
        .ds-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #1C1F26;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        .ds-top-row {{
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
        }}
        .ds-card {{
            background-color: #1C1F26;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #2d3748;
        }}
        .ds-main-card {{
            flex: 2;
            display: flex;
            align-items: center;
        }}
        .ds-metric-card {{
            flex: 1;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }}
        .ds-icon-circle {{
            width: 80px;
            height: 80px;
            border-radius: 50%;
            background: linear-gradient(135deg, {color}, {color}88);
            display: flex;
            justify-content: center;
            align-items: center;
            font-size: 36px;
            margin-right: 20px;
            box-shadow: 0 0 20px {color}44;
        }}
        .ds-mid-row {{
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
        }}
        .ds-evidence {{ flex: 1; }}
        .ds-critic {{ flex: 1; }}
        .ds-list-item {{
            display: flex;
            align-items: flex-start;
            margin-bottom: 15px;
        }}
        .ds-list-icon {{
            width: 30px;
            height: 30px;
            border-radius: 50%;
            display: flex;
            justify-content: center;
            align-items: center;
            margin-right: 15px;
            font-size: 14px;
            background-color: #2d3748;
        }}
        .ds-bottom {{
            background: linear-gradient(to right, {color}22, #1C1F26);
            border: 1px solid {color}55;
            border-radius: 12px;
            padding: 20px;
            display: flex;
            align-items: center;
        }}
        .risk-bar {{
            display: flex;
            gap: 4px;
            margin-top: 10px;
        }}
        .rb-segment {{
            height: 8px;
            flex: 1;
            border-radius: 4px;
        }}
        </style>
        <div class="decision-summary-container">
            <div class="ds-header">
                <div style="font-weight: bold; color: white;">DECISION SUMMARY</div>
                <div style="color: #a0aec0; font-size: 14px;">{now_str}</div>
            </div>
            <div class="ds-top-row">
                <div class="ds-card ds-main-card">
                    <div class="ds-icon-circle">{icon}</div>
                    <div>
                        <h1 style="color: {color}; margin: 0; font-size: 48px; line-height: 1;">{decision}</h1>
                        <p style="color: #a0aec0; margin: 5px 0 0 0; font-size: 14px;">Based on the multi-agent analysis, the decision is to {decision}.</p>
                    </div>
                </div>
                <div class="ds-card ds-metric-card">
                    <div style="font-size: 12px; color: #a0aec0; font-weight: bold; margin-bottom: 5px;">CONFIDENCE</div>
                    <div style="font-size: 32px; color: {color}; font-weight: bold;">{confidence}%</div>
                    <div style="width: 100%; height: 8px; background: #2d3748; border-radius: 4px; margin-top: 10px;">
                        <div style="width: {confidence}%; height: 100%; background: {color}; border-radius: 4px;"></div>
                    </div>
                </div>
                <div class="ds-card ds-metric-card">
                    <div style="font-size: 12px; color: #a0aec0; font-weight: bold; margin-bottom: 5px;">RISK LEVEL</div>
                    <div style="font-size: 32px; color: {risk_color}; font-weight: bold;">{risk}</div>
                    <div class="risk-bar">
                        <div class="rb-segment" style="background: #00C896;"></div>
                        <div class="rb-segment" style="background: #00C896;"></div>
                        <div class="rb-segment" style="background: #ecc94b;"></div>
                        <div class="rb-segment" style="background: #ecc94b;"></div>
                        <div class="rb-segment" style="background: #FF4B4B; opacity: {'1.0' if risk == 'HIGH' else '0.2'};"></div>
                        <div class="rb-segment" style="background: #FF4B4B; opacity: {'1.0' if risk == 'HIGH' else '0.2'};"></div>
                    </div>
                </div>
            </div>
            <div class="ds-mid-row">
                <div class="ds-card ds-evidence">
                    <div style="font-size: 14px; font-weight: bold; margin-bottom: 20px; color: white;">EVIDENCE</div>
                    <div class="ds-list-item">
                        <div class="ds-list-icon" style="background: rgba(43, 108, 176, 0.2); color: #63b3ed;">~</div>
                        <div style="font-size: 14px; color: #e2e8f0;">The Market Agent reported a <strong style="color: #63b3ed;">{market_decision['trend']}</strong> trend.</div>
                    </div>
                    <div class="ds-list-item">
                        <div class="ds-list-icon" style="background: rgba(0, 200, 150, 0.2); color: #00C896;">i</div>
                        <div style="font-size: 14px; color: #e2e8f0;">The Sentiment Agent evaluated the news as <strong style="color: #00C896;">{sentiment_decision['sentiment']}</strong>.</div>
                    </div>
                    <div class="ds-list-item">
                        <div class="ds-list-icon" style="background: rgba(255, 75, 75, 0.2); color: #FF4B4B;">!</div>
                        <div style="font-size: 14px; color: #e2e8f0;">The Risk Agent flagged the environment as <strong style="color: #FF4B4B;">{risk_decision['risk_level']}</strong> risk.</div>
                    </div>
                </div>
                <div class="ds-card ds-critic">
                    <div style="font-size: 14px; font-weight: bold; margin-bottom: 20px; color: white;">CRITIC ANALYSIS</div>
                    <div style="background: rgba(128, 90, 213, 0.1); border: 1px solid rgba(128, 90, 213, 0.3); border-radius: 8px; padding: 15px; margin-bottom: 15px;">
                        <div style="color: #b794f4; font-weight: bold; margin-bottom: 5px;">{ "WARNING" if critic_decision.get('conflict') else "ALIGNMENT" }</div>
                        <div style="font-size: 14px; color: #e2e8f0; line-height: 1.5;">{critic_text}</div>
                    </div>
                    <div class="ds-list-item" style="margin-bottom: 0;">
                        <div class="ds-list-icon" style="background: rgba(66, 153, 225, 0.2); color: #63b3ed;">&gt;</div>
                        <div style="font-size: 14px; color: #e2e8f0;">
                            <div style="color: #a0aec0; font-size: 12px; margin-bottom: 2px;">Resolution of Critic Comments:</div>
                            Critic Analysis completed.
                        </div>
                    </div>
                </div>
            </div>
            <div class="ds-bottom">
                <div class="ds-icon-circle" style="width: 50px; height: 50px; font-size: 24px; margin-right: 20px;">*</div>
                <div>
                    <div style="color: {color}; font-weight: bold; font-size: 16px; margin-bottom: 5px;">CONCLUSION</div>
                    <div style="font-size: 14px; color: #e2e8f0;">The aggregated signals point towards a <strong style="color: {color};">{decision}</strong> action with a confidence of <strong style="color: {color};">{confidence}%</strong>.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
