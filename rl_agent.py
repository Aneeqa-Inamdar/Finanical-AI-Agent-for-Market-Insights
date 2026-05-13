import numpy as np
import pickle
import os
import pandas as pd
from reward import calculate_reward

class QLearningAgent:
    def __init__(self, n_actions=3, learning_rate=0.1, discount_factor=0.9, epsilon=0.1):
        self.q_table = {}
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = epsilon
        self.n_actions = n_actions

    def _discretize_state(self, state):
        # state: [RSI, MACD, Volatility, Sentiment_Score]
        rsi, macd, vol, sentiment = state
        rsi_bin = int(rsi / 10) if not np.isnan(rsi) else 5
        macd_bin = 1 if not np.isnan(macd) and macd > 0 else 0
        vol_bin = int(vol * 100) if not np.isnan(vol) else 0
        sent_bin = int(sentiment * 10) if not np.isnan(sentiment) else 5
        return (rsi_bin, macd_bin, vol_bin, sent_bin)

    def get_action(self, state):
        state_key = self._discretize_state(state)
        if np.random.rand() < self.epsilon:
            return np.random.randint(self.n_actions)
        if state_key not in self.q_table:
            self.q_table[state_key] = np.zeros(self.n_actions)
        return np.argmax(self.q_table[state_key])

    def update(self, state, action, reward, next_state):
        state_key = self._discretize_state(state)
        next_state_key = self._discretize_state(next_state)
        
        if state_key not in self.q_table:
            self.q_table[state_key] = np.zeros(self.n_actions)
        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = np.zeros(self.n_actions)

        best_next_action = np.max(self.q_table[next_state_key])
        td_target = reward + self.gamma * best_next_action
        td_error = td_target - self.q_table[state_key][action]
        self.q_table[state_key][action] += self.lr * td_error

    def save(self, filepath="q_table.pkl"):
        with open(filepath, "wb") as f:
            pickle.dump(self.q_table, f)

    def load(self, filepath="q_table.pkl"):
        if os.path.exists(filepath):
            with open(filepath, "rb") as f:
                self.q_table = pickle.load(f)

def train_agent_from_trades(trade_log_path="data/trade_log.csv"):
    agent = QLearningAgent()
    agent.load()
    if not os.path.exists(trade_log_path):
        return agent
    
    df = pd.read_csv(trade_log_path)
    # Train on last 50-100 trades
    trades = df.tail(100)
    for i in range(len(trades) - 1):
        # mock state reconstruction
        state = [50, 0, 0.01, 0.5] 
        next_state = [50, 0, 0.01, 0.5]
        action_map = {"HOLD": 0, "BUY": 1, "SELL": 2}
        action = action_map.get(trades.iloc[i]['decision'], 0)
        reward = calculate_reward(trades.iloc[i]['price_at_decision'], trades.iloc[i+1]['price_at_decision'])
        agent.update(state, action, reward, next_state)
    agent.save()
    return agent

def get_rl_action(df, symbol):
    agent = QLearningAgent()
    agent.load()
    try:
        latest = df.iloc[-1]
        state = [latest.get('rsi', 50), latest.get('macd', 0), latest.get('volatility', 0.01), 0.5]
    except:
        state = [50, 0, 0.01, 0.5]
    action_idx = agent.get_action(state)
    mapping = {0: "HOLD", 1: "BUY", 2: "SELL"}
    return mapping.get(action_idx, "HOLD")
