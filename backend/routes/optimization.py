# In backend/routes/optimization.py

from flask import Blueprint, request, jsonify
import logging

# Import shared components
from backend.routes.database import db_manager
from backend.models.llm import OllamaLLM
from backend.utils.query_analyzer import QueryAnalyzer
from backend.utils.performance import PerformanceAnalyzer
from backend.utils.optimizer import QueryOptimizer

optimization_bp = Blueprint('optimization', __name__)
logger = logging.getLogger(__name__)

# Initialize only the stateless components
llm = OllamaLLM()
query_analyzer = QueryAnalyzer()
optimizer = QueryOptimizer(llm_instance=llm)
# DO NOT initialize PerformanceAnalyzer here

@optimization_bp.route('/optimize', methods=['POST'])
def optimize_query():
    try:
        data = request.get_json()
        original_query = data.get('query')
        
        if not original_query:
            return jsonify({'success': False, 'error': 'SQL query is required'}), 400
            
        if not db_manager.connection:
            return jsonify({'success': False, 'error': 'Database not connected'}), 400
        
        # --- FIX: Create PerformanceAnalyzer here, inside the route ---
        db_uri = db_manager.get_db_uri()
        performance_analyzer = PerformanceAnalyzer(db_uri=db_uri)

        db_dialect = db_manager.get_dialect()
        optimization_result = optimizer.optimize_query(original_query, db_dialect)
        
        if not optimization_result['success']:
            return jsonify(optimization_result), 500
        
        optimized_query = optimization_result['optimized_query']
        
        original_perf = performance_analyzer.analyze_performance(original_query)
        optimized_perf = performance_analyzer.analyze_performance(optimized_query)
        
        return jsonify({
            'success': True,
            'original_query': {
                'sql': original_query,
                'analysis': query_analyzer.analyze_query_structure(original_query),
                'performance': original_perf
            },
            'optimized_query': {
                'sql': optimized_query,
                'analysis': query_analyzer.analyze_query_structure(optimized_query),
                'performance': optimized_perf,
                'explanation': optimization_result['explanation']
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Query optimization error: {str(e)}")
        return jsonify({'success': False, 'error': f'Internal server error: {str(e)}'}), 500

