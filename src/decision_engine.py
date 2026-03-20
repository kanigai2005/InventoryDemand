import numpy as np

class InventoryRLAgent: # Exp 9
    def __init__(self, actions=[0, 20, 50]):
        self.q_table = {} 
        self.actions = actions
        self.lr, self.gamma = 0.1, 0.9

    def get_action(self, state):
        if state not in self.q_table: self.q_table[state] = np.zeros(len(self.actions))
        return np.argmax(self.q_table[state])

    def update(self, state, action_idx, reward, next_state):
        if next_state not in self.q_table: self.q_table[next_state] = np.zeros(len(self.actions))
        old_q = self.q_table[state][action_idx]
        next_max = np.max(self.q_table[next_state])
        self.q_table[state][action_idx] = old_q + self.lr * (reward + self.gamma * next_max - old_q)

def calculate_rop(prediction, lead_time=3):
    # Business Logic: Prediction + Safety Stock
    return round((prediction * lead_time) + (prediction * 0.5), 2)