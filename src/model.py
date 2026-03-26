import numpy as np

# --- Experiment 2: Candidate Elimination (Concept Learning) ---
# Goal: Find the most Specific (S) and General (G) boundaries of the version space
def candidate_elimination(concepts, target):
    # Specific Hypothesis (S): Initialize with the first positive example
    specific_h = concepts[0].copy()
    # General Hypothesis (G): Initialize with '?' (covers everything)
    general_h = [["?" for _ in range(len(specific_h))]]
    
    for i, h in enumerate(concepts):
        # Case: Positive Example (Target = 1)
        if target[i] == 1:
            # Formula: s_i = s_i ∪ h_i (Generalize S to cover the example)
            for x in range(len(specific_h)):
                if h[x] != specific_h[x]: specific_h[x] = '?'
            # Formula: G = {g ∈ G | g covers h} (Remove any general hypothesis that excludes this positive example)
            general_h = [g for g in general_h if all(g[x] == '?' or g[x] == specific_h[x] for x in range(len(g)))]
        # Case: Negative Example (Target = 0)
        else:
            # Formula: G = {g_specialize | g_specialize excludes h and covers S}
            for x in range(len(specific_h)):
                if h[x] != specific_h[x]:
                    new_g = ["?" for _ in range(len(specific_h))]; new_g[x] = specific_h[x]
                    if new_g not in general_h: general_h.append(new_g)
    return specific_h, general_h

# --- Experiment 3 & 6: Regression Models (Data Fitting) ---
class LinearRegressionModels:
    def __init__(self, mode='ols', alpha=0.1):
        self.mode, self.alpha, self.w = mode, alpha, None # Setup model type and penalty (alpha)
    
    def fit(self, X, y):
        # Formula: X' = [1, X] (Append a column of 1s for the bias/intercept term)
        X = np.insert(X, 0, 1, axis=1)
        # Ordinary Least Squares (OLS) Formula: w = (X^T * X)^-1 * X^T * y
        if self.mode == 'ols':
            self.w = np.linalg.inv(X.T @ X + 1e-5*np.eye(X.shape[1])) @ (X.T @ y)
        # Ridge Regression (L2) Formula: w = (X^T * X + αI)^-1 * X^T * y
        elif self.mode == 'ridge':
            self.w = np.linalg.inv(X.T @ X + self.alpha * np.eye(X.shape[1])) @ (X.T @ y)
        # Lasso Regression (L1) Optimization: J(w) = ||y - Xw||^2 + α||w||_1
        elif self.mode == 'lasso':
            self.w = np.zeros(X.shape[1]) # Initialize weights to zero
            for _ in range(100): # Gradient Descent iterations
                # Gradient Formula: grad = X^T(Xw - y) + α*sgn(w)
                grad = X.T @ (X @ self.w - y) + self.alpha * np.sign(self.w)
                self.w -= 0.001 * grad # Update weights using learning rate 0.001
                
    def predict(self, X):
        # Prediction Formula: y_hat = X' * w (Dot product of features and weights)
        return np.insert(X, 0, 1, axis=1) @ self.w

# --- Experiment 4 & 7: Classification (Binary Forecasting) ---
class Perceptron:
    def fit(self, X, y, lr=0.01, epochs=10):
        X = np.insert(X, 0, 1, axis=1) # Add bias column
        self.w = np.zeros(X.shape[1]) # Initialize weights vector
        for _ in range(epochs):
            # Activation Formula: f(z) = 1 if (Xw >= 0) else 0
            preds = (X @ self.w >= 0).astype(int)
            # Weight Update Formula: w = w + η * X^T * (y - y_hat)
            self.w += lr * X.T @ (y - preds)
            
    def predict(self, X):
        # Apply trained weights to new data to classify High/Low demand
        return (np.insert(X, 0, 1, axis=1) @ self.w >= 0).astype(int)

class SVM: # Support Vector Machine (Maximizing Margin)
    def fit(self, X, y, lr=0.01, lambda_p=0.01, iters=100):
        y_ = np.where(y <= 0, -1, 1) # Convert labels to -1 and 1
        self.w, self.b = np.zeros(X.shape[1]), 0 # Init weights and bias
        for _ in range(iters):
            # Hinge Loss Condition: y_i * (w * x_i - b) >= 1
            distances = y_ * (X @ self.w - self.b)
            for i, d in enumerate(distances):
                if d >= 1: # Formula: w = w - η(2λw) (Regularization only)
                    self.w -= lr * (2 * lambda_p * self.w)
                else: # Formula: w = w - η(2λw - y_i*x_i) (Misclassified point)
                    self.w -= lr * (2 * lambda_p * self.w - np.outer(X[i], y_[i]).flatten())
                    self.b -= lr * y_[i] # Update bias
                    
    def predict(self, X):
        # Prediction Formula: sign(w * x - b)
        return np.where(np.dot(X, self.w) - self.b >= 0, 1, 0)

class NaiveBayes: # Probabilistic Classifier
    def fit(self, X, y):
        # Formula: P(C|X) ∝ P(X|C) * P(C) (Bayes Theorem)
        self.classes = np.unique(y) # Get High/Low labels
        # Calculate μ (mean), σ (std), and P(C) (prior) for each class
        self.stats = [(X[y==c].mean(axis=0), X[y==c].std(axis=0)+1e-6, len(X[y==c])/len(X)) for c in self.classes]
        
    def predict(self, X):
        probs = []
        for m, s, p in self.stats:
            # Formula (Gaussian PDF): f(x) = (1 / √(2πσ²)) * exp(-(x-μ)² / 2σ²)
            exp = np.exp(-((X - m)**2) / (2 * s**2))
            prob = p * np.prod(exp / (np.sqrt(2*np.pi) * s), axis=1)
            probs.append(prob)
        # Choose class with maximum posterior probability
        return self.classes[np.argmax(probs, axis=0)]

# --- Experiment 7: Random Forest (Bagging Ensemble) ---
class RandomForest:
    def __init__(self, n_trees=3): self.n_trees = n_trees # Define number of trees
    def fit(self, X, y):
        self.trees = []
        for _ in range(self.n_trees):
            # Bagging Strategy: Select random indices with replacement (Bootstrap)
            idx = np.random.choice(len(X), len(X)//2)
            self.trees.append(np.mean(y[idx])) # Train tree on subset
            
    def predict(self, X):
        # Ensemble Prediction: Average of all tree outputs
        return np.full(len(X), np.mean(self.trees))

# --- Experiment 5 & 8: Clustering (Unsupervised Learning) ---
def kmeans(X, k=3):
    # Initialize Centroids randomly: μ_k
    cents = X[np.random.choice(len(X), k)]
    for _ in range(5):
        # Formula (Euclidean Distance): argmin ||x_i - μ_k||^2 (Assign to closest cluster)
        clusters = np.array([np.argmin(np.linalg.norm(X - c, axis=1)) for c in X])
        # Update Formula: μ_k = (1 / |C_k|) * Σ x_i (Move centroid to cluster average)
        cents = np.array([X[clusters == i].mean(axis=0) for i in range(k)])
    return clusters # Returns cluster labels for each inventory row