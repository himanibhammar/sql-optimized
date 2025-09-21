import json
from typing import Dict, List, Any, Optional
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)

class DataDictionaryService:
    """
    Enhanced data dictionary service that provides comprehensive metadata
    about database schema, relationships, and business context for RAG integration.
    """
    
    def __init__(self, db_uri: str):
        """
        Initialize the data dictionary service with database connection.
        
        Args:
            db_uri: Database connection URI
        """
        self.db_uri = db_uri
        self.engine = create_engine(db_uri)
        self.db_type = self._detect_db_type(db_uri)
        
    def _detect_db_type(self, db_uri: str) -> str:
        """Detect database type from URI."""
        if 'postgresql' in db_uri:
            return 'postgresql'
        elif 'mysql' in db_uri:
            return 'mysql'
        elif 'sqlite' in db_uri:
            return 'sqlite'
        else:
            return 'unknown'
    
    def generate_comprehensive_dictionary(self) -> Dict[str, Any]:
        """
        Generate a comprehensive data dictionary including:
        - Table schemas with detailed column information
        - Relationships and foreign keys
        - Indexes and constraints
        - Business context and semantic types
        - Query patterns and examples
        """
        try:
            inspector = inspect(self.engine)
            dictionary = {
                'database_type': self.db_type,
                'tables': {},
                'relationships': [],
                'indexes': {},
                'business_context': {},
                'query_patterns': {},
                'performance_notes': {}
            }
            
            # Get all table names
            table_names = inspector.get_table_names()
            
            for table_name in table_names:
                # Get detailed table information
                table_info = self._get_detailed_table_info(inspector, table_name)
                dictionary['tables'][table_name] = table_info
                
                # Get relationships for this table
                relationships = self._get_table_relationships(inspector, table_name)
                dictionary['relationships'].extend(relationships)
                
                # Get indexes for this table
                indexes = self._get_table_indexes(inspector, table_name)
                dictionary['indexes'][table_name] = indexes
                
                # Generate business context
                business_context = self._generate_business_context(table_name, table_info)
                dictionary['business_context'][table_name] = business_context
                
                # Generate query patterns
                query_patterns = self._generate_query_patterns(table_name, table_info)
                dictionary['query_patterns'][table_name] = query_patterns
                
                # Generate performance notes
                performance_notes = self._generate_performance_notes(table_name, table_info)
                dictionary['performance_notes'][table_name] = performance_notes
            
            return dictionary
            
        except Exception as e:
            logger.error(f"Error generating data dictionary: {e}")
            return {'error': str(e)}
    
    def _get_detailed_table_info(self, inspector, table_name: str) -> Dict[str, Any]:
        """Get comprehensive table information including semantic analysis."""
        columns = []
        
        for column in inspector.get_columns(table_name):
            column_info = {
                'name': column['name'],
                'type': str(column['type']),
                'nullable': column['nullable'],
                'default': column.get('default'),
                'primary_key': column.get('primary_key', False),
                'autoincrement': column.get('autoincrement', False),
                'description': None,
                'semantic_type': None,
                'business_meaning': None,
                'data_examples': [],
                'constraints': []
            }
            
            # Enhanced semantic analysis
            self._analyze_column_semantics(column_info, table_name)
            
            # Get sample data for examples
            sample_data = self._get_sample_data(table_name, column['name'])
            column_info['data_examples'] = sample_data
            
            columns.append(column_info)
        
        return {
            'columns': columns,
            'row_count': self._get_table_row_count(table_name),
            'description': self._infer_table_description(table_name),
            'business_purpose': self._infer_business_purpose(table_name),
            'common_use_cases': self._infer_use_cases(table_name, columns)
        }
    
    def _analyze_column_semantics(self, column_info: Dict[str, Any], table_name: str):
        """Enhanced semantic analysis for columns."""
        col_name = column_info['name'].lower()
        col_type = column_info['type'].upper()
        
        # Business-specific semantic analysis
        if 'id' in col_name:
            if 'user' in col_name or 'customer' in col_name:
                column_info['semantic_type'] = 'USER_IDENTIFIER'
                column_info['business_meaning'] = 'Unique identifier for users/customers'
            elif 'device' in col_name or 'dvc' in col_name:
                column_info['semantic_type'] = 'DEVICE_IDENTIFIER'
                column_info['business_meaning'] = 'Unique identifier for devices'
            elif 'model' in col_name:
                column_info['semantic_type'] = 'MODEL_IDENTIFIER'
                column_info['business_meaning'] = 'Device model identifier'
            else:
                column_info['semantic_type'] = 'GENERAL_IDENTIFIER'
                column_info['business_meaning'] = 'General unique identifier'
        
        elif 'date' in col_name or 'time' in col_name or 'created' in col_name or 'updated' in col_name:
            column_info['semantic_type'] = 'TEMPORAL_DATA'
            column_info['business_meaning'] = 'Time-based information'
            
        elif 'country' in col_name or 'region' in col_name or 'location' in col_name:
            column_info['semantic_type'] = 'GEOGRAPHIC_DATA'
            column_info['business_meaning'] = 'Geographic location information'
            
        elif 'json' in col_name or 'meta' in col_name or 'data' in col_name:
            column_info['semantic_type'] = 'JSON_DATA'
            column_info['business_meaning'] = 'Structured data in JSON format'
            
        elif 'event' in col_name or 'action' in col_name or 'activity' in col_name:
            column_info['semantic_type'] = 'EVENT_DATA'
            column_info['business_meaning'] = 'Event or activity tracking data'
            
        elif 'status' in col_name or 'state' in col_name:
            column_info['semantic_type'] = 'STATUS_DATA'
            column_info['business_meaning'] = 'Status or state information'
            
        elif 'amount' in col_name or 'price' in col_name or 'cost' in col_name or 'value' in col_name:
            column_info['semantic_type'] = 'FINANCIAL_DATA'
            column_info['business_meaning'] = 'Financial or monetary values'
            
        else:
            column_info['semantic_type'] = 'GENERIC_DATA'
            column_info['business_meaning'] = 'General data field'
    
    def _get_sample_data(self, table_name: str, column_name: str, limit: int = 5) -> List[Any]:
        """Get sample data for a column."""
        try:
            with self.engine.connect() as conn:
                query = f"SELECT DISTINCT {column_name} FROM {table_name} WHERE {column_name} IS NOT NULL LIMIT {limit}"
                result = conn.execute(text(query))
                return [row[0] for row in result.fetchall()]
        except Exception as e:
            logger.warning(f"Could not get sample data for {table_name}.{column_name}: {e}")
            return []
    
    def _get_table_row_count(self, table_name: str) -> int:
        """Get approximate row count for a table."""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                return result.scalar()
        except Exception as e:
            logger.warning(f"Could not get row count for {table_name}: {e}")
            return 0
    
    def _infer_table_description(self, table_name: str) -> str:
        """Infer table description based on name and structure."""
        name_lower = table_name.lower()
        
        if 'log' in name_lower or 'behavior' in name_lower:
            return f"Logging table for {table_name} - contains event and behavior tracking data"
        elif 'model' in name_lower or 'lookup' in name_lower:
            return f"Reference table for {table_name} - contains lookup and mapping data"
        elif 'user' in name_lower or 'customer' in name_lower:
            return f"User data table for {table_name} - contains user/customer information"
        elif 'order' in name_lower or 'transaction' in name_lower:
            return f"Transactional table for {table_name} - contains business transaction data"
        else:
            return f"Data table for {table_name} - contains business data"
    
    def _infer_business_purpose(self, table_name: str) -> str:
        """Infer business purpose of the table."""
        name_lower = table_name.lower()
        
        if 'sa_log_behavior' in name_lower:
            return "Tracks device behavior events and user interactions for analytics and conversion analysis"
        elif 'query_1_model' in name_lower:
            return "Provides device model lookup and categorization for business intelligence queries"
        elif 'user' in name_lower:
            return "Stores user profile and account information"
        elif 'order' in name_lower:
            return "Manages order and transaction data"
        else:
            return "Stores business data for operational and analytical purposes"
    
    def _infer_use_cases(self, table_name: str, columns: List[Dict]) -> List[str]:
        """Infer common use cases for the table."""
        use_cases = []
        col_names = [col['name'].lower() for col in columns]
        
        if any('id' in name for name in col_names):
            use_cases.append("Primary key lookups and unique record retrieval")
        
        if any('date' in name or 'time' in name for name in col_names):
            use_cases.append("Time-based analysis and reporting")
        
        if any('json' in name or 'meta' in name for name in col_names):
            use_cases.append("Complex data analysis using JSON functions")
        
        if any('event' in name or 'action' in name for name in col_names):
            use_cases.append("Event tracking and behavioral analysis")
        
        if any('country' in name or 'region' in name for name in col_names):
            use_cases.append("Geographic analysis and regional reporting")
        
        return use_cases
    
    def _get_table_relationships(self, inspector, table_name: str) -> List[Dict[str, Any]]:
        """Get foreign key relationships for a table."""
        relationships = []
        
        try:
            for fk in inspector.get_foreign_keys(table_name):
                if fk['constrained_columns'] and fk['referred_columns']:
                    relationships.append({
                        'from_table': table_name,
                        'from_column': fk['constrained_columns'][0],
                        'to_table': fk['referred_table'],
                        'to_column': fk['referred_columns'][0],
                        'relationship_type': 'foreign_key',
                        'business_meaning': f"Links {table_name} to {fk['referred_table']} via {fk['constrained_columns'][0]}"
                    })
        except Exception as e:
            logger.warning(f"Could not get relationships for {table_name}: {e}")
        
        return relationships
    
    def _get_table_indexes(self, inspector, table_name: str) -> List[Dict[str, Any]]:
        """Get indexes for a table."""
        indexes = []
        
        try:
            for idx in inspector.get_indexes(table_name):
                indexes.append({
                    'name': idx['name'],
                    'columns': idx['column_names'],
                    'unique': idx['unique'],
                    'type': 'btree',  # Most common type
                    'business_purpose': f"Optimizes queries on {', '.join(idx['column_names'])}"
                })
        except Exception as e:
            logger.warning(f"Could not get indexes for {table_name}: {e}")
        
        return indexes
    
    def _generate_business_context(self, table_name: str, table_info: Dict) -> Dict[str, Any]:
        """Generate business context for a table."""
        return {
            'primary_purpose': self._infer_business_purpose(table_name),
            'data_volume': f"Approximately {table_info['row_count']} records",
            'update_frequency': self._infer_update_frequency(table_name),
            'business_importance': self._assess_business_importance(table_name),
            'data_quality_notes': self._assess_data_quality(table_info)
        }
    
    def _infer_update_frequency(self, table_name: str) -> str:
        """Infer how frequently the table is updated."""
        name_lower = table_name.lower()
        
        if 'log' in name_lower or 'behavior' in name_lower:
            return "High frequency - real-time event logging"
        elif 'model' in name_lower or 'lookup' in name_lower:
            return "Low frequency - reference data updates"
        elif 'user' in name_lower:
            return "Medium frequency - user profile updates"
        else:
            return "Variable frequency - depends on business operations"
    
    def _assess_business_importance(self, table_name: str) -> str:
        """Assess business importance of the table."""
        name_lower = table_name.lower()
        
        if 'sa_log_behavior' in name_lower:
            return "Critical - Core analytics and conversion tracking data"
        elif 'query_1_model' in name_lower:
            return "High - Essential for device categorization and reporting"
        elif 'user' in name_lower or 'customer' in name_lower:
            return "High - Customer data is business critical"
        else:
            return "Medium - Important for business operations"
    
    def _assess_data_quality(self, table_info: Dict) -> List[str]:
        """Assess data quality characteristics."""
        quality_notes = []
        
        # Check for nullable columns
        nullable_cols = [col for col in table_info['columns'] if col['nullable']]
        if nullable_cols:
            quality_notes.append(f"Has {len(nullable_cols)} nullable columns - consider data validation")
        
        # Check for columns without defaults
        no_default_cols = [col for col in table_info['columns'] if not col['default'] and not col['primary_key']]
        if no_default_cols:
            quality_notes.append(f"Has {len(no_default_cols)} columns without defaults - ensure data consistency")
        
        # Check for JSON columns
        json_cols = [col for col in table_info['columns'] if 'json' in col['type'].lower()]
        if json_cols:
            quality_notes.append(f"Contains {len(json_cols)} JSON columns - validate JSON structure")
        
        return quality_notes
    
    def _generate_query_patterns(self, table_name: str, table_info: Dict) -> Dict[str, List[str]]:
        """Generate common query patterns for the table."""
        patterns = {
            'basic_queries': [],
            'analytical_queries': [],
            'join_patterns': [],
            'performance_optimized': []
        }
        
        col_names = [col['name'] for col in table_info['columns']]
        id_cols = [col for col in col_names if 'id' in col.lower()]
        date_cols = [col for col in col_names if 'date' in col.lower() or 'time' in col.lower()]
        
        # Basic queries
        if id_cols:
            patterns['basic_queries'].append(f"SELECT * FROM {table_name} WHERE {id_cols[0]} = ?")
        patterns['basic_queries'].append(f"SELECT COUNT(*) FROM {table_name}")
        patterns['basic_queries'].append(f"SELECT * FROM {table_name} LIMIT 10")
        
        # Analytical queries
        if date_cols:
            patterns['analytical_queries'].append(f"SELECT DATE({date_cols[0]}), COUNT(*) FROM {table_name} GROUP BY DATE({date_cols[0]})")
        patterns['analytical_queries'].append(f"SELECT * FROM {table_name} ORDER BY {col_names[0]} DESC LIMIT 100")
        
        # Join patterns
        if 'id' in col_names[0].lower():
            patterns['join_patterns'].append(f"SELECT t1.*, t2.* FROM {table_name} t1 JOIN other_table t2 ON t1.{col_names[0]} = t2.{col_names[0]}")
        
        # Performance optimized
        if id_cols:
            patterns['performance_optimized'].append(f"SELECT {', '.join(col_names[:3])} FROM {table_name} WHERE {id_cols[0]} = ?")
        
        return patterns
    
    def _generate_performance_notes(self, table_name: str, table_info: Dict) -> Dict[str, Any]:
        """Generate performance optimization notes."""
        notes = {
            'indexing_recommendations': [],
            'query_optimization_tips': [],
            'data_volume_considerations': [],
            'join_optimization': []
        }
        
        # Indexing recommendations
        id_cols = [col for col in table_info['columns'] if 'id' in col['name'].lower()]
        if id_cols:
            notes['indexing_recommendations'].append(f"Ensure primary key index on {id_cols[0]}")
        
        date_cols = [col for col in table_info['columns'] if 'date' in col['name'].lower() or 'time' in col['name'].lower()]
        if date_cols:
            notes['indexing_recommendations'].append(f"Consider index on {date_cols[0]} for time-based queries")
        
        # Query optimization tips
        if table_info['row_count'] > 10000:
            notes['query_optimization_tips'].append("Large table - use LIMIT and WHERE clauses for better performance")
        
        json_cols = [col for col in table_info['columns'] if 'json' in col['type'].lower()]
        if json_cols:
            notes['query_optimization_tips'].append(f"JSON columns present - use database-specific JSON functions for optimal performance")
        
        # Data volume considerations
        if table_info['row_count'] > 100000:
            notes['data_volume_considerations'].append("Very large table - consider partitioning or archiving strategies")
        elif table_info['row_count'] > 10000:
            notes['data_volume_considerations'].append("Large table - monitor query performance and consider indexing")
        
        return notes
    
    def get_context_for_query(self, user_query: str) -> str:
        """
        Generate context string for RAG integration based on user query.
        This method analyzes the query and returns relevant schema information.
        """
        try:
            dictionary = self.generate_comprehensive_dictionary()
            
            # Simple keyword matching to find relevant tables
            query_lower = user_query.lower()
            relevant_tables = []
            
            for table_name, table_info in dictionary['tables'].items():
                # Check if query mentions table name or related concepts
                if (table_name.lower() in query_lower or 
                    any(keyword in query_lower for keyword in table_name.lower().split('_'))):
                    relevant_tables.append(table_name)
            
            # If no specific tables found, include all tables
            if not relevant_tables:
                relevant_tables = list(dictionary['tables'].keys())
            
            # Build context string
            context_parts = []
            
            for table_name in relevant_tables[:3]:  # Limit to top 3 tables
                table_info = dictionary['tables'][table_name]
                context_parts.append(f"Table: {table_name}")
                context_parts.append(f"Purpose: {table_info['description']}")
                context_parts.append(f"Business Context: {table_info['business_purpose']}")
                context_parts.append(f"Row Count: {table_info['row_count']}")
                
                # Add column information
                context_parts.append("Columns:")
                for col in table_info['columns'][:5]:  # Limit to first 5 columns
                    context_parts.append(f"  - {col['name']} ({col['type']}): {col['business_meaning']}")
                
                # Add relationships
                relationships = [rel for rel in dictionary['relationships'] if rel['from_table'] == table_name]
                if relationships:
                    context_parts.append("Relationships:")
                    for rel in relationships[:2]:  # Limit to 2 relationships
                        context_parts.append(f"  - Links to {rel['to_table']} via {rel['from_column']}")
                
                context_parts.append("")  # Empty line between tables
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error generating context for query: {e}")
            return f"Error generating context: {e}"
