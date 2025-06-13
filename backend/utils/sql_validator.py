"""
SQL Query Validator and Cleaner
Ensures generated queries are executable and safe
"""

import re
import logging
from typing import List, Dict, Any, Tuple, Optional
import sqlparse
from sqlparse import sql, tokens

logger = logging.getLogger(__name__)

class SQLValidator:
    """Validates and cleans SQL queries for execution"""
    
    def __init__(self):
        self.allowed_statement_types = {'SELECT'}
        self.dangerous_keywords = {
            'DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE', 
            'TRUNCATE', 'REPLACE', 'EXEC', 'EXECUTE', 'CALL'
        }
    
    def validate_and_clean_queries(self, queries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Validate and clean a list of queries, returning only executable SELECT queries
        """
        validated_queries = []
        
        for query_info in queries:
            try:
                cleaned_query = self.clean_and_validate_query(query_info['sql'])
                if cleaned_query:
                    validated_queries.append({
                        **query_info,
                        'sql': cleaned_query,
                        'validation_status': 'valid',
                        'validation_notes': 'Query cleaned and validated successfully'
                    })
                else:
                    logger.warning(f"Query failed validation: {query_info.get('label', 'Unknown')}")
            except Exception as e:
                logger.error(f"Query validation error: {str(e)}")
                continue
        
        return validated_queries
    
    def clean_and_validate_query(self, query: str) -> Optional[str]:
        """
        Clean and validate a single SQL query
        Returns cleaned query if valid, None if invalid
        """
        if not query or not isinstance(query, str):
            return None
        
        # Step 1: Basic cleaning
        cleaned_query = self._basic_clean(query)
        if not cleaned_query:
            return None
        
        # Step 2: Parse SQL
        try:
            parsed = sqlparse.parse(cleaned_query)
            if not parsed:
                return None
        except Exception as e:
            logger.error(f"SQL parsing error: {str(e)}")
            return None
        
        # Step 3: Extract only SELECT statements
        select_statements = self._extract_select_statements(parsed)
        if not select_statements:
            return None
        
        # Step 4: Validate each SELECT statement
        validated_statements = []
        for statement in select_statements:
            if self._validate_select_statement(statement):
                cleaned_stmt = self._clean_statement(statement)
                if cleaned_stmt:
                    validated_statements.append(cleaned_stmt)
        
        if not validated_statements:
            return None
        
        # Step 5: Join statements and final validation
        final_query = ';\n'.join(validated_statements)
        
        # Step 6: Final safety check
        if self._final_safety_check(final_query):
            return final_query
        
        return None
    
    def _basic_clean(self, query: str) -> str:
        """Basic cleaning of the query string"""
        # Remove common non-SQL prefixes/suffixes from LLM responses
        query = re.sub(r'^```sql\s*', '', query, flags=re.IGNORECASE)
        query = re.sub(r'^```\s*', '', query)
        query = re.sub(r'```\s*$', '', query)
        
        # Remove markdown formatting
        query = re.sub(r'\*\*(.*?)\*\*', r'\1', query)  # Bold
        query = re.sub(r'\*(.*?)\*', r'\1', query)      # Italic
        
        # Remove explanatory text patterns
        query = re.sub(r'^(Here\'s|Here is|This query|The query).*?:\s*', '', query, flags=re.IGNORECASE)
        query = re.sub(r'^(Query \d+:?)\s*', '', query, flags=re.IGNORECASE | re.MULTILINE)
        
        # Clean up whitespace
        query = re.sub(r'\s+', ' ', query)
        query = query.strip()
        
        return query
    
    def _extract_select_statements(self, parsed_queries: List) -> List[str]:
        """Extract only SELECT statements from parsed SQL"""
        select_statements = []
        
        for parsed in parsed_queries:
            # Get all statements
            statements = [stmt for stmt in parsed.flatten() if stmt.ttype is None]
            
            for stmt in statements:
                stmt_str = str(stmt).strip()
                if stmt_str and self._is_select_statement(stmt_str):
                    select_statements.append(stmt_str)
        
        return select_statements
    
    def _is_select_statement(self, statement: str) -> bool:
        """Check if statement is a SELECT statement"""
        # Remove comments and normalize
        statement = re.sub(r'--.*?$', '', statement, flags=re.MULTILINE)
        statement = re.sub(r'/\*.*?\*/', '', statement, flags=re.DOTALL)
        statement = statement.strip().upper()
        
        # Must start with SELECT
        if not statement.startswith('SELECT'):
            return False
        
        # Must not contain dangerous keywords
        for keyword in self.dangerous_keywords:
            if keyword in statement:
                return False
        
        return True
    
    def _validate_select_statement(self, statement: str) -> bool:
        """Validate a SELECT statement for basic syntax correctness"""
        try:
            # Parse the statement
            parsed = sqlparse.parse(statement)[0]
            
            # Check for required SELECT structure
            has_select = False
            has_from = False
            
            for token in parsed.flatten():
                if token.ttype is tokens.Keyword:
                    if token.value.upper() == 'SELECT':
                        has_select = True
                    elif token.value.upper() == 'FROM':
                        has_from = True
            
            # A valid SELECT must have SELECT keyword and usually FROM
            # (Some SELECTs without FROM are valid like SELECT 1, but we prefer FROM for our use case)
            return has_select and has_from
            
        except Exception:
            return False
    
    def _clean_statement(self, statement: str) -> str:
        """Clean and format a valid SELECT statement"""
        try:
            # Parse and reformat
            parsed = sqlparse.parse(statement)[0]
            
            # Format the statement
            formatted = sqlparse.format(
                str(parsed),
                reindent=True,
                keyword_case='upper',
                identifier_case='lower',
                strip_comments=True,
                strip_whitespace=True
            )
            
            # Remove trailing semicolon if present (we'll add them back later)
            formatted = formatted.rstrip(';').strip()
            
            return formatted
            
        except Exception:
            # If formatting fails, return the original cleaned statement
            return statement.rstrip(';').strip()
    
    def _final_safety_check(self, query: str) -> bool:
        """Final safety check before returning the query"""
        query_upper = query.upper()
        
        # Must contain SELECT
        if 'SELECT' not in query_upper:
            return False
        
        # Must not contain dangerous keywords
        for keyword in self.dangerous_keywords:
            if keyword in query_upper:
                return False
        
        # Must not be empty
        if not query.strip():
            return False
        
        # Basic syntax check - must have balanced parentheses
        if query.count('(') != query.count(')'):
            return False
        
        return True
    
    def test_query_execution(self, query: str, db_manager) -> Tuple[bool, str]:
        """
        Test if a query can be executed (dry run)
        Returns (success, error_message)
        """
        try:
            # Use EXPLAIN to test the query without executing it
            if db_manager.db_type == 'sqlite':
                test_query = f"EXPLAIN QUERY PLAN {query}"
            elif db_manager.db_type in ['mysql', 'postgresql']:
                test_query = f"EXPLAIN {query}"
            else:
                # For other databases, try a LIMIT 0 approach
                test_query = f"SELECT * FROM ({query}) AS test_query LIMIT 0"
            
            result = db_manager.execute_query(test_query)
            return result['success'], result.get('error', '')
            
        except Exception as e:
            return False, str(e)

# Singleton instance
sql_validator = SQLValidator()
