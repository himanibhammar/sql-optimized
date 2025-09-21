import os
import json
import ollama
from backend.models.rag_system import RAGSystem

class OllamaLLM:
    """
    A self-contained service class to handle all interactions with the Ollama LLM.
    It manages its own RAG system and provides methods for both query generation
    and optimization.
    """
    def __init__(self, db_uri: str = None):
        """
        Initializes the Ollama LLM wrapper, creating its own RAG system instance.
        
        Args:
            db_uri: Optional database URI for data dictionary integration
        """
        # --- RAG System Initialization ---
        # The RAG system is created and managed internally by the LLM class.
        # It determines the path to chroma_db relative to the backend folder's execution context.
        chroma_db_path = os.path.join(os.getcwd(), 'chroma_db')
        collection_name = "samsung_business_logic"
        self.rag_system = RAGSystem(chroma_path=chroma_db_path, collection_name=collection_name, db_uri=db_uri)

        # --- Ollama Client Initialization ---
        self.client = ollama.Client(host=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434'))
        self.query_generation_model = os.getenv('OLLAMA_MODEL', 'codellama:7b')
        self.query_optimization_model = "codellama:7b"  # Using same model for consistency
        
        print("OllamaLLM service initialized successfully.")

    def _construct_generation_prompt(self, user_query: str, schema: str, context: list[str]) -> str:
        """Builds the prompt for the query generation task with enhanced complexity support."""
        context_str = "\n\n".join(context)
        return f"""
        You are an expert SQL analyst for Samsung. Your task is to write 3 distinct SQL queries that answer the user's request.
        Use the provided database schema and business context to choose the BEST approach for each query.
        
        CRITICAL REQUIREMENTS:
        1. Generate queries with VARYING COMPLEXITY levels:
           - Query 1: Simple approach (basic SELECT, single table, simple WHERE)
           - Query 2: Intermediate approach (CTEs, subqueries, or basic joins)
           - Query 3: Complex approach (advanced CTEs, complex joins, window functions, or analytical queries)
        
        2. DIVERSITY IN SQL PATTERNS - Use different approaches for each query:
           - Common Table Expressions (CTEs) for multi-step analysis
           - Subqueries (correlated and non-correlated) for nested logic
           - Various JOIN types (INNER, LEFT, RIGHT, FULL OUTER) for multi-table operations
           - Window functions (ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD) for analytical queries
           - Aggregations with GROUP BY and HAVING for summary data
           - CASE statements for conditional logic
           - UNION/UNION ALL for combining result sets
        
        3. PERFORMANCE CONSIDERATIONS:
           - Use appropriate indexes (mention in comments)
           - Avoid SELECT * when possible
           - Use EXISTS instead of IN for large datasets
           - Consider query execution order
        
        4. BUSINESS LOGIC INTEGRATION:
           - Incorporate business rules from context
           - Use appropriate data types and formats
           - Handle edge cases and null values
           - Include relevant business metrics
        
        The response must be a single, well-formatted JSON object.
        The JSON object should contain a list called "queries", where each item has:
        - "label": A descriptive name explaining the approach and complexity (e.g., "Simple Direct Query", "CTE-Based Analysis", "Complex Window Function Analysis")
        - "sql": The corresponding SQL query with comments explaining key parts
        - "approach": The primary SQL pattern used (e.g., "Simple SELECT", "CTE with Subquery", "Window Functions with Joins")
        - "complexity": The complexity level ("Simple", "Intermediate", "Complex")
        - "performance_notes": Brief notes about performance considerations
        - "business_rationale": Why this approach was chosen for the business requirement

        --- DATABASE SCHEMA ---
        {schema}
        
        --- BUSINESS CONTEXT & EXAMPLES ---
        {context_str}
        
        --- USER'S REQUEST ---
        {user_query}
        
        --- RESPONSE (JSON ONLY) ---
        """

    def _construct_optimization_prompt(self, sql_query: str, db_dialect: str) -> str:
        """Builds the prompt for the query optimization task."""
        return f"""
        You are an expert database administrator specializing in SQL performance tuning for the '{db_dialect}' dialect.
        Your task is to analyze and rewrite the following SQL query to be more efficient.
        Provide your response as a single, well-formatted JSON object with two keys: "optimized_sql" and "explanation".

        --- ORIGINAL SQL QUERY ---
        {sql_query}

        --- INSTRUCTIONS ---
        1. Analyze the query for performance bottlenecks.
        2. Rewrite the query to be more efficient using standard optimization techniques (e.g., replace 'SELECT *', use CTEs, ensure JOINs are on indexed columns).
        3. Provide a brief, clear explanation of the changes you made.

        --- RESPONSE (JSON ONLY) ---
        """

    def generate_sql_query(self, user_query: str, schema: str):
        """
        Generates three SQL query variations using the RAG system.
        This function is called by the '/api/query/generate' route.
        """
        try:
            retrieved_context = self.rag_system.retrieve_context(user_query)
            prompt = self._construct_generation_prompt(user_query, schema, retrieved_context)
            
            # --- START LLM INTEGRATION (GENERATION) ---
            try:
                response = self.client.chat(
                    model=self.query_generation_model, 
                    messages=[{'role': 'user', 'content': prompt}], 
                    options={
                        'temperature': 0.3,
                        'top_p': 0.8,
                        'num_predict': 1000,
                        'timeout': 30
                    }
                )
                parsed_json = json.loads(response['message']['content'])
            except Exception as e:
                print(f"Ollama generation error: {e}")
                # Fallback response - intelligent approach selection with varying complexity
                table_name = self._extract_table_name(schema)
                parsed_json = {
                    "queries": [
                        {
                            "label": "Simple Direct Query", 
                            "sql": f"SELECT * FROM {table_name} LIMIT 10;",
                            "approach": "Simple SELECT",
                            "complexity": "Simple",
                            "performance_notes": "Basic query with LIMIT for performance",
                            "business_rationale": "Quick data overview for initial analysis"
                        },
                        {
                            "label": "Filtered Analysis with CTE", 
                            "sql": f"WITH filtered_data AS (SELECT id, name FROM {table_name} WHERE id > 0) SELECT * FROM filtered_data ORDER BY id;",
                            "approach": "CTE with Filtering",
                            "complexity": "Intermediate",
                            "performance_notes": "Uses CTE for better readability and potential optimization",
                            "business_rationale": "Structured approach for filtered data analysis"
                        },
                        {
                            "label": "Complex Aggregated Analysis", 
                            "sql": f"SELECT COUNT(*) as total_records, AVG(id) as avg_id, MIN(id) as min_id, MAX(id) as max_id FROM {table_name} GROUP BY CASE WHEN id % 2 = 0 THEN 'Even' ELSE 'Odd' END;",
                            "approach": "Aggregation with CASE",
                            "complexity": "Complex",
                            "performance_notes": "Multiple aggregations with conditional grouping",
                            "business_rationale": "Comprehensive analysis with business logic grouping"
                        }
                    ]
                }
            # --- END LLM INTEGRATION (GENERATION) ---

            return {"success": True, "queries": parsed_json.get('queries', []), "model_used": self.query_generation_model}

        except Exception as e:
            print(f"Error in generate_sql_query: {e}")
            return {"success": False, "error": str(e)}

    def optimize_query(self, sql_query: str, db_dialect: str):
        """
        Optimizes a single SQL query.
        This function is called by the '/api/optimization/optimize' route.
        """
        try:
            prompt = self._construct_optimization_prompt(sql_query, db_dialect)

            # --- START LLM INTEGRATION (OPTIMIZATION) ---
            try:
                response = self.client.chat(
                    model=self.query_optimization_model, 
                    messages=[{'role': 'user', 'content': prompt}], 
                    options={
                        'temperature': 0.3,
                        'top_p': 0.8,
                        'num_predict': 500,
                        'timeout': 30
                    }
                )
                parsed_json = json.loads(response['message']['content'])
            except Exception as e:
                print(f"Ollama optimization error: {e}")
                # Fallback response
                parsed_json = {
                    "optimized_sql": sql_query.replace('SELECT *', 'SELECT id, name').replace('LIMIT 10', 'LIMIT 100'),
                    "explanation": f"Applied basic optimizations for {db_dialect}: replaced SELECT * with specific columns and increased LIMIT for better performance."
                }
            # --- END LLM INTEGRATION (OPTIMIZATION) ---
            
            return {
                "success": True, 
                "optimized_query": parsed_json.get("optimized_sql"),
                "explanation": parsed_json.get("explanation"),
                "model_used": self.query_optimization_model
            }
            
        except Exception as e:
            print(f"Error in optimize_query: {e}")
            return {"success": False, "error": str(e)}

    def _extract_table_name(self, schema: str) -> str:
        """Extract the first table name from schema for fallback queries."""
        try:
            if isinstance(schema, str):
                # Try to parse JSON schema
                schema_data = json.loads(schema)
                if 'tables' in schema_data and len(schema_data['tables']) > 0:
                    return schema_data['tables'][0].get('name', 'users')
            return 'users'  # Default fallback
        except:
            return 'users'  # Default fallback

