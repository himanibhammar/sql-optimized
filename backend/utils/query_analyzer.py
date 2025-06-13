import re
import sqlparse
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class QueryAnalyzer:
    """Analyzes SQL queries for complexity, patterns, and potential issues"""
    
    def __init__(self):
        self.db_patterns = {
            'mysql': {
                'functions': ['CONCAT', 'SUBSTRING', 'LENGTH', 'UPPER', 'LOWER', 'NOW()', 'DATE_FORMAT'],
                'keywords': ['LIMIT', 'OFFSET', 'AUTO_INCREMENT', 'UNSIGNED']
            },
            'postgresql': {
                'functions': ['CONCAT', 'SUBSTRING', 'LENGTH', 'UPPER', 'LOWER', 'NOW()', 'TO_CHAR'],
                'keywords': ['LIMIT', 'OFFSET', 'SERIAL', 'BIGSERIAL']
            },
            'sqlite': {
                'functions': ['SUBSTR', 'LENGTH', 'UPPER', 'LOWER', 'DATETIME', 'STRFTIME'],
                'keywords': ['LIMIT', 'OFFSET', 'AUTOINCREMENT']
            }
        }
    
    def analyze_query(self, query: str, schema: Dict[str, Any], db_type: str) -> Dict[str, Any]:
        """Comprehensive query analysis"""
        try:
            # Parse the query
            parsed = sqlparse.parse(query)[0]
            
            analysis = {
                'complexity_score': self._calculate_complexity(parsed),
                'query_type': self._identify_query_type(parsed),
                'tables_used': self._extract_tables(parsed, schema),
                'joins': self._analyze_joins(parsed),
                'where_conditions': self._analyze_where_conditions(parsed),
                'aggregations': self._find_aggregations(parsed),
                'subqueries': self._find_subqueries(parsed),
                'potential_issues': self._identify_potential_issues(parsed, schema, db_type),
                'index_recommendations': self._suggest_indexes(parsed, schema),
                'performance_warnings': self._generate_performance_warnings(parsed, schema)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Query analysis error: {str(e)}")
            return {
                'error': f'Failed to analyze query: {str(e)}',
                'complexity_score': 0,
                'query_type': 'unknown'
            }
    
    def _calculate_complexity(self, parsed_query) -> int:
        """Calculate query complexity score (0-100)"""
        complexity = 0
        query_str = str(parsed_query).upper()
        
        # Base complexity for different query types
        if 'SELECT' in query_str:
            complexity += 10
        if 'INSERT' in query_str:
            complexity += 15
        if 'UPDATE' in query_str:
            complexity += 20
        if 'DELETE' in query_str:
            complexity += 25
        
        # Add complexity for joins
        join_count = len(re.findall(r'\bJOIN\b', query_str))
        complexity += join_count * 15
        
        # Add complexity for subqueries
        subquery_count = query_str.count('(SELECT')
        complexity += subquery_count * 20
        
        # Add complexity for aggregations
        agg_functions = ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'GROUP BY']
        for func in agg_functions:
            if func in query_str:
                complexity += 10
        
        # Add complexity for window functions
        if 'OVER' in query_str:
            complexity += 25
        
        # Add complexity for CTEs
        if 'WITH' in query_str:
            complexity += 20
        
        return min(complexity, 100)
    
    def _identify_query_type(self, parsed_query) -> str:
        """Identify the type of SQL query"""
        query_str = str(parsed_query).upper().strip()
        
        if query_str.startswith('SELECT'):
            return 'SELECT'
        elif query_str.startswith('INSERT'):
            return 'INSERT'
        elif query_str.startswith('UPDATE'):
            return 'UPDATE'
        elif query_str.startswith('DELETE'):
            return 'DELETE'
        elif query_str.startswith('CREATE'):
            return 'CREATE'
        elif query_str.startswith('DROP'):
            return 'DROP'
        elif query_str.startswith('ALTER'):
            return 'ALTER'
        else:
            return 'UNKNOWN'
    
    def _extract_tables(self, parsed_query, schema: Dict[str, Any]) -> List[str]:
        """Extract table names used in the query"""
        query_str = str(parsed_query).upper()
        tables_in_schema = list(schema.get('tables', {}).keys())
        
        used_tables = []
        for table in tables_in_schema:
            if table.upper() in query_str:
                used_tables.append(table)
        
        return used_tables
    
    def _analyze_joins(self, parsed_query) -> Dict[str, Any]:
        """Analyze JOIN operations in the query"""
        query_str = str(parsed_query).upper()
        
        join_types = {
            'INNER JOIN': len(re.findall(r'\bINNER\s+JOIN\b', query_str)),
            'LEFT JOIN': len(re.findall(r'\bLEFT\s+JOIN\b', query_str)),
            'RIGHT JOIN': len(re.findall(r'\bRIGHT\s+JOIN\b', query_str)),
            'FULL JOIN': len(re.findall(r'\bFULL\s+JOIN\b', query_str)),
            'CROSS JOIN': len(re.findall(r'\bCROSS\s+JOIN\b', query_str))
        }
        
        total_joins = sum(join_types.values())
        
        return {
            'total_joins': total_joins,
            'join_types': {k: v for k, v in join_types.items() if v > 0},
            'has_complex_joins': total_joins > 3
        }
    
    def _analyze_where_conditions(self, parsed_query) -> Dict[str, Any]:
        """Analyze WHERE clause conditions"""
        query_str = str(parsed_query).upper()
        
        # Count different types of conditions
        conditions = {
            'equality': len(re.findall(r'=\s*[\'"]?\w+[\'"]?', query_str)),
            'range': len(re.findall(r'\bBETWEEN\b', query_str)),
            'in_clause': len(re.findall(r'\bIN\s*\(', query_str)),
            'like_patterns': len(re.findall(r'\bLIKE\b', query_str)),
            'null_checks': len(re.findall(r'\bIS\s+(NOT\s+)?NULL\b', query_str)),
            'exists': len(re.findall(r'\bEXISTS\b', query_str))
        }
        
        # Check for potential performance issues
        has_or_conditions = 'OR' in query_str
        has_function_in_where = any(func in query_str for func in ['UPPER(', 'LOWER(', 'SUBSTRING('])
        
        return {
            'condition_types': conditions,
            'total_conditions': sum(conditions.values()),
            'has_or_conditions': has_or_conditions,
            'has_function_in_where': has_function_in_where
        }
    
    def _find_aggregations(self, parsed_query) -> List[str]:
        """Find aggregation functions used in the query"""
        query_str = str(parsed_query).upper()
        
        agg_functions = ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'GROUP_CONCAT', 'STRING_AGG']
        found_aggregations = []
        
        for func in agg_functions:
            if f'{func}(' in query_str:
                found_aggregations.append(func)
        
        return found_aggregations
    
    def _find_subqueries(self, parsed_query) -> Dict[str, Any]:
        """Analyze subqueries in the query"""
        query_str = str(parsed_query)
        
        # Count subqueries
        subquery_count = query_str.upper().count('(SELECT')
        
        # Identify subquery types
        has_correlated = 'EXISTS' in query_str.upper()
        has_scalar = bool(re.search(r'=\s*\(\s*SELECT', query_str, re.IGNORECASE))
        
        return {
            'count': subquery_count,
            'has_correlated': has_correlated,
            'has_scalar': has_scalar,
            'complexity': 'high' if subquery_count > 2 else 'medium' if subquery_count > 0 else 'low'
        }
    
    def _identify_potential_issues(self, parsed_query, schema: Dict[str, Any], db_type: str) -> List[str]:
        """Identify potential performance and correctness issues"""
        issues = []
        query_str = str(parsed_query).upper()
        
        # Missing WHERE clause in UPDATE/DELETE
        if ('UPDATE' in query_str or 'DELETE' in query_str) and 'WHERE' not in query_str:
            issues.append("Missing WHERE clause in UPDATE/DELETE - could affect all rows")
        
        # SELECT * usage
        if 'SELECT *' in query_str:
            issues.append("Using SELECT * - consider specifying only needed columns")
        
        # Cartesian product (missing JOIN condition)
        if query_str.count('FROM') > 0 and ',' in query_str and 'JOIN' not in query_str:
            issues.append("Potential cartesian product - consider using explicit JOINs")
        
        # Functions in WHERE clause
        if any(func in query_str for func in ['UPPER(', 'LOWER(', 'SUBSTRING(']):
            issues.append("Functions in WHERE clause may prevent index usage")
        
        # LIKE with leading wildcard
        if re.search(r"LIKE\s+['\"]%", query_str):
            issues.append("LIKE with leading wildcard prevents index usage")
        
        # Multiple OR conditions
        if query_str.count(' OR ') > 3:
            issues.append("Multiple OR conditions may be inefficient - consider UNION")
        
        # Large IN clause
        in_matches = re.findall(r'IN\s*\(([^)]+)\)', query_str)
        for match in in_matches:
            if match.count(',') > 10:
                issues.append("Large IN clause may be inefficient")
        
        return issues
    
    def _suggest_indexes(self, parsed_query, schema: Dict[str, Any]) -> List[str]:
        """Suggest indexes based on query pattern"""
        suggestions = []
        query_str = str(parsed_query).upper()
        
        # Extract WHERE clause conditions for index suggestions
        where_match = re.search(r'WHERE\s+(.+?)(?:\s+GROUP\s+BY|\s+ORDER\s+BY|\s+LIMIT|$)', query_str, re.IGNORECASE)
        if where_match:
            where_clause = where_match.group(1)
            
            # Look for equality conditions
            eq_conditions = re.findall(r'(\w+)\s*=', where_clause)
            for column in eq_conditions:
                suggestions.append(f"Consider index on {column.lower()} for equality search")
        
        # Extract ORDER BY clause
        order_match = re.search(r'ORDER\s+BY\s+([^;]+)', query_str, re.IGNORECASE)
        if order_match:
            order_clause = order_match.group(1)
            columns = re.findall(r'(\w+)', order_clause)
            for column in columns:
                suggestions.append(f"Consider index on {column.lower()} for sorting")
        
        # JOIN conditions
        join_matches = re.findall(r'JOIN\s+\w+\s+ON\s+(\w+)\s*=\s*(\w+)', query_str)
        for match in join_matches:
            suggestions.append(f"Consider indexes on {match[0].lower()} and {match[1].lower()} for JOIN")
        
        return suggestions
    
    def _generate_performance_warnings(self, parsed_query, schema: Dict[str, Any]) -> List[str]:
        """Generate performance-related warnings"""
        warnings = []
        query_str = str(parsed_query).upper()
        
        # Complex subqueries
        if query_str.count('(SELECT') > 2:
            warnings.append("Multiple subqueries may impact performance - consider JOINs or CTEs")
        
        # Missing LIMIT in large result sets
        if 'SELECT' in query_str and 'LIMIT' not in query_str and 'TOP' not in query_str:
            warnings.append("Consider adding LIMIT clause to prevent large result sets")
        
        # Inefficient DISTINCT usage
        if 'DISTINCT' in query_str and 'ORDER BY' in query_str:
            warnings.append("DISTINCT with ORDER BY may require temporary sorting")
        
        # Nested aggregations
        if query_str.count('COUNT') > 1 or query_str.count('SUM') > 1:
            warnings.append("Multiple aggregations may require multiple table scans")
        
        return warnings
    
    def validate_syntax(self, query: str, db_type: str) -> Dict[str, Any]:
        """Basic SQL syntax validation"""
        try:
            # Parse the query
            parsed = sqlparse.parse(query)
            
            if not parsed:
                return {
                    'valid': False,
                    'errors': ['Empty or invalid SQL query']
                }
            
            errors = []
            warnings = []
            
            # Check for basic syntax issues
            query_upper = query.upper()
            
            # Check for unmatched parentheses
            if query.count('(') != query.count(')'):
                errors.append('Unmatched parentheses')
            
            # Check for unmatched quotes
            single_quotes = query.count("'") - query.count("\\'")
            double_quotes = query.count('"') - query.count('\\"')
            
            if single_quotes % 2 != 0:
                errors.append('Unmatched single quotes')
            if double_quotes % 2 != 0:
                errors.append('Unmatched double quotes')
            
            # Check for SQL injection patterns
            dangerous_patterns = ['--', '/*', '*/', 'UNION', 'DROP', 'ALTER', 'CREATE', 'INSERT', 'UPDATE', 'DELETE']
            if any(pattern in query_upper for pattern in dangerous_patterns):
                warnings.append('Query contains potentially dangerous SQL patterns')
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f'Syntax validation error: {str(e)}']
            }
