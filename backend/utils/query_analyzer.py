import re
from sql_metadata.parser import Parser

class QueryAnalyzer:
    def analyze_query_structure(self, sql: str) -> dict:
        """
        Performs static analysis on an SQL query string to extract its components.
        This version correctly extracts join information.
        """
        try:
            parser = Parser(sql)
        except Exception as e:
            return {"error": f"Failed to parse SQL query: {e}"}

        # --- FIX: Extract Joins by analyzing the query text ---
        # The sql-metadata library does not have a direct .joins attribute.
        # We can find them by looking for "JOIN" keywords in the query.
        sql_upper = sql.upper()
        join_count = re.findall(r'\b(JOIN|INNER JOIN|LEFT JOIN|RIGHT JOIN|FULL OUTER JOIN)\b', sql_upper)
        aggregation_count = re.findall(r'\b(COUNT|SUM|AVG|MIN|MAX)\s*\(', sql_upper)
        # Determine the overall query typ
        query_type = "UNKNOWN"
        if sql_upper.strip().startswith("SELECT"):
            query_type = "SELECT"
        elif sql_upper.strip().startswith("INSERT"):
            query_type = "INSERT"
        elif sql_upper.strip().startswith("UPDATE"):
            query_type = "UPDATE"
        elif sql_upper.strip().startswith("DELETE"):
            query_type = "DELETE"

        # Extract aggregations using a more robust regex
        # aggregations = re.findall(
        #     r'\b(COUNT|SUM|AVG|MIN|MAX|GROUP_CONCAT)\s*\(', 
        #     sql_upper
        # )
        
        clauses = {
            "group_by": "GROUP BY" in sql_upper,
            "order_by": "ORDER BY" in sql_upper,
            "limit": "LIMIT" in sql_upper,
            "where": "WHERE" in sql_upper,
        }

        return {
            "query_type": query_type,
            "tables_used": parser.tables,
            "columns_used": parser.columns,
            "joins": join_count,  # Use the list of found join keywords
            "aggregations": list(set(aggregation_count)),
            "clauses": clauses
        }

# Example Usage
if __name__ == '__main__':
    analyzer = QueryAnalyzer()
    
    test_sql = """
    SELECT 
        b.reciving_model_name,
        COUNT(DISTINCT a.deviceid) AS total_upgrades
    FROM 
        'bigdata-sa-data.ssm_411'.'sa_log_behavior_399' a
    LEFT JOIN 
        'bigdata-user'.sample.query_1_model b ON a.model_id = b.dvc_modl_id
    WHERE 
        a.country_code = 'IND' AND LOWER(b.dvc_gp_nm) LIKE '%s24%';
    """
    
    analysis_report = analyzer.analyze_query_structure(test_sql)
    
    import json
    print("--- Static Analysis Report ---")
    print(json.dumps(analysis_report, indent=2))
