from flask import Blueprint, request, jsonify
from backend.db import db
from backend.model.pattern_model import StudyPatternModel, predict_revision_time
import torch
import os
import traceback

schedule_bp = Blueprint('schedule', __name__)

# Initialize ML model
model = StudyPatternModel()
model_path = os.path.join(os.path.dirname(__file__), "../model/study_predictor.pth")
if os.path.exists(model_path):
    try:
        model.load_state_dict(torch.load(model_path))
        model.eval()
        print("ML model loaded successfully")
    except Exception as e:
        print(f"Warning: Could not load ML model: {e}")
else:
    print(f"Warning: Model file not found at {model_path}. Using untrained model.")

@schedule_bp.route('/api/predict_revision', methods=['POST'])
def predict_revision():
    """Predict when a topic should be revised next"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        study_hours = data.get('study_hours')
        difficulty = data.get('difficulty')
        retention_score = data.get('retention_score')
        
        if any(x is None for x in [study_hours, difficulty, retention_score]):
            return jsonify({"error": "study_hours, difficulty, and retention_score are required"}), 400
        
        prediction = predict_revision_time(model, study_hours, difficulty, retention_score)
        
        # Convert prediction to human-readable recommendation
        if prediction > 0.7:
            recommendation = "Revise today - high priority"
            days_until_revision = 0
        elif prediction > 0.5:
            recommendation = "Revise within 2-3 days"
            days_until_revision = 2
        elif prediction > 0.3:
            recommendation = "Revise within a week"
            days_until_revision = 7
        else:
            recommendation = "Good for 2+ weeks"
            days_until_revision = 14
        
        return jsonify({
            "success": True,
            "prediction_score": float(prediction),
            "recommendation": recommendation,
            "days_until_revision": days_until_revision
        }), 200
        
    except Exception as e:
        print(f"Error predicting revision: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@schedule_bp.route('/api/study_stats/<int:user_id>', methods=['GET'])
def get_study_stats(user_id):
    """Get study statistics for a user"""
    try:
        with db.get_connection() as connection:
            cursor = connection.cursor(dictionary=True)
            
            # Get topic counts
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_topics,
                    COUNT(CASE WHEN is_completed = TRUE THEN 1 END) as completed_topics,
                    COUNT(CASE WHEN next_revision <= NOW() THEN 1 END) as due_today
                FROM topics WHERE user_id = %s
            """, (user_id,))
            topic_stats = cursor.fetchone()
            
            # Get total study time
            cursor.execute("""
                SELECT COALESCE(SUM(study_time), 0) as total_study_time
                FROM study_sessions WHERE user_id = %s
            """, (user_id,))
            time_stats = cursor.fetchone()
            
            # Get average retention score
            cursor.execute("""
                SELECT COALESCE(AVG(retention_score), 0.5) as avg_retention
                FROM topics WHERE user_id = %s AND is_completed = FALSE
            """, (user_id,))
            retention_stats = cursor.fetchone()
            
            return jsonify({
                "success": True,
                "stats": {
                    "total_topics": topic_stats['total_topics'],
                    "completed_topics": topic_stats['completed_topics'],
                    "due_today": topic_stats['due_today'],
                    "total_study_time": float(time_stats['total_study_time']),
                    "average_retention": float(retention_stats['avg_retention'])
                }
            }), 200
            
    except Exception as e:
        print(f"Error getting study stats: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@schedule_bp.route('/api/health', methods=['GET'])
def health_check():
    """API health check"""
    try:
        with db.get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
        
        return jsonify({
            "success": True,
            "message": "API is healthy",
            "database": "connected",
            "ml_model": "loaded" if model else "not_loaded"
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "database": "disconnected"
        }), 500
