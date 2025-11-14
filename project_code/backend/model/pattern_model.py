import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pickle
import os

class StudyPatternModel(nn.Module):
    def __init__(self, input_size=4, hidden_size=16, output_size=1):
        super(StudyPatternModel, self).__init__()
        self.layer1 = nn.Linear(input_size, hidden_size)
        self.layer2 = nn.Linear(hidden_size, hidden_size // 2)
        self.layer3 = nn.Linear(hidden_size // 2, output_size)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.relu(self.layer1(x))
        x = self.dropout(x)
        x = self.relu(self.layer2(x))
        x = self.dropout(x)
        return self.sigmoid(self.layer3(x))

def load_scaler():
    """Load the feature scaler"""
    try:
        scaler_path = os.path.join(os.path.dirname(__file__), "scaler.pkl")
        with open(scaler_path, 'rb') as f:
            return pickle.load(f)
    except:
        # Return a dummy scaler if none exists
        from sklearn.preprocessing import StandardScaler
        scaler = StandardScaler()
        # Fit with dummy data to avoid issues
        dummy_data = np.array([[1, 3, 0.5, 1], [2, 4, 0.8, 5]])
        scaler.fit(dummy_data)
        return scaler

def predict_revision_time(model, study_hours, difficulty, retention_score, days_since_last=0):
    """
    Predict revision probability
    Returns a value between 0 and 1 where higher values mean more urgent revision needed
    """
    try:
        # Load scaler
        scaler = load_scaler()
        
        # Prepare input (convert difficulty to 0-1 scale if needed)
        if difficulty > 1:
            difficulty = difficulty / 5.0  # Convert 1-5 scale to 0-1
            
        features = np.array([[study_hours, difficulty, retention_score, days_since_last]])
        
        # Scale features
        try:
            features_scaled = scaler.transform(features)
        except:
            # If scaler fails, use raw features
            features_scaled = features
            
        # Convert to tensor and predict
        with torch.no_grad():
            model.eval()
            x = torch.FloatTensor(features_scaled)
            prediction = model(x)
            return float(prediction.item())
            
    except Exception as e:
        print(f"Prediction error: {e}")
        # Fallback: simple heuristic
        urgency = (difficulty * 0.4) + ((1 - retention_score) * 0.6)
        if days_since_last > 0:
            urgency += min(0.3, days_since_last / 10.0)
        return min(1.0, max(0.0, urgency))

def simple_revision_prediction(study_hours, difficulty, retention_score, days_since_last=0):
    """
    Simple fallback prediction without ML model
    """
    # Normalize difficulty to 0-1 if needed
    if difficulty > 1:
        difficulty = difficulty / 5.0
        
    # Calculate urgency based on multiple factors
    forgetting_factor = 1.0
    if days_since_last > 0:
        forgetting_factor = max(0.1, 1.0 - (days_since_last / 30.0))  # 30 days = full forgetting
    
    difficulty_weight = difficulty * 0.3
    retention_weight = (1 - retention_score) * 0.4
    time_weight = (1 - forgetting_factor) * 0.3
    
    urgency = difficulty_weight + retention_weight + time_weight
    
    # Add study time factor (more study = less urgent revision)
    if study_hours > 0:
        study_factor = min(0.2, study_hours / 10.0)  # Cap at 0.2 reduction
        urgency = max(0.0, urgency - study_factor)
    
    return min(1.0, max(0.0, urgency))