from flask import Blueprint, request, jsonify
from mysql.connector import Error
from backend.db import db
from backend.model.pattern_model import predict_revision_time, StudyPatternModel
from datetime import datetime, timedelta
import traceback
import torch

topic_bp = Blueprint('topics', __name__)

class TopicService:
    @staticmethod
    def create_topic(user_id, name, description=None, difficulty=3):
        """Create a new topic"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor()
                
                # Calculate initial next revision (1 day for new topics)
                next_revision = datetime.now() + timedelta(days=1)
                
                query = """
                    INSERT INTO topics (user_id, name, description, difficulty, next_revision) 
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(query, (user_id, name, description, difficulty, next_revision))
                connection.commit()
                
                topic_id = cursor.lastrowid
                return {
                    "id": topic_id,
                    "name": name,
                    "description": description,
                    "difficulty": difficulty,
                    "next_revision": next_revision.isoformat()
                }
        except Error as e:
            raise Exception(f"Failed to create topic: {str(e)}")
    
    @staticmethod
    def get_user_topics(user_id, include_completed=False):
        """Get all topics for a user"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                where_clause = "WHERE user_id = %s"
                params = [user_id]
                
                if not include_completed:
                    where_clause += " AND is_completed = FALSE"
                
                query = f"""
                    SELECT id, name, description, difficulty, study_hours, 
                           total_study_time, retention_score, last_studied, 
                           next_revision, revision_count, is_completed, created_at
                    FROM topics 
                    {where_clause}
                    ORDER BY next_revision ASC, created_at DESC
                """
                
                cursor.execute(query, params)
                topics = cursor.fetchall()
                
                # Convert datetime objects to ISO strings
                for topic in topics:
                    for key, value in topic.items():
                        if isinstance(value, datetime):
                            topic[key] = value.isoformat() if value else None
                
                return topics
        except Error as e:
            raise Exception(f"Failed to get topics: {str(e)}")
    
    @staticmethod
    def get_todays_revisions(user_id):
        """Get topics that need revision today"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                today = datetime.now().replace(hour=23, minute=59, second=59)
                
                query = """
                    SELECT id, name, description, difficulty, study_hours,
                           total_study_time, retention_score, last_studied,
                           next_revision, revision_count
                    FROM topics 
                    WHERE user_id = %s 
                    AND is_completed = FALSE
                    AND next_revision <= %s
                    ORDER BY next_revision ASC
                """
                
                cursor.execute(query, (user_id, today))
                topics = cursor.fetchall()
                
                # Convert datetime objects to ISO strings
                for topic in topics:
                    for key, value in topic.items():
                        if isinstance(value, datetime):
                            topic[key] = value.isoformat() if value else None
                
                return topics
        except Error as e:
            raise Exception(f"Failed to get today's revisions: {str(e)}")
    
    @staticmethod
    def mark_topic_revised(topic_id, user_id, study_time, performance_score=None, notes=None):
        """Mark a topic as revised and update next revision time"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                # Get current topic data
                cursor.execute("""
                    SELECT difficulty, study_hours, total_study_time, 
                           retention_score, revision_count
                    FROM topics WHERE id = %s AND user_id = %s
                """, (topic_id, user_id))
                
                topic = cursor.fetchone()
                if not topic:
                    raise Exception("Topic not found")
                
                # Update topic statistics
                new_total_time = float(topic['total_study_time']) + study_time
                new_revision_count = topic['revision_count'] + 1
                
                # Calculate new retention score based on performance
                if performance_score is not None:
                    new_retention = (float(topic['retention_score']) + performance_score) / 2
                else:
                    # Default improvement if no performance score provided
                    new_retention = min(1.0, float(topic['retention_score']) + 0.1)
                
                # Use ML model to predict next revision time
                try:
                    model = StudyPatternModel()
                    # Try to load trained model
                    model_path = "backend/model/study_predictor.pth"
                    try:
                        model.load_state_dict(torch.load(model_path))
                        model.eval()
                    except:
                        pass  # Use untrained model if no saved model
                    
                    days_until_next = predict_revision_time(
                        model, study_time, topic['difficulty'], new_retention
                    )
                    
                    # Convert to actual days (model returns probability, convert to days)
                    if days_until_next > 0.8:
                        days = 1
                    elif days_until_next > 0.6:
                        days = 3
                    elif days_until_next > 0.4:
                        days = 7
                    else:
                        days = 14
                        
                except Exception as e:
                    print(f"ML prediction failed, using fallback: {e}")
                    # Fallback: adaptive spacing based on revision count
                    days = min(30, max(1, new_revision_count * 2))
                
                next_revision = datetime.now() + timedelta(days=days)
                
                # Update topic
                cursor.execute("""
                    UPDATE topics 
                    SET total_study_time = %s, retention_score = %s, 
                        revision_count = %s, last_studied = NOW(),
                        next_revision = %s
                    WHERE id = %s AND user_id = %s
                """, (new_total_time, new_retention, new_revision_count, 
                     next_revision, topic_id, user_id))
                
                # Record study session
                cursor.execute("""
                    INSERT INTO study_sessions 
                    (topic_id, user_id, study_time, performance_score, notes)
                    VALUES (%s, %s, %s, %s, %s)
                """, (topic_id, user_id, study_time, performance_score, notes))
                
                connection.commit()
                
                return {
                    "success": True,
                    "next_revision": next_revision.isoformat(),
                    "retention_score": new_retention,
                    "revision_count": new_revision_count
                }
                
        except Error as e:
            raise Exception(f"Failed to mark topic as revised: {str(e)}")
    
    @staticmethod
    def delete_topic(topic_id, user_id):
        """Delete a topic"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute(
                    "DELETE FROM topics WHERE id = %s AND user_id = %s",
                    (topic_id, user_id)
                )
                connection.commit()
                return cursor.rowcount > 0
        except Error as e:
            raise Exception(f"Failed to delete topic: {str(e)}")

@topic_bp.route('/api/topics', methods=['POST'])
def create_topic():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        user_id = data.get('user_id')
        name = data.get('name', '').strip()
        description = data.get('description', '').strip() or None
        difficulty = data.get('difficulty', 3)
        
        if not user_id or not name:
            return jsonify({"error": "User ID and name are required"}), 400
        
        if not isinstance(difficulty, int) or difficulty < 1 or difficulty > 5:
            return jsonify({"error": "Difficulty must be between 1 and 5"}), 400
        
        topic = TopicService.create_topic(user_id, name, description, difficulty)
        return jsonify({
            "success": True,
            "topic": topic,
            "message": "Topic created successfully"
        }), 201
        
    except Exception as e:
        print(f"Error creating topic: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@topic_bp.route('/api/users/<int:user_id>/topics', methods=['GET'])
def get_user_topics(user_id):
    try:
        include_completed = request.args.get('include_completed', 'false').lower() == 'true'
        topics = TopicService.get_user_topics(user_id, include_completed)
        return jsonify({"success": True, "topics": topics}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@topic_bp.route('/api/users/<int:user_id>/topics/today', methods=['GET'])
def get_todays_revisions(user_id):
    try:
        topics = TopicService.get_todays_revisions(user_id)
        return jsonify({"success": True, "topics": topics}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@topic_bp.route('/api/topics/<int:topic_id>/revise', methods=['POST'])
def mark_topic_revised(topic_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        user_id = data.get('user_id')
        study_time = data.get('study_time')
        performance_score = data.get('performance_score')
        notes = data.get('notes')
        
        if not user_id or study_time is None:
            return jsonify({"error": "User ID and study time are required"}), 400
        
        if not isinstance(study_time, (int, float)) or study_time <= 0:
            return jsonify({"error": "Study time must be a positive number"}), 400
        
        if performance_score is not None:
            if not isinstance(performance_score, (int, float)) or performance_score < 0 or performance_score > 1:
                return jsonify({"error": "Performance score must be between 0 and 1"}), 400
        
        result = TopicService.mark_topic_revised(
            topic_id, user_id, study_time, performance_score, notes
        )
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Error marking topic as revised: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@topic_bp.route('/api/topics/<int:topic_id>', methods=['DELETE'])
def delete_topic(topic_id):
    try:
        data = request.get_json()
        user_id = data.get('user_id') if data else None
        
        if not user_id:
            return jsonify({"error": "User ID is required"}), 400
        
        success = TopicService.delete_topic(topic_id, user_id)
        if not success:
            return jsonify({"error": "Topic not found"}), 404
        
        return jsonify({"success": True, "message": "Topic deleted successfully"}), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500