import json
# Import your actual LLM class
from backend.models.llm import OllamaLLM 

class QueryOptimizer:
    def __init__(self, llm_instance: OllamaLLM):
        self.llm = llm_instance
        print("Query Optimizer initialized.")

    def construct_optimization_prompt(self, sql_query: str, db_dialect: str) -> str:
        prompt = f"""
        You are an expert database administrator specializing in SQL performance tuning for the '{db_dialect}' dialect.
        Your task is to analyze and rewrite the following SQL query to be more efficient.

        --- ORIGINAL SQL QUERY ---
        {sql_query}

        --- INSTRUCTIONS ---
        Rewrite the query to be more performant. Apply standard optimization techniques such as replacing 'SELECT *', ensuring JOINs are on indexed columns, using EXISTS where appropriate, and simplifying logic with CTEs if needed.
        Provide your response as a single, well-formatted JSON object with two keys: "optimized_sql" and "explanation".

        --- RESPONSE (JSON ONLY) ---
        """
        return prompt.strip()

    def optimize_query(self, sql_query: str, db_dialect: str):
        optimization_prompt = self.construct_optimization_prompt(sql_query, db_dialect)
        
        # This is where you would call your LLM's general invocation method.
        # This assumes your OllamaLLM class has a method to handle raw prompts.
        # response_json_str = self.llm.invoke(optimization_prompt)

        # For demonstration, we'll use a placeholder response.
        # You would replace this with the actual parsed JSON from your LLM.
        response_json_str = json.dumps({
            "optimized_sql": f"SELECT\n    -- This is the optimized version for {db_dialect}\n    id, name\nFROM\n    users\nWHERE\n    id = 1;",
            "explanation": "Replaced 'SELECT *' with specific columns to reduce I/O. Added formatting for readability."
        })
        
        parsed_response = json.loads(response_json_str)
        
        return {
            "success": True,
            "optimized_query": parsed_response.get("optimized_sql"),
            "explanation": parsed_response.get("explanation"),
        }
