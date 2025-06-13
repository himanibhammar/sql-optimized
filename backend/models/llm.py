import requests
import json
import os
from typing import Dict, List, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OllamaLLM:
    """Manages Ollama LLM interactions"""
    
    def __init__(self):
        self.base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.query_generation_model = os.getenv('QUERY_GENERATION_MODEL', 'codellama:7b')
        self.query_optimization_model = os.getenv('QUERY_OPTIMIZATION_MODEL', 'sqlcoder:latest')
        self.timeout = int(os.getenv('OLLAMA_TIMEOUT', '180'))  # Default 3 minutes
    
    def generate_sql_query(self, natural_language: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SQL query from natural language using Code Llama"""
        try:
            # Prepare schema context
            schema_context = self._format_schema_for_prompt(schema)
            
            prompt = f"""You are an expert SQL query generator. Convert the following natural language question into a SQL query.

Database Schema:
{schema_context}

Natural Language Question: {natural_language}

Instructions:
1. Generate ONLY SELECT statements - no CREATE, INSERT, UPDATE, DELETE statements
2. Use proper SQL syntax for the database type: {schema.get('database_type', 'generic')}
3. Include appropriate JOINs if multiple tables are needed
4. Use proper column names and table names from the schema
5. Add appropriate WHERE clauses, ORDER BY, GROUP BY as needed
6. Generate clean, executable SQL without explanations

Generate 3 different SQL query variations with different approaches:

Query 1 (Simple approach):
Query 2 (Optimized approach):
Query 3 (Alternative approach):

Format each query on a separate line starting with "Query N:"
"""

            response = self._call_ollama(self.query_generation_model, prompt)
            
            if response['success']:
                queries = self._parse_multiple_queries(response['content'])
                return {
                    'success': True,
                    'queries': queries,
                    'model_used': self.query_generation_model
                }
            else:
                return response
                
        except Exception as e:
            logger.error(f"SQL generation error: {str(e)}")
            return {
                'success': False,
                'error': f'Failed to generate SQL query: {str(e)}'
            }
    
    def optimize_query(self, query: str, schema: Dict[str, Any], performance_context: str = "") -> Dict[str, Any]:
        """Optimize SQL query using SQL Coder"""
        try:
            schema_context = self._format_schema_for_prompt(schema)
            
            prompt = f"""You are an expert SQL query optimizer. Optimize the following SQL query for better performance.

Database Schema:
{schema_context}

Current Query:
{query}

Performance Context:
{performance_context}

Database Type: {schema.get('database_type', 'generic')}

Instructions:
1. Generate ONLY a clean SELECT statement - no CREATE INDEX or other statements
2. Analyze the query for performance bottlenecks
3. Suggest optimizations such as:
   - Better WHERE clause ordering
   - JOIN optimization
   - Subquery to JOIN conversion
   - Query restructuring
4. Provide the optimized query without explanations

Provide your response in this format:
OPTIMIZED_QUERY:
[optimized SQL query here]

OPTIMIZATION_EXPLANATION:
[brief explanation of changes made]

PERFORMANCE_IMPACT:
[expected performance improvements]
"""

            response = self._call_ollama(self.query_optimization_model, prompt)
            
            if response['success']:
                optimization_result = self._parse_optimization_response(response['content'])
                return {
                    'success': True,
                    'optimized_query': optimization_result['query'],
                    'explanation': optimization_result['explanation'],
                    'performance_impact': optimization_result['performance_impact'],
                    'model_used': self.query_optimization_model
                }
            else:
                return response
                
        except Exception as e:
            logger.error(f"Query optimization error: {str(e)}")
            return {
                'success': False,
                'error': f'Failed to optimize query: {str(e)}'
            }
    
    def _format_schema_for_prompt(self, schema: Dict[str, Any]) -> str:
        """Format schema information for LLM prompt"""
        if not schema or 'tables' not in schema:
            return "No schema information available"
        
        schema_text = []
        for table_name, table_info in schema['tables'].items():
            schema_text.append(f"Table: {table_name}")
            
            # Add columns
            for column in table_info.get('columns', []):
                nullable = "NULL" if column['nullable'] else "NOT NULL"
                pk_text = " PRIMARY KEY" if column.get('primary_key') else ""
                schema_text.append(f"  - {column['name']}: {column['type']} {nullable}{pk_text}")
            
            # Add foreign keys
            for fk in table_info.get('foreign_keys', []):
                schema_text.append(f"  - Foreign Key: {fk['column']} -> {fk['referenced_table']}.{fk['referenced_column']}")
            
            # Add indexes
            for idx in table_info.get('indexes', []):
                unique_text = "UNIQUE " if idx['unique'] else ""
                schema_text.append(f"  - {unique_text}Index: {idx['name']} on ({', '.join(idx['columns'])})")
            
            schema_text.append("")  # Empty line between tables
        
        return "\n".join(schema_text)
    
    def _call_ollama(self, model: str, prompt: str) -> Dict[str, Any]:
        """Make API call to Ollama"""
        try:
            url = f"{self.base_url}/api/generate"
            
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,  # Low temperature for more deterministic code generation
                    "top_p": 0.9,
                    "num_predict": 1000
                }
            }
            
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            
            return {
                'success': True,
                'content': result.get('response', ''),
                'model': model
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama API error: {str(e)}")
            return {
                'success': False,
                'error': f'Ollama API call failed: {str(e)}'
            }
        except Exception as e:
            logger.error(f"Unexpected error in Ollama call: {str(e)}")
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }
    
    def _parse_multiple_queries(self, content: str) -> List[Dict[str, Any]]:
        """Parse multiple queries from LLM response"""
        queries = []
        lines = content.split('\n')
        current_query = []
        current_label = ""
        
        for line in lines:
            line = line.strip()
            if line.startswith('Query'):
                if current_query and current_label:
                    query_text = '\n'.join(current_query).strip()
                    if query_text:
                        # Clean the query text
                        cleaned_query = self._clean_query_text(query_text)
                        if cleaned_query:
                            queries.append({
                                'label': current_label,
                                'sql': cleaned_query,
                                'approach': self._extract_approach_from_label(current_label)
                            })
                
                current_label = line
                current_query = []
            elif line and not line.startswith('Query'):
                current_query.append(line)
        
        # Add the last query
        if current_query and current_label:
            query_text = '\n'.join(current_query).strip()
            if query_text:
                cleaned_query = self._clean_query_text(query_text)
                if cleaned_query:
                    queries.append({
                        'label': current_label,
                        'sql': cleaned_query,
                        'approach': self._extract_approach_from_label(current_label)
                    })
        
        # If no labeled queries found, try to extract any SQL-looking content
        if not queries:
            # Simple fallback: look for SQL keywords
            sql_lines = []
            for line in lines:
                if any(keyword in line.upper() for keyword in ['SELECT', 'FROM', 'WHERE', 'JOIN', 'GROUP BY', 'ORDER BY']):
                    sql_lines.append(line)
            
            if sql_lines:
                query_text = '\n'.join(sql_lines)
                cleaned_query = self._clean_query_text(query_text)
                if cleaned_query:
                    queries.append({
                        'label': 'Generated Query',
                        'sql': cleaned_query,
                        'approach': 'basic'
                    })
        
        return queries
    
    def _clean_query_text(self, query_text: str) -> str:
        """Clean query text by removing non-SQL content"""
        # Remove markdown code blocks
        query_text = query_text.replace('```sql', '').replace('```', '')
        
        # Split into lines and filter
        lines = query_text.split('\n')
        sql_lines = []
        
        for line in lines:
            line = line.strip()
            # Skip empty lines and explanatory text
            if not line:
                continue
            # Skip lines that look like explanations
            if line.lower().startswith(('this query', 'the query', 'here', 'explanation')):
                continue
            # Only keep lines that look like SQL
            if any(keyword in line.upper() for keyword in [
                'SELECT', 'FROM', 'WHERE', 'JOIN', 'GROUP BY', 'ORDER BY', 
                'HAVING', 'UNION', 'LIMIT', 'OFFSET', 'AS', 'AND', 'OR'
            ]) or line.endswith(';') or line.endswith(','):
                sql_lines.append(line)
        
        # Join the SQL lines
        cleaned_query = '\n'.join(sql_lines).strip()
        
        # Remove trailing semicolon if present (we'll add it back in the executor)
        cleaned_query = cleaned_query.rstrip(';').strip()
        
        return cleaned_query if cleaned_query else query_text.strip()
    
    def _extract_approach_from_label(self, label: str) -> str:
        """Extract approach type from query label"""
        label_lower = label.lower()
        if 'simple' in label_lower:
            return 'simple'
        elif 'optimized' in label_lower or 'index' in label_lower:
            return 'optimized'
        elif 'alternative' in label_lower:
            return 'alternative'
        else:
            return 'basic'
    
    def _parse_optimization_response(self, content: str) -> Dict[str, str]:
        """Parse optimization response from LLM"""
        result = {
            'query': '',
            'explanation': '',
            'performance_impact': ''
        }
        
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            if line.startswith('OPTIMIZED_QUERY:'):
                if current_section and current_content:
                    result[current_section] = '\n'.join(current_content).strip()
                current_section = 'query'
                current_content = []
            elif line.startswith('OPTIMIZATION_EXPLANATION:'):
                if current_section and current_content:
                    result[current_section] = '\n'.join(current_content).strip()
                current_section = 'explanation'
                current_content = []
            elif line.startswith('PERFORMANCE_IMPACT:'):
                if current_section and current_content:
                    result[current_section] = '\n'.join(current_content).strip()
                current_section = 'performance_impact'
                current_content = []
            elif line and current_section:
                current_content.append(line)
        
        # Add the last section
        if current_section and current_content:
            result[current_section] = '\n'.join(current_content).strip()
        
        # Clean the optimized query
        if result['query']:
            result['query'] = self._clean_query_text(result['query'])
        
        return result
    
    def check_model_availability(self) -> Dict[str, Any]:
        """Check if required models are available"""
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=30)  # Shorter timeout for status check
            response.raise_for_status()
            
            available_models = [model['name'] for model in response.json().get('models', [])]
            
            return {
                'success': True,
                'available_models': available_models,
                'query_generation_model_available': self.query_generation_model in available_models,
                'query_optimization_model_available': self.query_optimization_model in available_models
            }
            
        except Exception as e:
            logger.error(f"Model availability check error: {str(e)}")
            return {
                'success': False,
                'error': f'Failed to check model availability: {str(e)}'
            }