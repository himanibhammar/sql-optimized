from flask import Blueprint, request, jsonify
import logging
import time

# Import the shared database manager
from backend.routes.database import db_manager

compare_bp = Blueprint('compare', __name__)
logger = logging.getLogger(__name__)

@compare_bp.route('/compare', methods=['POST'])
def compare_queries():
    """
    Receives a list of queries, executes them, and returns
    a comparison of their results and performance.
    """
    data = request.get_json()
    queries = data.get('queries') # Expect a list of query strings

    if not queries or not isinstance(queries, list):
        return jsonify({'success': False, 'error': 'A list of queries is required.'}), 400

    if not db_manager.connection:
        return jsonify({'success': False, 'error': 'Database not connected'}), 400

    comparison_results = []
    for query_info in queries:
        sql = query_info.get('sql')
        label = query_info.get('label', 'Untitled Query')
        
        if not sql:
            continue

        try:
            start_time = time.perf_counter()
            # Use the execute_query method we defined in the DatabaseManager
            result = db_manager.execute_query(sql)
            end_time = time.perf_counter()
            
            execution_time_ms = (end_time - start_time) * 1000

            if result['success']:
                comparison_results.append({
                    'label': label,
                    'sql': sql,
                    'status': 'Success',
                    'execution_time_ms': round(execution_time_ms, 2),
                    'row_count': result.get('row_count', 0),
                    'data': result.get('data', [])[:5], # Return first 5 rows as a preview
                })
            else:
                comparison_results.append({
                    'label': label,
                    'sql': sql,
                    'status': 'Error',
                    'error_message': result.get('error'),
                })
        except Exception as e:
            logger.error(f"Error executing query for comparison: {sql} - {e}")
            comparison_results.append({
                'label': label,
                'sql': sql,
                'status': 'Error',
                'error_message': str(e),
            })
    
    return jsonify({'success': True, 'comparison': comparison_results})
