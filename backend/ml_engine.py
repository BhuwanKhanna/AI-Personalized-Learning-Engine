import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

MODEL_PATH = "mastery_model.pkl"

class MLEngine:
    def __init__(self):
        self.model = self._load_model()

    def _load_model(self):
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, 'rb') as f:
                return pickle.load(f)
        return None

    def train_initial_model(self, data):
        """
        Expects a dataframe with columns: accuracy, time_taken, score
        Target: 0 (Weak), 1 (Medium), 2 (Strong)
        """
        X = data[['accuracy', 'time_taken', 'score']]
        y = data['mastery']
        
        model = RandomForestClassifier(n_estimators=100)
        model.fit(X, y)
        
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(model, f)
        self.model = model

    def predict_mastery(self, accuracy, time_taken, score):
        if not self.model:
            # Fallback logic if model isn't trained
            if accuracy > 0.8: return "Strong"
            if accuracy > 0.5: return "Medium"
            return "Weak"
        
        prediction = self.model.predict([[accuracy, time_taken, score]])[0]
        mapping = {0: "Weak", 1: "Medium", 2: "Strong"}
        return mapping.get(prediction, "Medium")

    def recommend_next_topic(self, user_performance):
        """
        user_performance: dict of topic -> mastery
        """
        weak_topics = [t for t, m in user_performance.items() if m == "Weak"]
        if weak_topics:
            return weak_topics[0]
        
        medium_topics = [t for t, m in user_performance.items() if m == "Medium"]
        if medium_topics:
            return medium_topics[0]
        
        return "New Topic"

ml_engine = MLEngine()
