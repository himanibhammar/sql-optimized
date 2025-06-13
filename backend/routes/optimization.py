from flask import Blueprint, request, jsonify
from models.llm import OllamaLLM
from utils.query_analyzer import QueryAnalyzer
from utils.performance import PerformanceAnalyzer
import logging

logger = logging.getLogger(__name__)

optimization_bp = Blueprint('optimization', __name__)

# Import database manager from database routes
from routes.database import db_manager

# Initialize LLM and analyzers
llm = OllamaLLM()
query_analyzer = QueryAnalyzer()
performance_analyzer = PerformanceAnalyzer()

@optimization_bp.route('/optimize', methods=['POST'])
def optimize_query():
    """Optimize SQL query using LLM"""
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
        
        original_query = data['query']
        performance_context = data.get('performance_context', '')
        
        # Get database schema
        schema_result = db_manager.get_schema()
        if not schema_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 400
        
        schema = schema_result['schema']
        
        # Analyze original query performance
        original_analysis = query_analyzer.analyze_query(
            original_query, schema, db_manager.db_type
        )
        
        # Get original query execution plan
        original_plan_result = db_manager.get_query_plan(original_query)
        original_performance = performance_analyzer.analyze_performance(
            original_query, 
            schema, 
            db_manager.db_type, 
            original_plan_result.get('plan', [])
        )        # Optimize query using LLM
        optimization_result = llm.optimize_query(
            original_query, 
            schema, 
            performance_context
        )
        
        if not optimization_result['success']:
            return jsonify(optimization_result), 400
        
        optimized_query = optimization_result['optimized_query']
        
        # Analyze optimized query
        optimized_analysis = query_analyzer.analyze_query(
            optimized_query, schema, db_manager.db_type
        )
        
        # Get optimized query execution plan
        optimized_plan_result = db_manager.get_query_plan(optimized_query)
        optimized_performance = performance_analyzer.analyze_performance(
            optimized_query, 
            schema, 
            db_manager.db_type, 
            optimized_plan_result.get('plan', [])
        )
        
        # Compare performance
        performance_comparison = performance_analyzer.compare_performance(
            original_performance, optimized_performance
        )
        
        return jsonify({
            'success': True,
            'original_query': original_query,
            'optimized_query': optimized_query,
            'optimization_explanation': optimization_result['explanation'],
            'performance_impact': optimization_result['performance_impact'],
            'model_used': optimization_result['model_used'],
            'analysis': {
                'original': {
                    'query_analysis': original_analysis,
                    'performance_metrics': original_performance,
                    'execution_plan': original_plan_result.get('plan', [])
                },
                'optimized': {
                    'query_analysis': optimized_analysis,
                    'performance_metrics': optimized_performance,
                    'execution_plan': optimized_plan_result.get('plan', [])
                }
            },
            'performance_comparison': performance_comparison
        }), 200
        
    except Exception as e:
        logger.error(f"Query optimization error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@optimization_bp.route('/suggestions', methods=['POST'])
def get_optimization_suggestions():
    """Get optimization suggestions for a query"""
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
        
        query = data['query']
        
        # Get database schema
        schema_result = db_manager.get_schema()
        if not schema_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 400
        
        schema = schema_result['schema']
        
        # Analyze query
        analysis = query_analyzer.analyze_query(query, schema, db_manager.db_type)
        
        # Get execution plan
        plan_result = db_manager.get_query_plan(query)
        
        # Generate optimization suggestions
        suggestions = performance_analyzer.generate_optimization_suggestions(
            query, 
            schema, 
            db_manager.db_type, 
            analysis, 
            plan_result.get('plan', [])
        )
        
        return jsonify({
            'success': True,
            'query': query,
            'analysis': analysis,
            'suggestions': suggestions,
            'execution_plan': plan_result.get('plan', []) if plan_result['success'] else None
        }), 200
        
    except Exception as e:
        logger.error(f"Optimization suggestions error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@optimization_bp.route('/models/status', methods=['GET'])
def check_llm_models():
    """Check status of LLM models"""
    try:
        model_status = llm.check_model_availability()
        
        return jsonify({
            'success': True,
            'ollama_status': model_status,
            'query_generation_model': llm.query_generation_model,
            'query_optimization_model': llm.query_optimization_model
        }), 200
        
    except Exception as e:
        logger.error(f"Model status check error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@optimization_bp.route('/benchmark', methods=['POST'])
def benchmark_queries():
    """Benchmark multiple query versions"""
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
        iterations = data.get('iterations', 3)  # Number of benchmark iterations
        
        if not isinstance(queries, list) or len(queries) < 1:
            return jsonify({
                'success': False,
                'error': 'At least 1 query is required for benchmarking'
            }), 400
        
        # Get database schema
        schema_result = db_manager.get_schema()
        if not schema_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 400
        
        schema = schema_result['schema']
        
        # Benchmark each query
        benchmark_results = []
        
        for query_info in queries:
            query = query_info.get('sql', query_info.get('query', ''))
            label = query_info.get('label', 'Unnamed Query')
            
            if not query:
                continue
            
            # Run benchmark
            benchmark_data = performance_analyzer.benchmark_query(
                query, db_manager, iterations
            )
            
            benchmark_results.append({
                'label': label,
                'query': query,
                'benchmark': benchmark_data
            })
        
        # Generate benchmark summary
        summary = performance_analyzer.generate_benchmark_summary(benchmark_results)
        
        return jsonify({
            'success': True,
            'benchmark_results': benchmark_results,
            'summary': summary,
            'iterations': iterations
        }), 200
        
    except Exception as e:
        logger.error(f"Query benchmark error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500
