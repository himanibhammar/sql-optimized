from flask import Blueprint, request, jsonify
import logging

# Use the shared DatabaseManager instance
from backend.routes.database import db_manager 
from backend.models.llm import OllamaLLM
from backend.utils.query_analyzer import QueryAnalyzer
from backend.utils.performance import PerformanceAnalyzer
from backend.utils.enhanced_performance_analyzer import EnhancedPerformanceAnalyzer
from backend.utils.explanation_generator import QueryExplanationGenerator

query_bp = Blueprint('query', __name__)
logger = logging.getLogger(__name__)

# Initialize only the stateless components at the global level
# Note: LLM and analyzers will be initialized per request to get database URI
query_analyzer = QueryAnalyzer()
explanation_generator = QueryExplanationGenerator()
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
        # Get the database URI from the active connection manager
        db_uri = db_manager.get_db_uri()
        
        # Initialize enhanced analyzers
        enhanced_performance_analyzer = EnhancedPerformanceAnalyzer(db_uri=db_uri)
        legacy_performance_analyzer = PerformanceAnalyzer(db_uri=db_uri)

        # 1. Get Schema
        schema_result = db_manager.get_schema()
        schema = schema_result['schema']

        # 2. Initialize LLM with database URI for data dictionary integration
        llm = OllamaLLM(db_uri=db_uri)

        # 3. Generate 3 Query Variations with enhanced complexity
        llm_result = llm.generate_sql_query(question, schema)
        if not llm_result['success']:
            return jsonify(llm_result), 500

        analyzed_queries = []
        # 4. Analyze each query individually with comprehensive analysis
        for query_info in llm_result.get('queries', []):
            sql = query_info.get('sql')
            if not sql: 
                continue

            # a. Get enhanced performance analysis (5-factor scoring)
            enhanced_performance = enhanced_performance_analyzer.analyze_query_performance(sql)
            
            # b. Get legacy performance analysis for compatibility
            legacy_performance = legacy_performance_analyzer.analyze_performance(sql)
            
            # c. Get static analysis
            static_analysis = query_analyzer.analyze_query_structure(sql)
            
            # d. Generate comprehensive explanation document
            explanation_document = explanation_generator.generate_explanation_document(
                query_info, enhanced_performance, schema
            )
            
            # e. Assemble the final object for this query
            analyzed_queries.append({
                'label': query_info.get('label'),
                'sql': sql,
                'approach': query_info.get('approach', 'Unknown'),
                'complexity': query_info.get('complexity', 'Unknown'),
                'performance_notes': query_info.get('performance_notes', ''),
                'business_rationale': query_info.get('business_rationale', ''),
                'analysis': {
                    'enhanced_performance': enhanced_performance,
                    'legacy_performance': legacy_performance,
                    'structure': {
                        "query_type": static_analysis.get("query_type"),
                        "tables_used": len(static_analysis.get("tables_used", [])),
                        "joins": len(static_analysis.get("joins", [])),
                        "aggregations": len(static_analysis.get("aggregations", []))
                    }
                },
                'explanation_document': explanation_document
            })

        # 5. Return the complete, structured response for the frontend
        return jsonify({
            'success': True,
            'question': question,
            'queries': analyzed_queries,
            'model_used': llm_result.get('model_used'),
            'analysis_summary': {
                'total_queries': len(analyzed_queries),
                'complexity_distribution': _get_complexity_distribution(analyzed_queries),
                'performance_overview': _get_performance_overview(analyzed_queries)
            }
        })

    except Exception as e:
        logger.error(f"Error in /generate endpoint: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

def _get_complexity_distribution(analyzed_queries):
    """Get complexity distribution summary."""
    distribution = {"Simple": 0, "Intermediate": 0, "Complex": 0, "Unknown": 0}
    
    for query in analyzed_queries:
        complexity = query.get('complexity', 'Unknown')
        distribution[complexity] = distribution.get(complexity, 0) + 1
    
    return distribution

def _get_performance_overview(analyzed_queries):
    """Get performance overview summary."""
    if not analyzed_queries:
        return {"average_score": 0, "grade_distribution": {}}
    
    scores = []
    grades = []
    
    for query in analyzed_queries:
        enhanced_perf = query.get('analysis', {}).get('enhanced_performance', {})
        if enhanced_perf.get('status') == 'success':
            scores.append(enhanced_perf.get('performance_score', 0))
            grades.append(enhanced_perf.get('performance_grade', 'F'))
    
    if not scores:
        return {"average_score": 0, "grade_distribution": {}}
    
    # Calculate grade distribution
    grade_dist = {}
    for grade in grades:
        grade_dist[grade] = grade_dist.get(grade, 0) + 1
    
    return {
        "average_score": round(sum(scores) / len(scores), 1),
        "grade_distribution": grade_dist,
        "best_performing_query": max(scores) if scores else 0,
        "worst_performing_query": min(scores) if scores else 0
    }
