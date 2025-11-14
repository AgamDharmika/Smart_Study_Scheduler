import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from backend.routes.scheduler_routes import schedule_bp
from backend.routes.user_routes import user_bp
from backend.routes.topic_routes import topic_bp
from backend.routes.notification_routes import notification_bp
from backend.config import SECRET_KEY, DEBUG
import traceback

# Initialize Flask app
app = Flask(__name__, static_folder='../frontend', static_url_path='/')
app.config['SECRET_KEY'] = SECRET_KEY
app.config['DEBUG'] = DEBUG

# Enable CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5000", "http://127.0.0.1:5000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Register blueprints
app.register_blueprint(schedule_bp)
app.register_blueprint(user_bp)
app.register_blueprint(topic_bp)
app.register_blueprint(notification_bp)

# Frontend routes
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/dashboard.html')
def serve_dashboard():
    return send_from_directory(app.static_folder, 'dashboard.html')

@app.route('/<path:filename>')
def serve_static(filename):
    try:
        return send_from_directory(app.static_folder, filename)
    except FileNotFoundError:
        return jsonify({"error": "File not found"}), 404

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

@app.errorhandler(Exception)
def handle_exception(e):
    print(f"Unhandled exception: {traceback.format_exc()}")
    return jsonify({"error": "An unexpected error occurred"}), 500

if __name__ == '__main__':
    try:
        print("Starting Smart Study Scheduler...")
        print(f"Debug mode: {DEBUG}")
        print("Database initialization...")
        from backend.db import db  # This will initialize the database
        print("Server starting on http://127.0.0.1:5000")
        app.run(debug=DEBUG, host='127.0.0.1', port=5000)
    except Exception as e:
        print(f"Failed to start application: {e}")
        print(traceback.format_exc())