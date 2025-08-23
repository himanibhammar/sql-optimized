from sqlalchemy import create_engine, text
import json

class PerformanceAnalyzer:
    def __init__(self, db_uri):
        """
        Initializes the analyzer with a database connection URI.
        
        Args:
            db_uri: The SQLAlchemy connection string (e.g., 
                    "postgresql://user:password@host/dbname",
                    "mysql+mysqlconnector://user:password@host/dbname",
                    "sqlite:///your_database.db")
        """
        try:
            self.engine = create_engine(db_uri)
            print("Performance Analyzer connected to the database.")
        except Exception as e:
            print(f"Error connecting to database: {e}")
            self.engine = None

    def get_query_plan(self, sql_query: str) -> dict:
        """
        Executes an EXPLAIN command and returns the structured query plan.
        
        Args:
            sql_query (str): The SQL query to analyze.
            
        Returns:
            dict: The query plan as a Python dictionary, or an error message.
        """
        if not self.engine:
            return {"error": "Database connection not established."}
            
        # Use a format that returns JSON for easy parsing (supported by Postgres and newer MySQL)
        # For SQLite and older MySQL, a text-based plan would be returned and require different parsing.
        explain_query = f"EXPLAIN (FORMAT JSON) {sql_query}"
        
        try:
            with self.engine.connect() as connection:
                # The result is often a list containing one tuple with one JSON string
                result = connection.execute(text(explain_query)).scalar_one()
                # The result might be a string that needs to be loaded as JSON
                if isinstance(result, str):
                    return json.loads(result)[0]
                # Or it might already be a dictionary
                return result
        except Exception as e:
            # Fallback for databases that don't support EXPLAIN JSON
            print(f"Could not execute EXPLAIN with JSON format, trying basic EXPLAIN. Error: {e}")
            try:
                with self.engine.connect() as connection:
                    result = connection.execute(text(f"EXPLAIN {sql_query}")).fetchall()
                    return {"plan_text": str(result)}
            except Exception as e2:
                 return {"error": f"Failed to get query plan: {e2}"}


    def analyze_performance(self, sql_query: str) -> dict:
        """
        Analyzes a query and returns a simple performance score and suggestions.
        """
        plan_data = self.get_query_plan(sql_query)

        if "error" in plan_data:
            return {"score": 0, "suggestions": [plan_data["error"]]}
        
        # --- Advanced Analysis for JSON plans (Postgres/MySQL) ---
        if "Plan" in plan_data:
            plan = plan_data["Plan"]
            # Score is inversely related to cost. Lower cost is better.
            # We use 1000 / cost for a simple scoring metric. This can be refined.
            cost = plan.get("Total Cost", 1000)
            score = max(0, 100 - (cost / 100)) # Simple score out of 100
            
            suggestions = []
            # Check for Sequential Scans, which can be inefficient on large tables
            if "Seq Scan" in str(plan):
                suggestions.append("Warning: A Sequential Scan was found. Consider adding an index to the table being scanned to improve performance.")
            if "Index Scan" in str(plan):
                suggestions.append("Good: An Index Scan is being used, which is generally efficient.")
            
            return {
                "score": round(score, 2),
                "total_cost": cost,
                "planning_time_ms": plan_data.get("Planning Time", 0),
                "suggestions": suggestions
            }
            
        # --- Basic Analysis for text-based plans (SQLite) ---
        if "plan_text" in plan_data:
             # Basic analysis: if 'SCAN' is present, it might be inefficient.
            if "SCAN" in plan_data["plan_text"]:
                return {"score": 50, "suggestions": ["A full table scan is being used. Ensure indexes are present on queried columns."]}
            else:
                 return {"score": 80, "suggestions": ["Query appears to be using indexes where possible."]}

        return {"score": 0, "suggestions": ["Could not parse the query plan."]}


# Example of how to use this in your application
if __name__ == '__main__':
    # Replace with your actual database URI
    # This example uses a temporary in-memory SQLite database
    DB_URI = "sqlite:///:memory:" 
    
    analyzer = PerformanceAnalyzer(db_uri=DB_URI)

    # Create a dummy table and data for testing
    with analyzer.engine.connect() as conn:
        conn.execute(text("CREATE TABLE users (id INTEGER, name TEXT)"))
        conn.execute(text("INSERT INTO users (id, name) VALUES (1, 'Alice'), (2, 'Bob')"))
        conn.commit()

    test_sql = "SELECT * FROM users WHERE id = 1"
    
    performance_report = analyzer.analyze_performance(test_sql)
    
    print("\n--- Performance Report ---")
    print(json.dumps(performance_report, indent=2))
