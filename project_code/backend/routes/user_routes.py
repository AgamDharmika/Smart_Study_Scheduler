from flask import Blueprint, request, jsonify
from mysql.connector import Error
from backend.db import db
from datetime import datetime, timedelta
import traceback

user_bp = Blueprint('users', __name__)

class UserService:
    @staticmethod
    def create_user(name, email):
        """Create a new user with mandatory email"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor()
                
                # Check if user already exists with this email
                check_query = "SELECT id FROM users WHERE email = %s AND is_active = TRUE"
                cursor.execute(check_query, (email,))
                existing_user = cursor.fetchone()
                
                if existing_user:
                    raise Exception("User with this email already exists")
                
                # Create new user
                query = "INSERT INTO users (name, email) VALUES (%s, %s)"
                cursor.execute(query, (name, email))
                connection.commit()
                user_id = cursor.lastrowid
                return {"id": user_id, "name": name, "email": email}
        except Error as e:
            raise Exception(f"Failed to create user: {str(e)}")
    
    @staticmethod
    def login_user(email, name=None):
        """Login existing user by email (and optionally verify name)"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                # Find user by email
                if name:
                    # Verify both email and name match
                    query = "SELECT * FROM users WHERE email = %s AND name = %s AND is_active = TRUE"
                    cursor.execute(query, (email, name))
                else:
                    # Login with just email
                    query = "SELECT * FROM users WHERE email = %s AND is_active = TRUE"
                    cursor.execute(query, (email,))
                
                user = cursor.fetchone()
                return user
        except Error as e:
            raise Exception(f"Failed to login user: {str(e)}")
    
    @staticmethod
    def check_email_exists(email):
        """Check if email already exists"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor()
                query = "SELECT id FROM users WHERE email = %s AND is_active = TRUE"
                cursor.execute(query, (email,))
                user = cursor.fetchone()
                return user is not None
        except Error as e:
            raise Exception(f"Failed to check email: {str(e)}")
    
    @staticmethod
    def get_user(user_id):
        """Get user by ID"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                query = "SELECT * FROM users WHERE id = %s AND is_active = TRUE"
                cursor.execute(query, (user_id,))
                user = cursor.fetchone()
                if not user:
                    raise Exception("User not found")
                return user
        except Error as e:
            raise Exception(f"Failed to get user: {str(e)}")
    
    @staticmethod
    def update_push_subscription(user_id, subscription):
        """Update user's push subscription"""
        try:
            with db.get_connection() as connection:
                cursor = connection.cursor()
                query = "UPDATE users SET push_subscription = %s WHERE id = %s"
                cursor.execute(query, (subscription, user_id))
                connection.commit()
                return True
        except Error as e:
            raise Exception(f"Failed to update push subscription: {str(e)}")

@user_bp.route('/api/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        
        if not name:
            return jsonify({"error": "Name is required"}), 400
        
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        # Validate email format (basic validation)
        if '@' not in email or '.' not in email:
            return jsonify({"error": "Please enter a valid email address"}), 400
        
        user = UserService.create_user(name, email)
        return jsonify({
            "success": True,
            "user": user,
            "message": "Account created successfully"
        }), 201
        
    except Exception as e:
        error_msg = str(e)
        if "already exists" in error_msg:
            return jsonify({"error": "An account with this email already exists. Please login instead."}), 409
        print(f"Error creating user: {traceback.format_exc()}")
        return jsonify({"error": error_msg}), 500

@user_bp.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        email = data.get('email', '').strip()
        name = data.get('name', '').strip()
        
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        user = UserService.login_user(email, name)
        if user:
            return jsonify({
                "success": True,
                "user": user,
                "message": "Login successful"
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "Invalid credentials. Please check your email and name.",
                "message": "Login failed"
            }), 401
        
    except Exception as e:
        print(f"Error logging in user: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@user_bp.route('/api/check_email', methods=['POST'])
def check_email():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        email = data.get('email', '').strip()
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        exists = UserService.check_email_exists(email)
        return jsonify({
            "success": True,
            "email_exists": exists
        }), 200
        
    except Exception as e:
        print(f"Error checking email: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@user_bp.route('/api/create_user', methods=['POST'])
def create_user():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        name = data.get('name', '').strip()
        if not name:
            return jsonify({"error": "Name is required"}), 400
        
        email = data.get('email', '').strip() or None
        
        user = UserService.create_user(name, email)
        return jsonify({
            "success": True,
            "user": user,
            "message": "User created successfully"
        }), 201
        
    except Exception as e:
        print(f"Error creating user: {traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

@user_bp.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        user = UserService.get_user(user_id)
        return jsonify({"success": True, "user": user}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 404

@user_bp.route('/api/users/<int:user_id>/subscribe', methods=['POST'])
def update_push_subscription(user_id):
    try:
        data = request.get_json()
        subscription = data.get('subscription')
        
        if not subscription:
            return jsonify({"error": "Subscription data required"}), 400
        
        UserService.update_push_subscription(user_id, str(subscription))
        return jsonify({
            "success": True,
            "message": "Push subscription updated successfully"
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500
