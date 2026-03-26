#!/usr/bin/env python3
"""
Machine Learning Models Module
Includes:
- Experiment 2: Candidate Elimination (Rule Learning)
- Experiment 3 & 6: Linear Regression Tournament (OLS, Ridge, Lasso)
- Experiment 4 & 7: Classification Models (Perceptron, Naive Bayes, SVM, Random Forest)
- Ensemble methods and confidence scoring
"""

import numpy as np
from scipy.spatial.distance import euclidean

# ========== EXPERIMENT 2: CANDIDATE ELIMINATION ==========
def candidate_elimination(concepts, target):
    """
    Candidate Elimination Algorithm for concept learning
    Learns Specific and General hypotheses boundaries
    Applications: Stockout prediction rules, demand classification
    """
    if len(concepts) == 0:
        return [], []
    
    specific_h = concepts[0].copy()
    general_h = [["?" for _ in range(len(specific_h))]]
    
    for i, h in enumerate(concepts):
        if target[i] == 1:  # Positive example
            # Update specific boundary
            for x in range(len(specific_h)):
                if h[x] != specific_h[x]:
                    specific_h[x] = '?'
            
            # Remove overly general hypotheses
            general_h = [g for g in general_h 
                        if all(g[x] == '?' or g[x] == specific_h[x] for x in range(len(g)))]
        
        else:  # Negative example
            # Update general boundary
            for x in range(len(specific_h)):
                if h[x] != specific_h[x]:
                    new_g = ["?" for _ in range(len(specific_h))]
                    new_g[x] = specific_h[x]
                    if new_g not in general_h:
                        general_h.append(new_g)
    
    return specific_h, general_h

# ========== EXPERIMENT 3 & 6: REGRESSION MODELS ==========
class LinearRegressionModels:
    """
    Tournament of linear regression models: OLS, Ridge, Lasso
    Features: Confidence scoring via R², cross-validation
    """
    
    def __init__(self, mode='ols', alpha=0.1, l1_ratio=0.5):
        """
        Parameters:
        - mode: 'ols' (Ordinary Least Squares), 'ridge' (L2), 'lasso' (L1)
        - alpha: Regularization strength
        - l1_ratio: Elastic Net balance (not used in this version)
        """
        self.mode = mode
        self.alpha = alpha
        self.w = None
        self.X_train = None
        self.y_train = None
        self.training_mse = None
    
    def fit(self, X, y):
        """Fit the regression model"""
        X = np.insert(X, 0, 1, axis=1)  # Add bias term
        
        if self.mode == 'ols':
            # Ordinary Least Squares: w = (X^T X)^-1 X^T y
            self.w = np.linalg.inv(X.T @ X + 1e-5 * np.eye(X.shape[1])) @ (X.T @ y)
        
        elif self.mode == 'ridge':
            # Ridge Regression: w = (X^T X + alpha*I)^-1 X^T y
            self.w = np.linalg.inv(X.T @ X + self.alpha * np.eye(X.shape[1])) @ (X.T @ y)
        
        elif self.mode == 'lasso':
            # Lasso Regression: L1 regularization via iterative thresholding
            self.w = np.zeros(X.shape[1])
            learning_rate = 0.001
            iterations = 100
            
            for _ in range(iterations):
                grad = X.T @ (X @ self.w - y) + self.alpha * np.sign(self.w)
                self.w -= learning_rate * grad
        
        # Store training data for metrics
        self.X_train = X
        self.y_train = y
        self.training_mse = np.mean((y - (X @ self.w)) ** 2)
    
    def predict(self, X):
        """Make predictions"""
        return np.insert(X, 0, 1, axis=1) @ self.w
    
    def get_confidence_score(self, X_test, y_test):
        """
        NOVELTY: AI Confidence Metric
        Calculates R² (Coefficient of Determination)
        R² = 1 - (SS_res / SS_tot)
        Returns: Percentage 0-100
        """
        y_pred = self.predict(X_test)
        ss_res = np.sum((y_test - y_pred) ** 2)
        ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
        
        if ss_tot == 0:
            r2 = 0
        else:
            r2 = 1 - (ss_res / (ss_tot + 1e-8))
        
        # Clip to 0-100%
        return max(0, min(r2 * 100, 100))
    
    def get_prediction_interval(self, X_test, y_test, confidence=0.95):
        """
        Calculate prediction interval (uncertainty bounds)
        Higher values = more uncertainty
        """
        y_pred = self.predict(X_test)
        residuals = y_test - y_pred
        std_error = np.std(residuals)
        
        # Z-score for confidence level
        z_score = 1.96 if confidence == 0.95 else 2.576
        
        margin = z_score * std_error
        return y_pred - margin, y_pred + margin
    
    def calculate_rmse(self, X_test, y_test):
        """Calculate Root Mean Squared Error"""
        y_pred = self.predict(X_test)
        return np.sqrt(np.mean((y_test - y_pred) ** 2))
    
    def calculate_mae(self, X_test, y_test):
        """Calculate Mean Absolute Error"""
        y_pred = self.predict(X_test)
        return np.mean(np.abs(y_test - y_pred))

# ========== EXPERIMENT 4 & 7: CLASSIFICATION MODELS ==========
class Perceptron:
    """Simple Perceptron for binary classification"""
    
    def __init__(self, learning_rate=0.01, epochs=100):
        self.lr = learning_rate
        self.epochs = epochs
        self.w = None
    
    def fit(self, X, y):
        """Train the perceptron"""
        X = np.insert(X, 0, 1, axis=1)
        self.w = np.zeros(X.shape[1])
        
        for _ in range(self.epochs):
            preds = (X @ self.w >= 0).astype(int)
            self.w += self.lr * X.T @ (y - preds)
    
    def predict(self, X):
        """Make predictions"""
        return (np.insert(X, 0, 1, axis=1) @ self.w >= 0).astype(int)
    
    def predict_proba(self, X):
        """Predict probability"""
        raw = np.insert(X, 0, 1, axis=1) @ self.w
        # Sigmoid function
        return 1 / (1 + np.exp(-raw))

class NaiveBayes:
    """Naive Bayes Classifier with Gaussian assumption"""
    
    def __init__(self):
        self.classes = None
        self.stats = None
    
    def fit(self, X, y):
        """Train the classifier"""
        self.classes = np.unique(y)
        self.stats = []
        
        for c in self.classes:
            X_c = X[y == c]
            self.stats.append((
                X_c.mean(axis=0),          # Mean
                X_c.std(axis=0) + 1e-6,    # Std (with smoothing)
                len(X_c) / len(X)          # Prior probability
            ))
    
    def predict(self, X):
        """Make predictions"""
        probs = []
        
        for mean, std, prior in self.stats:
            # Gaussian probability density function
            numerator = np.exp(-((X - mean) ** 2) / (2 * std ** 2))
            denominator = np.sqrt(2 * np.pi) * std
            
            # Likelihood
            p_x_given_c = np.prod(numerator / denominator, axis=1)
            
            # Posterior probability
            prob = prior * p_x_given_c
            probs.append(prob)
        
        return self.classes[np.argmax(probs, axis=0)]
    
    def predict_proba(self, X):
        """Return probability for each class"""
        probs = []
        
        for mean, std, prior in self.stats:
            numerator = np.exp(-((X - mean) ** 2) / (2 * std ** 2))
            denominator = np.sqrt(2 * np.pi) * std
            p_x_given_c = np.prod(numerator / denominator, axis=1)
            prob = prior * p_x_given_c
            probs.append(prob)
        
        probs = np.array(probs)
        # Normalize
        return probs / np.sum(probs, axis=0)

class SVM:
    """Simplified Support Vector Machine (Linear)"""
    
    def __init__(self, learning_rate=0.001, lambda_param=0.01, epochs=100):
        self.lr = learning_rate
        self.lambda_param = lambda_param
        self.epochs = epochs
        self.w = None
        self.b = None
    
    def fit(self, X, y):
        """Train SVM using gradient descent"""
        # Convert to -1, 1
        y = np.where(y <= 0, -1, 1)
        
        self.w = np.zeros(X.shape[1])
        self.b = 0
        
        for _ in range(self.epochs):
            for idx, x_i in enumerate(X):
                # Hinge loss
                condition = y[idx] * (np.dot(x_i, self.w) + self.b) >= 1
                
                if condition:
                    self.w -= self.lr * (2 * self.lambda_param * self.w)
                else:
                    self.w -= self.lr * (2 * self.lambda_param * self.w - np.dot(x_i, y[idx]))
                    self.b -= self.lr * y[idx]
    
    def predict(self, X):
        """Make predictions"""
        return np.sign(np.dot(X, self.w) + self.b).astype(int)

class RandomForest:
    """Simple Random Forest for classification"""
    
    def __init__(self, n_trees=10, max_depth=5):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.trees = []
    
    def fit(self, X, y):
        """Train multiple decision trees"""
        self.trees = []
        
        for _ in range(self.n_trees):
            # Bootstrap sample
            indices = np.random.choice(len(X), len(X), replace=True)
            X_sample = X[indices]
            y_sample = y[indices]
            
            # Train simple tree (simplified - just using thresholds)
            tree = self._build_tree(X_sample, y_sample, depth=0)
            self.trees.append(tree)
    
    def _build_tree(self, X, y, depth):
        """Simplified tree building"""
        if depth >= self.max_depth or len(np.unique(y)) == 1:
            return np.mean(y)
        
        # Find best split
        best_gain = 0
        best_feature = 0
        best_threshold = 0
        
        for feature in range(X.shape[1]):
            thresholds = np.unique(X[:, feature])
            for threshold in thresholds[:min(5, len(thresholds))]:  # Sample thresholds
                left = y[X[:, feature] <= threshold]
                right = y[X[:, feature] > threshold]
                
                if len(left) == 0 or len(right) == 0:
                    continue
                
                # Information gain (simplified)
                gain = len(left) * np.std(left) + len(right) * np.std(right)
                
                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature
                    best_threshold = threshold
        
        # Recursively split
        left_idx = X[:, best_feature] <= best_threshold
        right_idx = ~left_idx
        
        left_tree = self._build_tree(X[left_idx], y[left_idx], depth + 1)
        right_tree = self._build_tree(X[right_idx], y[right_idx], depth + 1)
        
        return {
            'feature': best_feature,
            'threshold': best_threshold,
            'left': left_tree,
            'right': right_tree
        }
    
    def predict(self, X):
        """Make predictions using ensemble"""
        predictions = []
        
        for x in X:
            votes = []
            for tree in self.trees:
                vote = self._traverse_tree(x, tree)
                votes.append(vote)
            
            # Majority vote
            predictions.append(1 if np.mean(votes) > 0.5 else 0)
        
        return np.array(predictions)
    
    def _traverse_tree(self, x, tree):
        """Traverse a single tree"""
        if isinstance(tree, (int, float)):
            return tree
        
        if x[tree['feature']] <= tree['threshold']:
            return self._traverse_tree(x, tree['left'])
        else:
            return self._traverse_tree(x, tree['right'])

# ========== NOVELTY: ENSEMBLE VOTING CLASSIFIER ==========
class EnsembleVotingClassifier:
    """
    Meta-classifier that combines multiple models for robust predictions
    Uses weighted voting based on individual model confidence
    """
    
    def __init__(self):
        self.models = {}
        self.weights = {}
    
    def add_model(self, name, model, weight=1.0):
        """Add a model to the ensemble"""
        self.models[name] = model
        self.weights[name] = weight
    
    def fit(self, X, y):
        """Train all models"""
        for name, model in self.models.items():
            model.fit(X, y)
    
    def predict(self, X):
        """Ensemble prediction with weighted voting"""
        predictions = []
        
        for x in X:
            votes = []
            total_weight = 0
            
            for name, model in self.models.items():
                pred = model.predict(x.reshape(1, -1))[0]
                weight = self.weights[name]
                
                votes.append(pred * weight)
                total_weight += weight
            
            # Weighted average
            ensemble_pred = sum(votes) / total_weight if total_weight > 0 else 0
            predictions.append(1 if ensemble_pred > 0.5 else 0)
        
        return np.array(predictions)
    
    def predict_confidence(self, X):
        """Return prediction confidence"""
        confidences = []
        
        for x in X:
            votes = []
            
            for name, model in self.models.items():
                if hasattr(model, 'predict_proba'):
                    proba = model.predict_proba(x.reshape(1, -1))[0]
                    votes.append(max(proba))
                else:
                    votes.append(0.5)
            
            # Average confidence across models
            avg_confidence = np.mean(votes)
            confidences.append(avg_confidence * 100)
        
        return np.array(confidences)

# ========== NOVELTY: EXPERIMENT 9 - Q-LEARNING AGENT ==========
class InventoryRLAgent:
    """
    Reinforcement Learning Agent for inventory optimization
    Uses Q-Learning to learn optimal reorder quantities
    State: (current_stock, daily_demand)
    Action: quantity to order (0, 10, 20, 50, 100)
    Reward: -holding_cost - stockout_penalty + revenue
    """
    
    def __init__(self, actions=[0, 10, 20, 50, 100], learning_rate=0.1, discount_factor=0.9):
        self.q_table = {}  # state -> {action -> q_value}
        self.actions = actions
        self.alpha = learning_rate  # Learning rate
        self.gamma = discount_factor  # Discount factor
        self.epsilon = 0.1  # Exploration rate
    
    def _state_to_key(self, state):
        """Convert state to hashable key"""
        # Quantize continuous values to reduce state space
        stock = int(state[0] / 10) * 10
        demand = int(state[1] / 1) * 1
        return (stock, demand)
    
    def get_action(self, state, training=True):
        """Choose action (epsilon-greedy)"""
        state_key = self._state_to_key(state)
        
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.actions}
        
        # Epsilon-greedy
        if training and np.random.random() < self.epsilon:
            return np.random.choice(self.actions)
        else:
            return max(self.q_table[state_key], key=self.q_table[state_key].get)
    
    def update(self, state, action, reward, next_state):
        """Update Q-value using Q-Learning"""
        state_key = self._state_to_key(state)
        next_state_key = self._state_to_key(next_state)
        
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.actions}
        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = {a: 0.0 for a in self.actions}
        
        # Q-Learning update
        old_q = self.q_table[state_key][action]
        next_max = max(self.q_table[next_state_key].values())
        
        new_q = old_q + self.alpha * (reward + self.gamma * next_max - old_q)
        self.q_table[state_key][action] = new_q
    
    def calculate_reward(self, action, current_stock, demand, holding_cost=1, stockout_penalty=100):
        """Calculate reward for taking an action"""
        # Stock after fulfilling demand
        stock_after = current_stock + action - demand
        
        # Costs
        holding = max(0, stock_after) * holding_cost
        stockout = max(0, -stock_after) * stockout_penalty
        
        # Revenue (simplified)
        revenue = min(current_stock + action, demand) * 10
        
        return revenue - holding - stockout
