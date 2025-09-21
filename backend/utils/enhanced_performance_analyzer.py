import json
import time
from typing import Dict, List, Any, Optional, Tuple
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)

class EnhancedPerformanceAnalyzer:
    """
    Enhanced performance analyzer implementing the 5-factor scoring system:
    1. Cost Efficiency (40% weight)
    2. Index Usage (25% weight) 
    3. Join Optimization (20% weight)
    4. Sort Operations (10% weight)
    5. Query Structure (5% weight)
    """
    
    def __init__(self, db_uri: str):
        """
        Initialize the enhanced performance analyzer.
        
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
    
    def analyze_query_performance(self, sql_query: str) -> Dict[str, Any]:
        """
        Comprehensive performance analysis using the 5-factor scoring system.
        
        Args:
            sql_query: SQL query to analyze
            
        Returns:
            Dictionary containing detailed performance analysis
        """
        try:
            # Get execution plan and cost
            plan_data = self._get_execution_plan(sql_query)
            
            if "error" in plan_data:
                return self._create_error_response(plan_data["error"])
            
            # Calculate individual factor scores
            cost_efficiency = self._calculate_cost_efficiency(plan_data)
            index_usage = self._calculate_index_usage(plan_data)
            join_optimization = self._calculate_join_optimization(plan_data)
            sort_operations = self._calculate_sort_operations(plan_data)
            query_structure = self._calculate_query_structure(sql_query, plan_data)
            
            # Calculate weighted final score
            final_score = self._calculate_final_score(
                cost_efficiency, index_usage, join_optimization, 
                sort_operations, query_structure
            )
            
            # Generate detailed analysis
            analysis = {
                "performance_score": final_score,
                "score_breakdown": {
                    "cost_efficiency": {
                        "score": cost_efficiency["score"],
                        "weight": 0.40,
                        "weighted_score": cost_efficiency["score"] * 0.40,
                        "details": cost_efficiency["details"]
                    },
                    "index_usage": {
                        "score": index_usage["score"],
                        "weight": 0.25,
                        "weighted_score": index_usage["score"] * 0.25,
                        "details": index_usage["details"]
                    },
                    "join_optimization": {
                        "score": join_optimization["score"],
                        "weight": 0.20,
                        "weighted_score": join_optimization["score"] * 0.20,
                        "details": join_optimization["details"]
                    },
                    "sort_operations": {
                        "score": sort_operations["score"],
                        "weight": 0.10,
                        "weighted_score": sort_operations["score"] * 0.10,
                        "details": sort_operations["details"]
                    },
                    "query_structure": {
                        "score": query_structure["score"],
                        "weight": 0.05,
                        "weighted_score": query_structure["score"] * 0.05,
                        "details": query_structure["details"]
                    }
                },
                "execution_plan": plan_data,
                "optimization_recommendations": self._generate_optimization_recommendations(
                    cost_efficiency, index_usage, join_optimization, 
                    sort_operations, query_structure
                ),
                "performance_grade": self._get_performance_grade(final_score),
                "status": "success"
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in performance analysis: {e}")
            return self._create_error_response(str(e))
    
    def _get_execution_plan(self, sql_query: str) -> Dict[str, Any]:
        """Get execution plan with cost information."""
        try:
            with self.engine.connect() as connection:
                if self.db_type == 'postgresql':
                    explain_query = f"EXPLAIN (FORMAT JSON, ANALYZE, BUFFERS) {sql_query}"
                    result = connection.execute(text(explain_query))
                    plan_data = result.scalar()
                    if isinstance(plan_data, str):
                        return json.loads(plan_data)[0]
                    return plan_data
                    
                elif self.db_type == 'mysql':
                    explain_query = f"EXPLAIN FORMAT=JSON {sql_query}"
                    result = connection.execute(text(explain_query))
                    plan_data = result.scalar()
                    if isinstance(plan_data, str):
                        return json.loads(plan_data)
                    return plan_data
                    
                elif self.db_type == 'sqlite':
                    explain_query = f"EXPLAIN QUERY PLAN {sql_query}"
                    result = connection.execute(text(explain_query))
                    plan_rows = result.fetchall()
                    return self._parse_sqlite_plan(plan_rows)
                    
                else:
                    return {"error": f"Unsupported database type: {self.db_type}"}
                    
        except Exception as e:
            return {"error": f"Failed to get execution plan: {e}"}
    
    def _parse_sqlite_plan(self, plan_rows: List) -> Dict[str, Any]:
        """Parse SQLite query plan into structured format."""
        plan_text = "\n".join([str(row) for row in plan_rows])
        
        # Estimate cost based on operations
        estimated_cost = 0
        operations = []
        
        for row in plan_rows:
            operation = str(row[3]) if len(row) > 3 else str(row[0])
            operations.append(operation)
            
            if "SCAN TABLE" in operation:
                if "INDEX" in operation:
                    estimated_cost += 5  # Index scan
                else:
                    estimated_cost += 50  # Full table scan
            elif "SEARCH TABLE" in operation:
                estimated_cost += 2  # Index search
            elif "USE TEMP B-TREE" in operation:
                estimated_cost += 10  # Temporary index
        
        return {
            "Plan": {
                "Total Cost": estimated_cost,
                "Operations": operations,
                "Plan Text": plan_text
            }
        }
    
    def _calculate_cost_efficiency(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate cost efficiency score (40% weight)."""
        try:
            if "Plan" in plan_data:
                cost = plan_data["Plan"].get("Total Cost", 1000)
                
                # Convert cost to 0-100 score
                if cost <= 1:
                    score = 95
                elif cost <= 10:
                    score = 90 - (cost - 1) * 2
                elif cost <= 50:
                    score = 70 - (cost - 10) * 0.5
                elif cost <= 100:
                    score = 50 - (cost - 50) * 0.4
                else:
                    score = max(0, 30 - (cost - 100) * 0.1)
                
                score = max(0, min(100, score))
                
                return {
                    "score": round(score, 1),
                    "details": {
                        "raw_cost": cost,
                        "cost_category": self._get_cost_category(cost),
                        "efficiency_level": self._get_efficiency_level(score)
                    }
                }
            else:
                return {
                    "score": 25,
                    "details": {
                        "raw_cost": 1000,
                        "cost_category": "Unknown",
                        "efficiency_level": "Poor"
                    }
                }
                
        except Exception as e:
            logger.warning(f"Error calculating cost efficiency: {e}")
            return {"score": 25, "details": {"error": str(e)}}
    
    def _get_cost_category(self, cost: float) -> str:
        """Categorize cost level."""
        if cost <= 1:
            return "Excellent"
        elif cost <= 10:
            return "Good"
        elif cost <= 50:
            return "Average"
        elif cost <= 100:
            return "Poor"
        else:
            return "Very Poor"
    
    def _get_efficiency_level(self, score: float) -> str:
        """Get efficiency level from score."""
        if score >= 90:
            return "Excellent"
        elif score >= 70:
            return "Good"
        elif score >= 50:
            return "Average"
        elif score >= 30:
            return "Poor"
        else:
            return "Very Poor"
    
    def _calculate_index_usage(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate index usage score (25% weight)."""
        try:
            plan_str = str(plan_data).upper()
            score = 0
            details = []
            
            # Check for index usage
            if "INDEX SCAN" in plan_str or "INDEX SEEK" in plan_str:
                score += 15
                details.append("Uses index scan - excellent performance")
            elif "INDEX" in plan_str:
                score += 10
                details.append("Uses indexes - good performance")
            elif "FULL TABLE SCAN" in plan_str or "SEQ SCAN" in plan_str:
                score -= 25
                details.append("Uses full table scan - poor performance")
            else:
                score += 0
                details.append("No clear index usage detected")
            
            # Check for partial index usage
            if "PARTIAL" in plan_str and "INDEX" in plan_str:
                score += 10
                details.append("Uses partial index - optimized")
            
            # Check for no index available
            if "NO INDEX" in plan_str or "NO INDEXES" in plan_str:
                score -= 15
                details.append("No indexes available - consider adding indexes")
            
            score = max(0, min(100, score))
            
            return {
                "score": round(score, 1),
                "details": {
                    "index_operations": details,
                    "index_efficiency": self._get_index_efficiency(score)
                }
            }
            
        except Exception as e:
            logger.warning(f"Error calculating index usage: {e}")
            return {"score": 0, "details": {"error": str(e)}}
    
    def _get_index_efficiency(self, score: float) -> str:
        """Get index efficiency level."""
        if score >= 20:
            return "Excellent"
        elif score >= 10:
            return "Good"
        elif score >= 0:
            return "Average"
        else:
            return "Poor"
    
    def _calculate_join_optimization(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate join optimization score (20% weight)."""
        try:
            plan_str = str(plan_data).upper()
            score = 0
            details = []
            
            # Check join types
            if "HASH JOIN" in plan_str:
                score += 10
                details.append("Uses hash join - efficient for large datasets")
            elif "MERGE JOIN" in plan_str:
                score += 5
                details.append("Uses merge join - good for sorted data")
            elif "NESTED LOOP" in plan_str:
                score -= 5
                details.append("Uses nested loop - may be inefficient for large datasets")
            elif "CARTESIAN" in plan_str or "CROSS JOIN" in plan_str:
                score -= 20
                details.append("Uses cartesian join - very inefficient")
            
            # Check for join optimization
            if "JOIN" in plan_str:
                if "INDEX" in plan_str:
                    score += 5
                    details.append("Joins use indexes - optimized")
                else:
                    score -= 5
                    details.append("Joins without indexes - consider optimization")
            
            # Check for join order optimization
            if "JOIN" in plan_str and "SMALL" in plan_str:
                score += 5
                details.append("Good join order - smaller tables first")
            
            score = max(0, min(100, score))
            
            return {
                "score": round(score, 1),
                "details": {
                    "join_operations": details,
                    "join_efficiency": self._get_join_efficiency(score)
                }
            }
            
        except Exception as e:
            logger.warning(f"Error calculating join optimization: {e}")
            return {"score": 0, "details": {"error": str(e)}}
    
    def _get_join_efficiency(self, score: float) -> str:
        """Get join efficiency level."""
        if score >= 15:
            return "Excellent"
        elif score >= 10:
            return "Good"
        elif score >= 5:
            return "Average"
        elif score >= 0:
            return "Poor"
        else:
            return "Very Poor"
    
    def _calculate_sort_operations(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate sort operations score (10% weight)."""
        try:
            plan_str = str(plan_data).upper()
            score = 10  # Start with perfect score
            details = []
            
            if "SORT" in plan_str:
                if "INDEX SORT" in plan_str:
                    score += 5
                    details.append("Uses index sort - very efficient")
                elif "MEMORY SORT" in plan_str:
                    score -= 5
                    details.append("Uses memory sort - moderate efficiency")
                elif "DISK SORT" in plan_str or "EXTERNAL SORT" in plan_str:
                    score -= 15
                    details.append("Uses disk sort - inefficient for large datasets")
                else:
                    score -= 5
                    details.append("Uses sorting - consider optimization")
            else:
                details.append("No sorting operations - excellent")
            
            # Check for ORDER BY optimization
            if "ORDER BY" in plan_str and "INDEX" not in plan_str:
                score -= 10
                details.append("ORDER BY without index - consider adding index")
            
            score = max(0, min(100, score))
            
            return {
                "score": round(score, 1),
                "details": {
                    "sort_operations": details,
                    "sort_efficiency": self._get_sort_efficiency(score)
                }
            }
            
        except Exception as e:
            logger.warning(f"Error calculating sort operations: {e}")
            return {"score": 10, "details": {"error": str(e)}}
    
    def _get_sort_efficiency(self, score: float) -> str:
        """Get sort efficiency level."""
        if score >= 15:
            return "Excellent"
        elif score >= 10:
            return "Good"
        elif score >= 5:
            return "Average"
        else:
            return "Poor"
    
    def _calculate_query_structure(self, sql_query: str, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate query structure score (5% weight)."""
        try:
            score = 5  # Start with perfect score
            details = []
            query_upper = sql_query.upper()
            
            # Check for SELECT * (bad practice)
            if "SELECT *" in query_upper:
                score -= 5
                details.append("Uses SELECT * - consider specifying columns")
            
            # Check for complex subqueries
            subquery_count = query_upper.count("SELECT") - 1
            if subquery_count > 2:
                score -= 5
                details.append(f"Has {subquery_count} subqueries - consider CTEs")
            elif subquery_count > 0:
                score -= 2
                details.append(f"Has {subquery_count} subquery - acceptable complexity")
            
            # Check for window functions (good for analytics)
            if any(func in query_upper for func in ["ROW_NUMBER", "RANK", "DENSE_RANK", "LAG", "LEAD"]):
                score += 2
                details.append("Uses window functions - good for analytics")
            
            # Check for CTEs (good practice)
            if "WITH" in query_upper:
                score += 3
                details.append("Uses CTEs - good for readability and optimization")
            
            # Check for recursive CTEs (complex but sometimes necessary)
            if "RECURSIVE" in query_upper:
                score -= 10
                details.append("Uses recursive CTE - very complex, ensure it's necessary")
            
            # Check for UNION operations
            if "UNION" in query_upper:
                score -= 2
                details.append("Uses UNION - consider if necessary")
            
            score = max(0, min(100, score))
            
            return {
                "score": round(score, 1),
                "details": {
                    "structure_analysis": details,
                    "complexity_level": self._get_complexity_level(subquery_count, query_upper)
                }
            }
            
        except Exception as e:
            logger.warning(f"Error calculating query structure: {e}")
            return {"score": 5, "details": {"error": str(e)}}
    
    def _get_complexity_level(self, subquery_count: int, query_upper: str) -> str:
        """Get query complexity level."""
        if "RECURSIVE" in query_upper:
            return "Very High"
        elif subquery_count > 3 or "UNION" in query_upper:
            return "High"
        elif subquery_count > 1 or "WITH" in query_upper:
            return "Medium"
        else:
            return "Low"
    
    def _calculate_final_score(self, cost_efficiency: Dict, index_usage: Dict, 
                             join_optimization: Dict, sort_operations: Dict, 
                             query_structure: Dict) -> float:
        """Calculate weighted final performance score."""
        weighted_score = (
            cost_efficiency["score"] * 0.40 +
            index_usage["score"] * 0.25 +
            join_optimization["score"] * 0.20 +
            sort_operations["score"] * 0.10 +
            query_structure["score"] * 0.05
        )
        return round(weighted_score, 1)
    
    def _get_performance_grade(self, score: float) -> str:
        """Get performance grade from score."""
        if score >= 90:
            return "A+"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 60:
            return "C"
        elif score >= 50:
            return "D"
        else:
            return "F"
    
    def _generate_optimization_recommendations(self, cost_efficiency: Dict, 
                                             index_usage: Dict, join_optimization: Dict,
                                             sort_operations: Dict, query_structure: Dict) -> List[str]:
        """Generate optimization recommendations based on analysis."""
        recommendations = []
        
        # Cost efficiency recommendations
        if cost_efficiency["score"] < 50:
            recommendations.append("Query cost is high - consider adding indexes or optimizing joins")
        
        # Index usage recommendations
        if index_usage["score"] < 10:
            recommendations.append("Add indexes on frequently queried columns to improve performance")
        
        # Join optimization recommendations
        if join_optimization["score"] < 10:
            recommendations.append("Optimize join conditions and ensure proper indexing on join columns")
        
        # Sort operation recommendations
        if sort_operations["score"] < 10:
            recommendations.append("Consider adding indexes on ORDER BY columns to avoid sorting")
        
        # Query structure recommendations
        if query_structure["score"] < 5:
            recommendations.append("Consider refactoring query structure - avoid SELECT * and complex subqueries")
        
        if not recommendations:
            recommendations.append("Query appears to be well-optimized")
        
        return recommendations
    
    def _create_error_response(self, error_message: str) -> Dict[str, Any]:
        """Create error response for failed analysis."""
        return {
            "performance_score": 0,
            "score_breakdown": {},
            "execution_plan": {"error": error_message},
            "optimization_recommendations": [f"Analysis failed: {error_message}"],
            "performance_grade": "F",
            "status": "error"
        }
