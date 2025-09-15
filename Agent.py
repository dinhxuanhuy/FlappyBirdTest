import numpy as np
import random
import pickle
import os

class Agent:
    def __init__(self, q_path="q_table.pkl"):
        self.q_path = q_path
        self.Q = self.read_q_table()
        if self.Q is None:
            self.Q = np.zeros((7,21,2), dtype=float)
        self.epsilon = 0.1   # exploration prob
        self.alpha = 0.3     # learning rate
        self.gamma = 0.9     # discount factor

    def read_q_table(self):
        try:
            if os.path.exists(self.q_path):
                with open(self.q_path, "rb") as f:
                    q_table = pickle.load(f)
                return q_table
            return None
        except Exception:
            return None

    def save_q_table(self):
        with open(self.q_path, "wb") as f:
            pickle.dump(self.Q, f)

    def choose_action(self, state, epsilon=None):
        """
        Epsilon-greedy: state = (x_idx, y_idx)
        Trả về action 0 (no flap) hoặc 1 (flap).
        """
        if epsilon is None:
            epsilon = self.epsilon
        x, y = state
        # exploration
        if random.random() < epsilon:
            return random.choice([0,1])
        # greedy
        if self.Q[x, y, 1] > self.Q[x, y, 0]:
            return 1
        else:
            return 0

    def update_q(self, prev_state, action, reward, new_state):
        """
        Cập nhật Q theo công thức:
        Q(s,a) = (1-alpha)*Q(s,a) + alpha*(r + gamma * max_a' Q(s',a'))
        """
        if prev_state is None:
            return
        x_prev, y_prev = prev_state
        x_new, y_new = new_state
        best_next = max(self.Q[x_new, y_new, 0], self.Q[x_new, y_new, 1])
        current = self.Q[x_prev, y_prev, action]
        self.Q[x_prev, y_prev, action] = (1 - self.alpha) * current + self.alpha * (reward + self.gamma * best_next)
