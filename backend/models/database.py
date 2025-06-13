from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
import sqlite3
import mysql.connector
import psycopg2
from typing import Dict, List, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.engine = None
        self.connection = None
        self.db_type = None
        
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
    
    def _connect_sqlite(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Connect to SQLite database"""
        db_path = config.get('path', 'database.db')
        
        try:
            # Test connection
            conn = sqlite3.connect(db_path)
            conn.close()
            
            # Create SQLAlchemy engine
            self.engine = create_engine(f'sqlite:///{db_path}')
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
            # Test connection
            conn = mysql.connector.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            conn.close()
            
            # Create SQLAlchemy engine
            connection_string = f'mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}'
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
            # Test connection
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            conn.close()
            
            # Create SQLAlchemy engine
            connection_string = f'postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}'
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
        """Get database schema information"""
        if not self.engine:
            return {'success': False, 'error': 'No database connection'}
        
        try:
            inspector = inspect(self.engine)
            tables = {}
            
            for table_name in inspector.get_table_names():
                columns = []
                for column in inspector.get_columns(table_name):
                    columns.append({
                        'name': column['name'],
                        'type': str(column['type']),
                        'nullable': column['nullable'],
                        'default': column.get('default'),
                        'primary_key': column.get('primary_key', False)
                    })
                
                # Get foreign keys
                foreign_keys = []
                for fk in inspector.get_foreign_keys(table_name):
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
                    'indexes': indexes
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
    
    def execute_query(self, query: str) -> Dict[str, Any]:
        """Execute SQL query and return results"""
        if not self.connection:
            return {'success': False, 'error': 'No database connection'}
        
        try:
            result = self.connection.execute(text(query))
            
            # For SELECT queries, fetch results
            if query.strip().upper().startswith('SELECT'):
                rows = result.fetchall()
                columns = list(result.keys())
                
                return {
                    'success': True,
                    'data': [dict(zip(columns, row)) for row in rows],
                    'columns': columns,
                    'row_count': len(rows)
                }
            else:
                # For INSERT, UPDATE, DELETE queries
                self.connection.commit()
                return {
                    'success': True,
                    'message': f'Query executed successfully. Rows affected: {result.rowcount}',
                    'rows_affected': result.rowcount
                }
                
        except SQLAlchemyError as e:
            logger.error(f"Query execution error: {str(e)}")
            return {
                'success': False,
                'error': f'Query execution failed: {str(e)}'
            }
    
    def get_query_plan(self, query: str) -> Dict[str, Any]:
        """Get query execution plan"""
        if not self.connection:
            return {'success': False, 'error': 'No database connection'}
        
        try:
            if self.db_type == 'postgresql':
                explain_query = f"EXPLAIN (FORMAT JSON, ANALYZE) {query}"
            elif self.db_type == 'mysql':
                explain_query = f"EXPLAIN FORMAT=JSON {query}"
            else:
                explain_query = f"EXPLAIN QUERY PLAN {query}"
            
            result = self.connection.execute(text(explain_query))
            plan_data = result.fetchall()
            
            return {
                'success': True,
                'plan': [dict(row) for row in plan_data]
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
