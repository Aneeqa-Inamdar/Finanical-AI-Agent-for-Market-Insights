import gym
import numpy as np
import pandas as pd
import logging

logging.basicConfig(filename='system_evaluation.log', level=logging.INFO, format='%(asctime)s - %(message)s')

class TradingEnv(gym.Env):
    def __init__(self, df):
        # Reset index to ensure iloc doesn't face any weird datetime index issues 
        self.df = df.reset_index(drop=True)
        self.current_step = 0
        self.balance = 10000
        self.shares = 0

    def reset(self):
        self.current_step = 0
        self.balance = 10000
        self.shares = 0
        return self._get_obs()

    def _get_obs(self):
        row = self.df.iloc[self.current_step]
        close = float(row["Close"])
        rsi = float(row["rsi"])
        macd = float(row["macd"])
        volatility = float(row["volatility"])
        
        return np.array([close, rsi, macd, volatility], dtype=np.float32)

    def step(self, action):
        price = float(self.df.iloc[self.current_step]["Close"])

        # BUY
        if action == 1:
            self.shares += 1
            self.balance -= price

        # SELL
        elif action == 2 and self.shares > 0:
            self.shares -= 1
            self.balance += price

        self.current_step += 1
        done = bool(self.current_step >= len(self.df) - 1)

        portfolio_value = self.balance + self.shares * price
        profit = portfolio_value - 10000

        # Risk metric (using volatility)
        vol_idx = min(self.current_step, len(self.df)-1)
        risk = float(self.df.iloc[vol_idx]["volatility"])
        
        # Lambda constant for risk penalty
        lambda_val = 0.2

        # Risk-aware reward function
        reward = profit - (lambda_val * risk)

        logging.info(f"RL Env Step | Action: {action} | Portfolio: {portfolio_value:.2f} | Profit: {profit:.2f} | Risk: {risk:.4f} | Reward: {reward:.4f}")

        return self._get_obs(), reward, done, {}
