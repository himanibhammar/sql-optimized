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
        Analyzes a query and returns a comprehensive performance score and suggestions.
        """
        try:
            plan_data = self.get_query_plan(sql_query)

            if "error" in plan_data:
                return {
                    "performance_score": 25,
                    "estimated_cost": {"estimated_cost": 1000},
                    "complexity_factors": {"overall_complexity": 50},
                    "resource_usage": {"cpu_usage": 80, "memory_usage": 70, "io_usage": 90},
                    "suggestions": [plan_data["error"]],
                    "status": "error"
                }
            
            # --- Advanced Analysis for JSON plans (Postgres/MySQL) ---
            if "Plan" in plan_data:
                plan = plan_data["Plan"]
                cost = plan.get("Total Cost", 1000)
                
                # Calculate performance score (0-100)
                base_score = max(0, min(100, 100 - (cost / 50)))
                
                # Analyze query complexity
                complexity_score = self._analyze_complexity(plan)
                
                # Check for performance issues
                issues = self._identify_performance_issues(plan)
                
                # Calculate final score with modifiers
                final_score = self._apply_score_modifiers(base_score, issues)
                
                return {
                    "performance_score": round(final_score, 1),
                    "estimated_cost": {"estimated_cost": cost},
                    "complexity_factors": {"overall_complexity": complexity_score},
                    "resource_usage": self._estimate_resource_usage(plan),
                    "suggestions": self._generate_suggestions(issues),
                    "status": "success"
                }
                
            # --- Basic Analysis for text-based plans (SQLite) ---
            if "plan_text" in plan_data:
                plan_text = plan_data["plan_text"].upper()
                
                # Basic scoring based on scan types
                if "SCAN" in plan_text and "INDEX" not in plan_text:
                    score = 30
                    suggestions = ["A full table scan is being used. Consider adding indexes on queried columns."]
                elif "INDEX" in plan_text:
                    score = 80
                    suggestions = ["Query is using indexes efficiently."]
                else:
                    score = 60
                    suggestions = ["Query plan analysis completed."]
                
                return {
                    "performance_score": score,
                    "estimated_cost": {"estimated_cost": 500},
                    "complexity_factors": {"overall_complexity": 40},
                    "resource_usage": {"cpu_usage": 50, "memory_usage": 40, "io_usage": 60},
                    "suggestions": suggestions,
                    "status": "success"
                }

            return {
                "performance_score": 25,
                "estimated_cost": {"estimated_cost": 1000},
                "complexity_factors": {"overall_complexity": 50},
                "resource_usage": {"cpu_usage": 80, "memory_usage": 70, "io_usage": 90},
                "suggestions": ["Could not parse the query plan."],
                "status": "error"
            }
            
        except Exception as e:
            return {
                "performance_score": 25,
                "estimated_cost": {"estimated_cost": 1000},
                "complexity_factors": {"overall_complexity": 50},
                "resource_usage": {"cpu_usage": 80, "memory_usage": 70, "io_usage": 90},
                "suggestions": [f"Analysis error: {str(e)}"],
                "status": "error"
            }
    
    def _analyze_complexity(self, plan: dict) -> int:
        """Analyze query complexity from execution plan."""
        complexity = 0
        
        # Count joins
        if "Join" in str(plan):
            complexity += 20
        
        # Count subqueries
        if "SubPlan" in str(plan):
            complexity += 15
        
        # Check for aggregations
        if "Aggregate" in str(plan):
            complexity += 10
        
        # Check for sorting
        if "Sort" in str(plan):
            complexity += 5
        
        return min(100, complexity)
    
    def _identify_performance_issues(self, plan: dict) -> list:
        """Identify performance issues from execution plan."""
        issues = []
        plan_str = str(plan)
        
        if "Seq Scan" in plan_str:
            issues.append("sequential_scan")
        if "Nested Loop" in plan_str:
            issues.append("nested_loop")
        if "Hash Join" in plan_str:
            issues.append("hash_join")
        if "Sort" in plan_str:
            issues.append("sorting")
        
        return issues
    
    def _apply_score_modifiers(self, base_score: float, issues: list) -> float:
        """Apply score modifiers based on identified issues."""
        score = base_score
        
        for issue in issues:
            if issue == "sequential_scan":
                score -= 20
            elif issue == "nested_loop":
                score -= 10
            elif issue == "hash_join":
                score -= 5
            elif issue == "sorting":
                score -= 5
        
        return max(0, min(100, score))
    
    def _estimate_resource_usage(self, plan: dict) -> dict:
        """Estimate resource usage based on execution plan."""
        plan_str = str(plan)
        
        cpu_usage = 50
        memory_usage = 40
        io_usage = 50
        
        if "Seq Scan" in plan_str:
            io_usage += 30
        if "Hash Join" in plan_str:
            memory_usage += 20
        if "Sort" in plan_str:
            memory_usage += 15
            cpu_usage += 10
        
        return {
            "cpu_usage": min(100, cpu_usage),
            "memory_usage": min(100, memory_usage),
            "io_usage": min(100, io_usage)
        }
    
    def _generate_suggestions(self, issues: list) -> list:
        """Generate performance suggestions based on identified issues."""
        suggestions = []
        
        if "sequential_scan" in issues:
            suggestions.append("Consider adding indexes on frequently queried columns to avoid sequential scans.")
        if "nested_loop" in issues:
            suggestions.append("Nested loop joins may be inefficient for large datasets. Consider optimizing join conditions.")
        if "hash_join" in issues:
            suggestions.append("Hash joins use more memory but can be efficient for large datasets.")
        if "sorting" in issues:
            suggestions.append("Sorting operations can be expensive. Consider using indexes on ORDER BY columns.")
        
        if not suggestions:
            suggestions.append("Query appears to be well-optimized.")
        
        return suggestions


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
