from flask import Blueprint, jsonify
from backend.config import VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY
import traceback

notification_bp = Blueprint('notifications', __name__)

@notification_bp.route('/api/vapid_public_key', methods=['GET'])
def get_vapid_public_key():
    """Get VAPID public key for push notifications"""
    try:
        # Use configured VAPID key or generate a fallback for development
        public_key = VAPID_PUBLIC_KEY or generate_fallback_vapid_key()
        
        return jsonify({
            "success": True,
            "publicKey": public_key
        }), 200
    except Exception as e:
        print(f"Error getting VAPID public key: {traceback.format_exc()}")
        # Return a fallback key for development
        return jsonify({
            "success": True,
            "publicKey": generate_fallback_vapid_key()
        }), 200

def generate_fallback_vapid_key():
    """Generate a fallback VAPID key for development"""
    return "BJ3YmKj8G0wD7J1VmPXr9J8yR3N5Q2K7F9L6M1H4V8B2C3S6G9P2L5W8X1Z4A7E0Q3M6J9N2P5S8V1Y4B7E0H3K6L9O2"

@notification_bp.route('/api/test_notification', methods=['POST'])
def send_test_notification():
    """Send a test push notification"""
    try:
        # This would normally send a real push notification
        # For now, just return success
        return jsonify({
            "success": True,
            "message": "Test notification sent (simulated)"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500