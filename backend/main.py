#!/usr/bin/env python3
"""
Main Tournament & Training Module
Runs comprehensive machine learning competitions to select best models
Includes experiments for:
- Exp 2: Candidate Elimination (Rule Learning)
- Exp 3 & 6: Regression Tournament
- Exp 4 & 7: Classification Tournament
- Exp 8: Ensemble Methods
- Exp 9: Reinforcement Learning for Reordering
"""

import numpy as np
import pandas as pd
import features
import model
import decision_engine
from collections import defaultdict

def run_tournament():
    """
    COMPREHENSIVE TOURNAMENT SYSTEM
    Evaluates multiple ML models across regression and classification tasks
    """
    
    print("\n" + "="*70)
    print("🏆 AI INVENTORY TOURNAMENT 2026 - INDIA EDITION 🏆")
    print("="*70)
    
    # --- STAGE 1: DATA PREPARATION ---
    print("\n📊 STAGE 1: Data Preparation")
    print("-" * 70)
    
    (X_tr, X_te, y_r_tr, y_r_te, y_c_tr, y_c_te, 
     X_mean, X_std, feature_cols, concepts, target_concepts) = features.prepare_dataset('retail_store_inventory.csv')
    
    print(f"✓ Training samples: {len(X_tr)}")
    print(f"✓ Testing samples: {len(X_te)}")
    print(f"✓ Features: {len(feature_cols)} ({', '.join(feature_cols)})")
    print(f"✓ Data shape: {X_tr.shape}")
    
    results = defaultdict(lambda: {})
    
    # --- EXPERIMENT 2: CANDIDATE ELIMINATION ---
    print("\n🧠 EXPERIMENT 2: Candidate Elimination (Rule Learning)")
    print("-" * 70)
    
    s_boundary, g_boundary = model.candidate_elimination(concepts, target_concepts)
    print(f"Specific Hypothesis (S): {s_boundary}")
    print(f"General Hypotheses (G): {len(g_boundary)} hypotheses")
    print(f"✓ Rule learning for stockout detection: Initialized")
    
    # --- EXPERIMENT 3 & 6: REGRESSION TOURNAMENT ---
    print("\n📈 EXPERIMENT 3 & 6: Regression Tournament")
    print("-" * 70)
    
    regression_models = {
        'OLS': model.LinearRegressionModels(mode='ols'),
        'Ridge': model.LinearRegressionModels(mode='ridge', alpha=0.1),
        'Lasso': model.LinearRegressionModels(mode='lasso', alpha=0.01)
    }
    
    regression_results = {}
    
    for name, reg_model in regression_models.items():
        reg_model.fit(X_tr, y_r_tr)
        
        # Evaluation metrics
        mae = reg_model.calculate_mae(X_te, y_r_te)
        rmse = reg_model.calculate_rmse(X_te, y_r_te)
        confidence = reg_model.get_confidence_score(X_te, y_r_te)
        
        regression_results[name] = {
            'model': reg_model,
            'mae': mae,
            'rmse': rmse,
            'confidence': confidence,
            'rank': 0
        }
        
        print(f"\n  {name} Regression:")
        print(f"    • MAE: {mae:.4f} units")
        print(f"    • RMSE: {rmse:.4f} units")
        print(f"    • AI Confidence (R²): {confidence:.2f}%")
    
    # Rank regression models
    sorted_regs = sorted(regression_results.items(), key=lambda x: x[1]['mae'])
    for rank, (name, res) in enumerate(sorted_regs, 1):
        res['rank'] = rank
    
    best_regression = sorted_regs[0][0]
    print(f"\n🥇 REGRESSION WINNER: {best_regression}")
    
    # --- EXPERIMENT 4 & 7: CLASSIFICATION TOURNAMENT ---
    print("\n\n🎯 EXPERIMENT 4 & 7: Classification Tournament")
    print("-" * 70)
    
    classification_models = {
        'Perceptron': model.Perceptron(learning_rate=0.01, epochs=100),
        'Naive Bayes': model.NaiveBayes(),
        'SVM': model.SVM(learning_rate=0.001, lambda_param=0.01, epochs=100),
        'Random Forest': model.RandomForest(n_trees=5, max_depth=5)
    }
    
    classification_results = {}
    
    for name, clf_model in classification_models.items():
        clf_model.fit(X_tr, y_c_tr)
        
        # Make predictions
        y_pred = clf_model.predict(X_te)
        
        # Calculate metrics
        accuracy = np.mean(y_c_te == y_pred)
        error = 1 - accuracy
        
        # Precision & Recall
        tp = np.sum((y_pred == 1) & (y_c_te == 1))
        fp = np.sum((y_pred == 1) & (y_c_te == 0))
        fn = np.sum((y_pred == 0) & (y_c_te == 1))
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        classification_results[name] = {
            'model': clf_model,
            'accuracy': accuracy,
            'error': error,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'rank': 0
        }
        
        print(f"\n  {name}:")
        print(f"    • Accuracy: {accuracy*100:.2f}%")
        print(f"    • Precision: {precision:.4f}")
        print(f"    • Recall: {recall:.4f}")
        print(f"    • F1-Score: {f1:.4f}")
    
    # Rank classification models
    sorted_clfs = sorted(classification_results.items(), key=lambda x: x[1]['f1'], reverse=True)
    for rank, (name, res) in enumerate(sorted_clfs, 1):
        res['rank'] = rank
    
    best_classification = sorted_clfs[0][0]
    print(f"\n🥇 CLASSIFICATION WINNER: {best_classification}")
    
    # --- EXPERIMENT 8: ENSEMBLE VOTING ---
    print("\n\n🤝 EXPERIMENT 8: Ensemble Voting Classifier")
    print("-" * 70)
    
    ensemble = model.EnsembleVotingClassifier()
    for name, cfg in classification_models.items():
        weight = 2.0 if name == best_classification else 1.0
        ensemble.add_model(name, cfg, weight=weight)
    
    ensemble.fit(X_tr, y_c_tr)
    
    ensemble_pred = ensemble.predict(X_te)
    ensemble_accuracy = np.mean(y_c_te == ensemble_pred)
    ensemble_confidence = ensemble.predict_confidence(X_te)
    
    print(f"\n  Ensemble Voting:")
    print(f"    • Accuracy: {ensemble_accuracy*100:.2f}%")
    print(f"    • Average Confidence: {np.mean(ensemble_confidence):.2f}%")
    print(f"    • Confidence Range: {np.min(ensemble_confidence):.2f}% - {np.max(ensemble_confidence):.2f}%")
    
    # --- EXPERIMENT 9: Q-LEARNING AGENT ---
    print("\n\n🤖 EXPERIMENT 9: Reinforcement Learning - Q-Learning Agent")
    print("-" * 70)
    
    rl_agent = model.InventoryRLAgent(
        actions=[0, 10, 20, 50, 100],
        learning_rate=0.1,
        discount_factor=0.9
    )
    
    # Simulate training episodes
    num_episodes = 50
    total_reward = 0
    
    print(f"\n  Training Q-Learning Agent ({num_episodes} episodes)...")
    
    for episode in range(num_episodes):
        current_stock = np.random.randint(50, 300)
        daily_demand = np.random.normal(50, 10)
        
        for step in range(10):  # Steps per episode
            state = np.array([current_stock, daily_demand])
            action = rl_agent.get_action(state, training=True)
            
            # Simulate next state
            next_stock = current_stock + action - daily_demand
            next_demand = np.random.normal(50, 10)
            next_state = np.array([next_stock, next_demand])
            
            # Calculate reward
            reward = rl_agent.calculate_reward(action, current_stock, daily_demand)
            total_reward += reward
            
            # Update Q-values
            rl_agent.update(state, action, reward, next_state)
            
            current_stock = max(0, next_stock)
            daily_demand = next_demand
    
    avg_reward = total_reward / (num_episodes * 10)
    print(f"    • Q-Table States Learned: {len(rl_agent.q_table)}")
    print(f"    • Average Episode Reward: {avg_reward:.2f}")
    print(f"    • Exploration Epsilon: {rl_agent.epsilon:.2f}")
    
    # --- EXPERIMENT 10: DECISION ENGINE ---
    print("\n\n⚙️ EXPERIMENT 10: Advanced Decision Engine")
    print("-" * 70)
    
    # Example product analysis
    daily_demand = 50.0
    current_inventory = 200
    lead_time = 3
    
    # Calculate ROP
    rop = decision_engine.calculate_rop(
        daily_demand, 
        lead_time=lead_time,
        demand_volatility=0.2,
        service_level=0.95
    )
    
    # Calculate EOQ
    eoq = decision_engine.calculate_eoq(
        annual_demand=daily_demand * 365,
        order_cost=50,
        holding_cost=5
    )
    
    # Multi-objective optimization
    opt_policy = decision_engine.optimize_inventory_policy(
        daily_demand=daily_demand,
        lead_time=lead_time,
        holding_cost_per_unit=5,
        order_cost=50,
        stockout_cost=100,
        service_level=0.95
    )
    
    print(f"\n  Decision Engine Results (Sample Product):")
    print(f"    • Daily Demand: {daily_demand:.1f} units")
    print(f"    • Current Inventory: {current_inventory} units")
    print(f"    • Reorder Point (ROP): {rop:.2f} units")
    print(f"    • Economic Order Quantity (EOQ): {eoq:.2f} units")
    print(f"    • Optimal ROP (Multi-objective): {opt_policy['optimal_rop']:.2f} units")
    print(f"    • Optimal ROQ (Multi-objective): {opt_policy['optimal_roq']:.2f} units")
    print(f"    • Expected Annual Cost: ₹{opt_policy['minimum_cost']:.2f}")
    
    # --- FINAL TOURNAMENT SUMMARY ---
    print("\n\n" + "="*70)
    print("🏆 FINAL TOURNAMENT SUMMARY")
    print("="*70)
    
    print("\n📊 REGRESSION MODELS RANKING:")
    for name, res in sorted_regs:
        print(f"  #{res['rank']}: {name:20s} | MAE: {res['mae']:.4f} | Confidence: {res['confidence']:.2f}%")
    
    print("\n🎯 CLASSIFICATION MODELS RANKING:")
    for name, res in sorted_clfs:
        print(f"  #{res['rank']}: {name:20s} | F1-Score: {res['f1']:.4f} | Accuracy: {res['accuracy']*100:.2f}%")
    
    print("\n🤝 ENSEMBLE PERFORMANCE:")
    print(f"  • Voting Classifier Accuracy: {ensemble_accuracy*100:.2f}%")
    print(f"  • Average Prediction Confidence: {np.mean(ensemble_confidence):.2f}%")
    
    # --- FINAL DECISION ---
    print("\n\n" + "="*70)
    print("🎯 FINAL DECISION ENGINE OUTPUT")
    print("="*70)
    
    best_reg_model = regression_results[best_regression]['model']
    final_prediction = best_reg_model.predict(X_te[-1:].reshape(1, -1))[0]
    final_rop = decision_engine.calculate_rop(final_prediction, lead_time=3)
    final_eoq = decision_engine.calculate_eoq(final_prediction * 365)
    
    print(f"\n📈 DEMAND FORECAST:")
    print(f"  • Predicted Daily Demand: {final_prediction:.2f} units")
    print(f"  • Using Model: {best_regression} Regression")
    print(f"  • Confidence Score: {regression_results[best_regression]['confidence']:.2f}%")
    
    print(f"\n📦 INVENTORY RECOMMENDATIONS:")
    print(f"  • Reorder Point (ROP): {final_rop:.2f} units")
    print(f"  • Economic Order Quantity (EOQ): {final_eoq:.2f} units")
    print(f"  • Recommended Lead Time: 3 days")
    print(f"  • Service Level Target: 95%")
    
    print("\n" + "="*70)
    print("✅ TOURNAMENT COMPLETE")
    print("="*70 + "\n")
    
    return {
        'regression_winner': best_regression,
        'regression_results': regression_results,
        'classification_winner': best_classification,
        'classification_results': classification_results,
        'ensemble_accuracy': ensemble_accuracy,
        'rl_agent': rl_agent,
        'final_prediction': final_prediction,
        'final_rop': final_rop,
        'final_eoq': final_eoq
    }

# ========== UTILITY: EXPERIMENT LOGGER ==========
def log_experiment_results(results, filename='tournament_results.txt'):
    """Save tournament results to file"""
    with open(filename, 'w') as f:
        f.write("=" * 70 + "\n")
        f.write("TOURNAMENT RESULTS\n")
        f.write("=" * 70 + "\n\n")
        
        f.write("REGRESSION RESULTS:\n")
        for name, res in results['regression_results'].items():
            f.write(f"{name}: MAE={res['mae']:.4f}, Confidence={res['confidence']:.2f}%\n")
        
        f.write("\nCLASSIFICATION RESULTS:\n")
        for name, res in results['classification_results'].items():
            f.write(f"{name}: F1={res['f1']:.4f}, Accuracy={res['accuracy']*100:.2f}%\n")
        
        f.write(f"\nFINAL PREDICTION: {results['final_prediction']:.2f} units/day\n")
        f.write(f"FINAL ROP: {results['final_rop']:.2f} units\n")
        f.write(f"FINAL EOQ: {results['final_eoq']:.2f} units\n")

if __name__ == "__main__":
    results = run_tournament()
    log_experiment_results(results)
