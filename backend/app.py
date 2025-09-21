from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

# Import routes
from backend.routes.database import database_bp
from backend.routes.query import query_bp
from backend.routes.optimization import optimization_bp
from backend.routes.compare import compare_bp
from backend.routes.performance import performance_bp

# Register blueprints
app.register_blueprint(database_bp, url_prefix='/api/database')
app.register_blueprint(query_bp, url_prefix='/api/query')
app.register_blueprint(optimization_bp, url_prefix='/api/optimization')
app.register_blueprint(compare_bp, url_prefix='/api/compare')
app.register_blueprint(performance_bp, url_prefix='/api/performance')

@app.route('/')
def index():
    return jsonify({
        'message': 'SQL Query Optimizer API',
        'version': '1.0.0',
        'status': 'running'
    })

@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5001)),
        debug=app.config['DEBUG']
    )
