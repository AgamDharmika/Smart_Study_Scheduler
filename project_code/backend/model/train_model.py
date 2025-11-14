import torch
import torch.nn as nn
import torch.optim as optim
from datetime import datetime, timedelta
import os
import numpy as np
from sklearn.preprocessing import StandardScaler
import pickle

# === Enhanced Model Definition ===
class StudyPredictor(nn.Module):
    def __init__(self, input_size=4, hidden_size=16, output_size=1):
        super(StudyPredictor, self).__init__()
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

def generate_comprehensive_training_data():
    """Generate more comprehensive training data"""
    np.random.seed(42)
    n_samples = 1000
    
    # Generate diverse training scenarios
    study_hours = np.random.exponential(2, n_samples)  # Most sessions 0.5-4 hours
    difficulty = np.random.uniform(1, 5, n_samples)
    retention_score = np.random.beta(2, 2, n_samples)  # Bell curve around 0.5
    days_since_last_study = np.random.exponential(5, n_samples)  # Most recent studies
    
    # Calculate target (probability of needing revision)
    targets = []
    for i in range(n_samples):
        h, d, r, days = study_hours[i], difficulty[i], retention_score[i], days_since_last_study[i]
        
        # Complex formula considering multiple factors
        forgetting_factor = np.exp(-days / (r * 10 + 1))  # Forgetting curve
        difficulty_factor = d / 5.0  # Higher difficulty = more revision needed
        study_quality = min(1.0, h / (d * 0.5))  # Study time vs difficulty
        
        revision_probability = (difficulty_factor + (1 - forgetting_factor)) / 2
        revision_probability = revision_probability * (1 - study_quality * 0.3)  # Good study reduces need
        
        # Add some noise
        revision_probability += np.random.normal(0, 0.1)
        revision_probability = np.clip(revision_probability, 0, 1)
        
        targets.append(revision_probability)
    
    X = np.column_stack([study_hours, difficulty, retention_score, days_since_last_study])
    y = np.array(targets).reshape(-1, 1)
    
    return X, y

def train_enhanced_model():
    """Train the enhanced model with better data"""
    print("Generating training data...")
    X, y = generate_comprehensive_training_data()
    
    # Normalize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Convert to tensors
    X_tensor = torch.FloatTensor(X_scaled)
    y_tensor = torch.FloatTensor(y)
    
    # Split into train/validation
    split_idx = int(0.8 * len(X))
    X_train, X_val = X_tensor[:split_idx], X_tensor[split_idx:]
    y_train, y_val = y_tensor[:split_idx], y_tensor[split_idx:]
    
    # Initialize model
    model = StudyPredictor(input_size=4)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-5)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=50)
    
    print("Training model...")
    best_val_loss = float('inf')
    patience = 100
    patience_counter = 0
    
    for epoch in range(1000):
        # Training
        model.train()
        optimizer.zero_grad()
        train_pred = model(X_train)
        train_loss = criterion(train_pred, y_train)
        train_loss.backward()
        optimizer.step()
        
        # Validation
        model.eval()
        with torch.no_grad():
            val_pred = model(X_val)
            val_loss = criterion(val_pred, y_val)
        
        scheduler.step(val_loss)
        
        # Early stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            # Save best model
            model_dir = os.path.dirname(__file__)
            torch.save(model.state_dict(), os.path.join(model_dir, "study_predictor.pth"))
            # Save scaler
            with open(os.path.join(model_dir, "scaler.pkl"), 'wb') as f:
                pickle.dump(scaler, f)
        else:
            patience_counter += 1
        
        if epoch % 100 == 0:
            print(f"Epoch {epoch}: Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
        
        if patience_counter >= patience:
            print(f"Early stopping at epoch {epoch}")
            break
    
    print(f"Training completed. Best validation loss: {best_val_loss:.4f}")
    return model, scaler

def predict_next_revision_enhanced(model, scaler, study_hours, difficulty, retention_score, days_since_last=0):
    """Enhanced prediction function"""
    # Prepare input
    features = np.array([[study_hours, difficulty, retention_score, days_since_last]])
    features_scaled = scaler.transform(features)
    
    # Predict
    with torch.no_grad():
        model.eval()
        x = torch.FloatTensor(features_scaled)
        prediction = model(x).item()
    
    # Convert to days until next revision
    if prediction > 0.8:
        days = 1
        priority = "High"
    elif prediction > 0.6:
        days = 3
        priority = "Medium"
    elif prediction > 0.4:
        days = 7
        priority = "Low"
    else:
        days = 14
        priority = "Very Low"
    
    next_date = datetime.now() + timedelta(days=days)
    
    return {
        'prediction_score': prediction,
        'days_until_revision': days,
        'next_revision_date': next_date,
        'priority': priority
    }

# === Test and Save ===
if __name__ == "__main__":
    try:
        model, scaler = train_enhanced_model()
        
        # Test prediction
        test_result = predict_next_revision_enhanced(model, scaler, 2.0, 4.0, 0.6, 5)
        print("\nTest prediction:")
        print(f"Prediction score: {test_result['prediction_score']:.3f}")
        print(f"Days until revision: {test_result['days_until_revision']}")
        print(f"Priority: {test_result['priority']}")
        print(f"Next revision: {test_result['next_revision_date']}")
        
    except Exception as e:
        print(f"Error during training: {e}")
        import traceback
        traceback.print_exc()
