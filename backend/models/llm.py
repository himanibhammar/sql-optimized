import os
import json
from models.rag_system import RAGSystem

# This is where you would import your actual Ollama library
# For example: from ollama import Client

class OllamaLLM:
    """
    A self-contained service class to handle all interactions with the Ollama LLM.
    It manages its own RAG system and provides methods for both query generation
    and optimization.
    """
    def __init__(self):
        """
        Initializes the Ollama LLM wrapper, creating its own RAG system instance.
        """
        # --- RAG System Initialization ---
        # The RAG system is created and managed internally by the LLM class.
        # It determines the path to chroma_db relative to the backend folder's execution context.
        chroma_db_path = os.path.join(os.getcwd(), 'chroma_db')
        collection_name = "samsung_business_logic"
        self.rag_system = RAGSystem(chroma_path=chroma_db_path, collection_name=collection_name)

        # --- Ollama Client Initialization ---
        # This is where you would initialize your connection to the Ollama server.
        # self.client = Client(host=os.getenv('OLLAMA_HOST', 'http://localhost:11434'))
        self.query_generation_model = "codellama:7b-instruct"
        self.query_optimization_model = "codellama:13b-instruct" # Using a more powerful model for optimization
        
        print("OllamaLLM service initialized successfully.")

    def _construct_generation_prompt(self, user_query: str, schema: str, context: list[str]) -> str:
        """Builds the prompt for the query generation task."""
        context_str = "\n\n".join(context)
        return f"""
        You are an expert SQL analyst for Samsung. Your task is to write 3 distinct variations of a SQL query that answer the user's request.
        Use the provided database schema and business context. The response must be a single, well-formatted JSON object.
        The JSON object should contain a list called "queries", where each item in the list has a "label" (e.g., "CTE Version", "Subquery Version") and the corresponding "sql".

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
            # Replace this placeholder with your actual Ollama API call.
            # response = self.client.chat(model=self.query_generation_model, messages=[{'role': 'user', 'content': prompt}], format='json')
            # parsed_json = json.loads(response['message']['content'])
            
            # Placeholder JSON response for demonstration.
            parsed_json = {
                "queries": [
                    {"label": "CTE Version", "sql": "WITH analysis AS (SELECT * FROM sa_log_behavior_399) SELECT COUNT(*) FROM analysis;"},
                    {"label": "Subquery Version", "sql": "SELECT COUNT(*) FROM (SELECT * FROM sa_log_behavior_399) AS sub;"},
                    {"label": "Direct Join Version", "sql": "SELECT COUNT(a.deviceid) FROM sa_log_behavior_399 a JOIN query_1_model b ON a.dvc_modl_id = b.dvc_modl_id;"}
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
            # Replace this placeholder with your actual Ollama API call.
            # response = self.client.chat(model=self.query_optimization_model, messages=[{'role': 'user', 'content': prompt}], format='json')
            # parsed_json = json.loads(response['message']['content'])

            # Placeholder JSON response for demonstration.
            parsed_json = {
                "optimized_sql": f"SELECT\n    -- Optimized for {db_dialect}\n    column1, column2\nFROM\n    your_table\nWHERE\n    condition = true;",
                "explanation": "Replaced 'SELECT *' with specific columns to reduce I/O and improve readability. This is a sample explanation."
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

