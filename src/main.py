import numpy as np
import pandas as pd
import features
import model
import decision_engine

def run_tournament():
    print("--- 1. Data Preparation ---")
    # This now correctly passes the string to a function that performs pd.read_csv
    X_tr, X_te, y_r_tr, y_r_te, y_c_tr, y_c_te, conc, conc_t = features.prepare_dataset('retail_store_inventory.csv')

    results = {}

    print("--- 2. Running Regression Tournament (Exp 3 & 6) ---")
    for m in ['ols', 'ridge', 'lasso']:
        reg = model.LinearRegressionModels(mode=m)
        reg.fit(X_tr, y_r_tr)
        err = np.mean(np.abs(y_r_te - reg.predict(X_te)))
        results[f"Regression_{m}"] = err

    print("--- 3. Running Classification Tournament (Exp 4 & 7) ---")
    c_models = {
        "Perceptron": model.Perceptron(), 
        "NaiveBayes": model.NaiveBayes(),
        "SVM": model.SVM(),
        "RandomForest": model.RandomForest(n_trees=3)
    }
    for name, m in c_models.items():
        m.fit(X_tr, y_c_tr)
        preds = m.predict(X_te)
        # Error for classification is 1 - Accuracy
        acc = np.mean(y_c_te == preds)
        results[f"Class_{name}"] = 1 - acc 

    print("\n--- 4. Experiment 2: Candidate Elimination ---")
    s, g = model.candidate_elimination(conc, conc_t)
    print(f"Specific Boundary (S): {s}")

    print("\n--- 5. Tournament Summary (Lower is Better) ---")
    for k, v in results.items():
        print(f"{k:20} | Error: {v:.4f}")

    # SELECT BEST MODEL
    best_key = min(results, key=results.get)
    print(f"\n🏆 WINNER: {best_key}")

    # FINAL DECISION
    if "Regression" in best_key:
        win_mode = best_key.split('_')[1]
        final_model = model.LinearRegressionModels(mode=win_mode)
        final_model.fit(X_tr, y_r_tr)
        pred = final_model.predict(X_te[-1:])[0]
    else:
        pred = np.mean(y_r_tr) # Fallback baseline
        
    rop = decision_engine.calculate_rop(pred)
    print(f"Final Prediction: {round(pred, 2)} units | Reorder Point: {rop}")

if __name__ == "__main__":
    run_tournament()