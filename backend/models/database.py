from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
# Import specific types if needed for type matching beyond str(column.type)
# from sqlalchemy.types import String, Text, Integer, DateTime, Date, JSON 
# from sqlalchemy.dialects.postgresql import JSONB as PG_JSONB # If you need to specifically reference PG's JSONB for isinstance checks

import sqlite3
import mysql.connector
import psycopg2
from typing import Dict, List, Any, Optional
import logging
import json # For JSON checking
import re # For regex-based date/json string detection (though not strictly used in current heuristics)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.engine = None
        self.connection = None
        self.db_type = None
        self.db_uri = None 
        
    def connect(self, db_config: Dict[str, Any]) -> Dict[str, Any]:
        """Connect to database with given configuration"""
        try:
            self.db_type = db_config.get('type')
            
            if self.db_type == 'sqlite':
                return self._connect_sqlite(db_config)
            elif self.db_type == 'mysql':
                return self._connect_mysql(db_config)
            elif self.db_type == 'postgresql':
                return self._connect_postgresql(db_config)
            else:
                return {
                    'success': False,
                    'error': f'Unsupported database type: {self.db_type}'
                }
                
        except Exception as e:
            logger.error(f"Database connection error: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    def get_db_uri(self):
        """Returns the stored database connection URI."""
        return self.db_uri
    
    def get_dialect(self):
        """Returns the database dialect."""
        return self.db_type
    
    def _connect_sqlite(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Connect to SQLite database"""
        db_path = config.get('path', 'database.db')
        
        try:
            conn = sqlite3.connect(db_path)
            conn.close()
            
            connection_string = f'sqlite:///{db_path}'
            self.db_uri = connection_string
            self.engine = create_engine(connection_string)
            self.connection = self.engine.connect()
            return {
                'success': True,
                'message': f'Connected to SQLite database: {db_path}',
                'db_type': 'sqlite'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'SQLite connection failed: {str(e)}'
            }
    
    def _connect_mysql(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Connect to MySQL database"""
        host = config.get('host', 'localhost')
        port = config.get('port', 3306)
        user = config.get('user')
        password = config.get('password')
        database = config.get('database')
        
        try:
            conn = mysql.connector.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            conn.close()
            
            connection_string = f"mysql+mysqlconnector://{config['user']}:{config['password']}@{config['host']}:{config.get('port', 3306)}/{config['database']}"
            self.db_uri = connection_string # Store the connection string
            # --- END OF FIX ---

            self.engine = create_engine(connection_string)
            self.connection = self.engine.connect()
            
            return {
                'success': True,
                'message': f'Connected to MySQL database: {database}',
                'db_type': 'mysql'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'MySQL connection failed: {str(e)}'
            }
    
    def _connect_postgresql(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Connect to PostgreSQL database"""
        host = config.get('host', 'localhost')
        port = config.get('port', 5432)
        user = config.get('user')
        password = config.get('password')
        database = config.get('database')
        
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            conn.close()
            
            connection_string = f"postgresql+psycopg2://{config['user']}:{config['password']}@{config['host']}:{config.get('port', 5432)}/{config['database']}"
            self.db_uri = connection_string # Store the connection string
            # --- END OF FIX ---
            
            self.engine = create_engine(connection_string)
            self.connection = self.engine.connect()
            
            return {
                'success': True,
                'message': f'Connected to PostgreSQL database: {database}',
                'db_type': 'postgresql'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'PostgreSQL connection failed: {str(e)}'
            }
    
    def get_schema(self) -> Dict[str, Any]:
        """Get database schema information, including inferred semantic types."""
        if not self.engine:
            return {'success': False, 'error': 'No database connection'}
        
        try:
            inspector = inspect(self.engine)
            tables = {}
            
            for table_name in inspector.get_table_names():
                columns = []
                for column in inspector.get_columns(table_name):
                    column_info = {
                        'name': column['name'],
                        'type': str(column['type']), # Use str() to get readable type name (e.g., 'VARCHAR', 'INTEGER')
                        'nullable': column['nullable'],
                        'default': column.get('default'),
                        'primary_key': column.get('primary_key', False),
                        'description': None, # Populated by inference
                        'semantic_type': None # Populated by inference
                    }

                    # --- ENHANCEMENT: Dynamic Semantic Type Inference ---
                    self._infer_column_semantics(column_info, table_name, self.db_type)
                    # --- END ENHANCEMENT ---

                    columns.append(column_info)
                
                # Get foreign keys (for simplicity, only single-column FKs are captured as before)
                foreign_keys = []
                for fk in inspector.get_foreign_keys(table_name):
                    if fk['constrained_columns'] and fk['referred_columns']:
                        foreign_keys.append({
                            'column': fk['constrained_columns'][0],
                            'referenced_table': fk['referred_table'],
                            'referenced_column': fk['referred_columns'][0]
                        })
                
                # Get indexes
                indexes = []
                for idx in inspector.get_indexes(table_name):
                    indexes.append({
                        'name': idx['name'],
                        'columns': idx['column_names'],
                        'unique': idx['unique']
                    })
                
                tables[table_name] = {
                    'columns': columns,
                    'foreign_keys': foreign_keys,
                    'indexes': indexes,
                    'description': self._infer_table_description(table_name) # Infer table description
                }

            return {
                'success': True,
                'schema': {
                    'database_type': self.db_type,
                    'tables': tables
                }
            }
        except Exception as e:
            logger.error(f"Schema retrieval error: {str(e)}")
            return {
                'success': False,
                'error': f'Failed to retrieve schema: {str(e)}'
            }

    def _infer_column_semantics(self, column_info: Dict[str, Any], table_name: str, db_type: str):
        """
        Infers semantic type and description for a column based on name, type, and common patterns.
        This replaces the hardcoded logic.
        """
        col_name_lower = column_info['name'].lower()
        col_type = column_info['type'].upper()

        # --- HIGH PRIORITY: SPECIFIC KNOWN COLUMNS (for your datasets) ---
        # This section ensures that specific columns with known non-standard behavior
        # (like yymmddcrt and custom_dimension from your example) are prioritized.
        # This is a common pattern when dealing with specific legacy data.
        if table_name.lower() == 'sa_log_behavior_399':
            if col_name_lower == 'yymmddcrt':
                column_info['description'] = "Date of the log entry. Stored as a string, typically in 'DD-MM-YYYY' format. Requires parsing for date operations."
                column_info['semantic_type'] = "DATE_STRING_DDMMYYYY"
                return # Exit function, specific match found and applied
            elif col_name_lower == 'custom_dimension':
                column_info['description'] = "Contains JSON formatted data, specifically an array of objects like `[{\"key\":\"det\",\"value\":\"MODEL_ID\"}]`. The 'value' field is important and represents a model ID. Requires JSON parsing functions."
                column_info['semantic_type'] = "JSON_ARRAY_OBJECTS_SPECIFIC"
                return # Exit function, specific match found and applied
            elif col_name_lower == 'dvc_modl_id':
                column_info['description'] = "Device model ID. This is the 'receiving' model in conversion analysis. Can be joined with query_1_model.dvc_modl_id."
                column_info['semantic_type'] = "IDENTIFIER_MODEL_RECEIVING"
                return
            elif col_name_lower == 'deviceid':
                column_info['description'] = "Unique identifier for a device."
                column_info['semantic_type'] = "IDENTIFIER_DEVICE"
                return
            elif col_name_lower == 'country_code':
                column_info['description'] = "Country where the event occurred (e.g., 'IND')."
                column_info['semantic_type'] = "GEOGRAPHIC_COUNTRY_CODE"
                return
            elif col_name_lower == 'event_name':
                column_info['description'] = "Numeric code identifying an event type (e.g., 1084 for 'connected device name')."
                column_info['semantic_type'] = "EVENT_CODE"
                return

        elif table_name.lower() == 'query_1_model':
            if col_name_lower == 'dvc_modl_id':
                column_info['description'] = "Device model ID, used as a lookup key for both sending and receiving models."
                column_info['semantic_type'] = "IDENTIFIER_MODEL_LOOKUP"
                return
            elif col_name_lower == 'dvc_gp_nm':
                column_info['description'] = "Device group name, a descriptive label for model IDs."
                column_info['semantic_type'] = "MODEL_GROUP_NAME"
                return
        
        # You may add specific inferences for other tables here if they have known, unique columns

        # --- NATIVE DB TYPES (e.g., PostgreSQL JSON/JSONB, MySQL JSON, SQL Date/Timestamp types) ---
        # These are more reliable than string heuristics for generic VARCHAR/TEXT and should be checked first
        if 'JSONB' in col_type or ('JSON' in col_type and db_type.upper() != 'SQLITE'): # Check for native JSON types
            column_info['semantic_type'] = "JSON_NATIVE"
            column_info['description'] = f"Native {col_type} type for JSON data. Use database's JSON functions."
            return
        elif 'DATE' in col_type or 'TIMESTAMP' in col_type: # Native date/time types (e.g., 'DATE', 'DATETIME', 'TIMESTAMP')
            column_info['semantic_type'] = "DATETIME_NATIVE"
            column_info['description'] = f"Native {col_type} type for date and time information."
            return

        # --- GENERAL HEURISTICS (apply only if no specific or native type matched yet) ---
        # These rules are broader and apply if the column hasn't been specifically identified above.
        if col_type in ('VARCHAR', 'TEXT', 'STRING'):
            if any(keyword in col_name_lower for keyword in ['json', 'meta', 'data', 'properties', 'config', 'payload', 'settings']):
                column_info['semantic_type'] = "POSSIBLE_JSON_STRING"
                column_info['description'] = f"Possibly contains JSON data as a string. Requires parsing with database's JSON functions after casting/conversion."
            elif any(keyword in col_name_lower for keyword in ['date', 'time', 'dt', 'ts', 'created_at', 'updated_at']):
                column_info['semantic_type'] = "DATE_STRING_UNKNOWN_FORMAT"
                column_info['description'] = f"Date/time stored as a string. Format may vary (e.g., 'YYYY-MM-DD', 'MM/DD/YYYY'). Requires parsing."
        
        # Identifiers (general, applied after specific ID types if any)
        # Check if the semantic_type is still None or a very general one like IDENTIFIER_GENERAL
        if column_info['semantic_type'] is None or column_info['semantic_type'] == "IDENTIFIER_GENERAL":
            if any(keyword in col_name_lower for keyword in ['id', 'uuid', 'code', 'key']):
                 column_info['semantic_type'] = "IDENTIFIER_GENERAL"
                 column_info['description'] = column_info.get('description') or "General identifier."

        # Geographic/Code Heuristics (apply after specific geo codes)
        if column_info['semantic_type'] is None or column_info['semantic_type'] == "GEOGRAPHIC_CODE":
            if any(keyword in col_name_lower for keyword in ['country', 'region', 'locale', 'zip', 'state', 'mcc_code']):
                column_info['semantic_type'] = "GEOGRAPHIC_CODE"
                column_info['description'] = column_info.get('description') or "Geographic code (e.g., country code, region)."

        # --- DEFAULT / FALLBACK ---
        # If no specific or heuristic rule has set a semantic_type, assign a generic one.
        if column_info['semantic_type'] is None:
            column_info['semantic_type'] = "GENERIC_" + col_type.split('(')[0] # e.g., GENERIC_VARCHAR, GENERIC_TEXT
            column_info['description'] = column_info.get('description') or f"Standard column of type {col_type}."


    def _infer_table_description(self, table_name: str) -> Optional[str]:
        """
        Infers a general description for a table based on its name.
        """
        table_name_lower = table_name.lower()
        if 'sa_log_behavior_399' == table_name_lower: # Specific override for known table
            return "Records various device behaviors and events."
        elif 'query_1_model' == table_name_lower: # Specific override for known table
            return "Reference table mapping device model IDs to group names."
        elif 'log' in table_name_lower or 'history' in table_name_lower or 'behavior' in table_name_lower:
            return "Contains logs or historical records of events or behaviors."
        elif 'model' in table_name_lower or 'lookup' in table_name_lower or 'dim' in table_name_lower:
            return "Reference or dimension table, typically used for lookups or mapping IDs to descriptive names."
        elif 'user' in table_name_lower or 'customer' in table_name_lower:
            return "Contains information about users or customers."
        elif 'order' in table_name_lower or 'transaction' in table_name_lower:
            return "Contains transactional data related to orders or financial movements."
        return None # No specific inference

    def _get_table_foreign_keys(self, table_name: str, db_type: str) -> List[Dict[str, Any]]:
        """Helper to get FKs for a table (used during column inference)"""
        # Note: This method is a placeholder and not actually used in _infer_column_semantics
        # above in the current version. It was an idea to integrate FKs into column inference,
        # but current heuristics don't use it directly. Keep for future expansion if needed.
        if not self.engine:
            return []
        try:
            inspector = inspect(self.engine)
            return inspector.get_foreign_keys(table_name)
        except Exception:
            return [] # Return empty list if cannot retrieve FKs

    def execute_query(self, query: str) -> Dict[str, Any]:
        """Execute SQL query and return results using a fresh connection for the transaction."""
        if not self.engine: # Check if engine is initialized, not connection directly
            return {'success': False, 'error': 'No database engine initialized. Please connect first.'}
        
        # Get a connection from the engine for this specific operation
        # This ensures a fresh context for each transaction.
        with self.engine.connect() as connection: 
            try:
                # Use begin() context manager with this fresh connection
                with connection.begin():
                    result = connection.execute(text(query))
                    
                    if query.strip().upper().startswith('SELECT'):
                        if result.returns_rows:
                            rows = result.fetchall()
                            columns = list(result.keys())
                            return {
                                'success': True,
                                'data': [dict(zip(columns, row)) for row in rows],
                                'columns': columns,
                                'row_count': len(rows)
                            }
                        else:
                            return {
                                'success': True,
                                'message': 'Query executed successfully (no rows returned).',
                                'row_count': result.rowcount if hasattr(result, 'rowcount') else 0
                            }
                    else:
                        return {
                            'success': True,
                            'message': f'Query executed successfully. Rows affected: {result.rowcount}',
                            'rows_affected': result.rowcount
                        }
            except SQLAlchemyError as e:
                logger.error(f"Query execution error: {str(e)}")
                # The 'with connection.begin():' block handles rollback on exception automatically
                return {
                    'success': False,
                    'error': f'Query execution failed: {str(e)}'
                }
    
    def get_query_plan(self, query: str) -> Dict[str, Any]:
        """Get query execution plan using a fresh connection."""
        if not self.engine:
            return {'success': False, 'error': 'No database engine initialized. Please connect first.'}
        
        with self.engine.connect() as connection:
            try:
                explain_query_prefix = ""
                if self.db_type == 'postgresql':
                    explain_query_prefix = f"EXPLAIN (FORMAT JSON, ANALYZE) "
                elif self.db_type == 'mysql':
                    explain_query_prefix = f"EXPLAIN " 
                elif self.db_type == 'sqlite':
                    explain_query_prefix = f"EXPLAIN QUERY PLAN "
                else:
                    return {'success': False, 'error': f"EXPLAIN not supported for {self.db_type} in this function."}
                
                if not query.strip().upper().startswith('SELECT'):
                     return {'success': False, 'error': "Can only get EXPLAIN plan for SELECT queries."}

                result = connection.execute(text(explain_query_prefix + query))
                plan_data = [row[0] for row in result.fetchall()]

                if self.db_type == 'postgresql' and "FORMAT JSON" in explain_query_prefix:
                    try:
                        plan_data = json.loads(plan_data[0]) 
                    except (json.JSONDecodeError, IndexError):
                        logger.warning("PostgreSQL EXPLAIN FORMAT JSON did not return valid JSON.")
                
                return {
                    'success': True,
                    'plan': plan_data
                }
            except Exception as e:
                logger.error(f"Query plan error: {str(e)}")
                return {
                    'success': False,
                    'error': f'Failed to get query plan: {str(e)}'
                }
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
        if self.engine:
            self.engine.dispose()
        self.connection = None
        self.engine = None
        self.db_type = None

