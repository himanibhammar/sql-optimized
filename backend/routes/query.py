from flask import Blueprint, request, jsonify
import logging

# Use the shared DatabaseManager instance
from .database import db_manager 
from models.llm import OllamaLLM
from utils.query_analyzer import QueryAnalyzer
from utils.performance import PerformanceAnalyzer

query_bp = Blueprint('query', __name__)
logger = logging.getLogger(__name__)

# Initialize only the stateless components at the global level
llm = OllamaLLM()
query_analyzer = QueryAnalyzer()
# DO NOT initialize PerformanceAnalyzer here because it needs a live db_uri
# performance_analyzer = PerformanceAnalyzer() # <-- This line is removed/commented out

@query_bp.route('/generate', methods=['POST'])
def generate_and_analyze_queries():
    """
    Orchestrates the entire process:
    1. Generates 3 query variations using RAG-LLM.
    2. Analyzes each query for performance and complexity.
    3. Returns a structured JSON object perfect for the frontend.
    """
    data = request.get_json()
    question = data.get('question')

    if not db_manager.connection:
        return jsonify({'success': False, 'error': 'Database not connected'}), 400

    try:
        # --- FIX: Create PerformanceAnalyzer here, now that we have a connection ---
        # Get the database URI from the active connection manager
        db_uri = db_manager.get_db_uri()
        performance_analyzer = PerformanceAnalyzer(db_uri=db_uri)

        # 1. Get Schema
        schema_result = db_manager.get_schema()
        schema = schema_result['schema']

        # 2. Generate 3 Query Variations
        llm_result = llm.generate_sql_query(question, schema)
        if not llm_result['success']:
            return jsonify(llm_result), 500

        analyzed_queries = []
        # 3. Analyze each query individually
        for query_info in llm_result.get('queries', []):
            sql = query_info.get('sql')
            if not sql: continue

            # a. Get the performance report (which includes the plan)
            performance_report = performance_analyzer.analyze_performance(sql)
            
            # b. Get static analysis
            static_analysis = query_analyzer.analyze_query_structure(sql)
            analysis_for_frontend = {
                "query_type": static_analysis.get("query_type"),
                "tables_used": len(static_analysis.get("tables_used", [])),
                "joins": len(static_analysis.get("joins", [])),
                "aggregations": len(static_analysis.get("aggregations", []))
            }
            # c. Assemble the final object for this query
            analyzed_queries.append({
                'label': query_info.get('label'),
                'sql': sql,
                'analysis': {
                    'performance': performance_report,
                    'structure': analysis_for_frontend,
                }
            })

        # 4. Return the complete, structured response for the frontend
        return jsonify({
            'success': True,
            'question': question,
            'queries': analyzed_queries,
            'model_used': llm_result.get('model_used')
        })

    except Exception as e:
        logger.error(f"Error in /generate endpoint: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
