from flask import Blueprint, request, jsonify
from backend.models.database import DatabaseManager
import logging

logger = logging.getLogger(__name__)

database_bp = Blueprint('database', __name__)

# Global database manager instance
db_manager = DatabaseManager()

@database_bp.route('/connect', methods=['POST'])
def connect_database():
    """Connect to a database"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or 'type' not in data:
            return jsonify({
                'success': False,
                'error': 'Database type is required'
            }), 400
        
        db_type = data['type']
        
        # Validate database type specific requirements
        if db_type == 'sqlite':
            if 'path' not in data:
                return jsonify({
                    'success': False,
                    'error': 'Database path is required for SQLite'
                }), 400
        elif db_type in ['mysql', 'postgresql']:
            required_fields = ['host', 'user', 'password', 'database']
            missing_fields = [field for field in required_fields if field not in data]
            if missing_fields:
                return jsonify({
                    'success': False,
                    'error': f'Missing required fields: {", ".join(missing_fields)}'
                }), 400
        else:
            return jsonify({
                'success': False,
                'error': f'Unsupported database type: {db_type}'
            }), 400
        
        # Attempt connection
        result = db_manager.connect(data)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Database connection error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@database_bp.route('/schema', methods=['GET'])
def get_database_schema():
    """Get database schema information"""
    try:
        result = db_manager.get_schema()
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Schema retrieval error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@database_bp.route('/disconnect', methods=['POST'])
def disconnect_database():
    """Disconnect from database"""
    try:
        db_manager.disconnect()
        return jsonify({
            'success': True,
            'message': 'Database disconnected successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Database disconnection error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@database_bp.route('/test-connection', methods=['POST'])
def test_database_connection():
    """Test database connection without storing it"""
    try:
        data = request.get_json()
        
        if not data or 'type' not in data:
            return jsonify({
                'success': False,
                'error': 'Database type is required'
            }), 400
        
        # Create temporary database manager for testing
        temp_db_manager = DatabaseManager()
        result = temp_db_manager.connect(data)
        
        # Disconnect immediately after testing
        temp_db_manager.disconnect()
        
        return jsonify(result), 200 if result['success'] else 400
        
    except Exception as e:
        logger.error(f"Database connection test error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@database_bp.route('/status', methods=['GET'])
def get_connection_status():
    """Get current database connection status"""
    try:
        is_connected = db_manager.connection is not None
        
        return jsonify({
            'success': True,
            'connected': is_connected,
            'database_type': db_manager.db_type if is_connected else None
        }), 200
        
    except Exception as e:
        logger.error(f"Connection status error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500
