def calculate_reward(entry_price, future_price):
    return (future_price - entry_price) / entry_price
