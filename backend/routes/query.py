from flask import Blueprint, request, jsonify
from models.database import DatabaseManager
from models.llm import OllamaLLM
from utils.query_analyzer import QueryAnalyzer
from utils.performance import PerformanceAnalyzer
import logging
import time

logger = logging.getLogger(__name__)

query_bp = Blueprint('query', __name__)

# Import database manager from database routes
from routes.database import db_manager

# Initialize LLM and analyzers
llm = OllamaLLM()
query_analyzer = QueryAnalyzer()
performance_analyzer = PerformanceAnalyzer()

@query_bp.route('/generate', methods=['POST'])
def generate_sql_query():
    """Generate SQL query from natural language"""
    try:
        data = request.get_json()
        
        if not data or 'question' not in data:
            return jsonify({
                'success': False,
                'error': 'Natural language question is required'
            }), 400
        
        # Check if database is connected
        if not db_manager.connection:
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        # Get database schema
        schema_result = db_manager.get_schema()
        if not schema_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 400
        
        # Generate SQL queries using LLM
        question = data['question']
        schema = schema_result['schema']
        
        result = llm.generate_sql_query(question, schema)
        
        if result['success']:
            # Analyze each generated query
            analyzed_queries = []
            for query_info in result['queries']:
                analysis = query_analyzer.analyze_query(
                    query_info['sql'], 
                    schema, 
                    db_manager.db_type
                )
                
                analyzed_queries.append({
                    **query_info,
                    'analysis': analysis
                })
            
            return jsonify({
                'success': True,
                'question': question,
                'queries': analyzed_queries,
                'model_used': result['model_used'],
                'schema_summary': {
                    'database_type': schema['database_type'],
                    'table_count': len(schema['tables']),
                    'tables': list(schema['tables'].keys())
                }
            }), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Query generation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@query_bp.route('/execute', methods=['POST'])
def execute_query():
    """Execute SQL query and return results"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'SQL query is required'
            }), 400
        
        # Check if database is connected
        if not db_manager.connection:
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        query = data['query'].strip()
        
        # Security check: only allow SELECT statements for safety
        if not query.upper().startswith('SELECT'):
            return jsonify({
                'success': False,
                'error': 'Only SELECT queries are allowed for security reasons'
            }), 400
        
        # Measure execution time
        start_time = time.time()
        result = db_manager.execute_query(query)
        execution_time = time.time() - start_time
        
        if result['success']:
            # Add execution metrics
            result['execution_time'] = round(execution_time * 1000, 2)  # Convert to milliseconds
            result['executed_query'] = query
            
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Query execution error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@query_bp.route('/explain', methods=['POST'])
def explain_query():
    """Get query execution plan"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'SQL query is required'
            }), 400
        
        # Check if database is connected
        if not db_manager.connection:
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        query = data['query'].strip()
        
        # Get query execution plan
        plan_result = db_manager.get_query_plan(query)
        
        if plan_result['success']:
            return jsonify(plan_result), 200
        else:
            return jsonify(plan_result), 400
            
    except Exception as e:
        logger.error(f"Query explanation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@query_bp.route('/compare', methods=['POST'])
def compare_queries():
    """Compare performance of multiple queries"""
    try:
        data = request.get_json()
        
        if not data or 'queries' not in data:
            return jsonify({
                'success': False,
                'error': 'List of queries is required'
            }), 400
        
        # Check if database is connected
        if not db_manager.connection:
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        queries = data['queries']
        
        if not isinstance(queries, list) or len(queries) < 2:
            return jsonify({
                'success': False,
                'error': 'At least 2 queries are required for comparison'
            }), 400
        
        # Get database schema for analysis
        schema_result = db_manager.get_schema()
        if not schema_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 400
        
        schema = schema_result['schema']
        
        # Analyze and compare queries
        comparison_results = []
        
        for i, query_info in enumerate(queries):
            query = query_info.get('sql', query_info.get('query', ''))
            label = query_info.get('label', f'Query {i+1}')
            
            if not query:
                continue
            
            # Get execution plan and performance metrics
            plan_result = db_manager.get_query_plan(query)
            performance_metrics = performance_analyzer.analyze_performance(
                query, schema, db_manager.db_type, plan_result.get('plan', [])
            )
            
            comparison_results.append({
                'label': label,
                'query': query,
                'performance_metrics': performance_metrics,
                'execution_plan': plan_result.get('plan', []) if plan_result['success'] else None
            })
        
        # Generate comparison summary
        comparison_summary = performance_analyzer.generate_comparison_summary(comparison_results)
        
        return jsonify({
            'success': True,
            'comparisons': comparison_results,
            'summary': comparison_summary,
            'recommendation': performance_analyzer.get_recommendation(comparison_results)
        }), 200
        
    except Exception as e:
        logger.error(f"Query comparison error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@query_bp.route('/validate', methods=['POST'])
def validate_query():
    """Validate SQL query syntax"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'SQL query is required'
            }), 400
        
        query = data['query'].strip()
        
        # Basic syntax validation
        validation_result = query_analyzer.validate_syntax(query, db_manager.db_type)
        
        return jsonify({
            'success': True,
            'valid': validation_result['valid'],
            'errors': validation_result.get('errors', []),
            'warnings': validation_result.get('warnings', [])
        }), 200
        
    except Exception as e:
        logger.error(f"Query validation error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500
