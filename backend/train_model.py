import pandas as pd
import numpy as np
from ml_engine import ml_engine

def generate_synthetic_data(n=500):
    np.random.seed(42)
    
    # accuracy (0-1), time_taken (seconds per q, 10-60), score (0-100)
    accuracy = np.random.uniform(0, 1, n)
    time_taken = np.random.uniform(10, 60, n)
    score = accuracy * 100 - (time_taken / 10) # Simple logic for label generation
    
    # Labels
    mastery = []
    for a, t, s in zip(accuracy, time_taken, score):
        if a > 0.8 and t < 30:
            mastery.append(2) # Strong
        elif a > 0.5:
            mastery.append(1) # Medium
        else:
            mastery.append(0) # Weak
            
    df = pd.DataFrame({
        'accuracy': accuracy,
        'time_taken': time_taken,
        'score': score,
        'mastery': mastery
    })
    return df

if __name__ == "__main__":
    print("Generating synthetic data...")
    df = generate_synthetic_data()
    print("Training initial model...")
    ml_engine.train_initial_model(df)
    print("Model trained and saved to mastery_model.pkl")
