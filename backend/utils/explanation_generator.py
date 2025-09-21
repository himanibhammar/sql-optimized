import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class QueryExplanationGenerator:
    """
    Generates structured explanation documents for each generated query.
    Documents explain the LLM's approach, reasoning, and optimization suggestions.
    """
    
    def __init__(self):
        """Initialize the explanation generator."""
        pass
    
    def generate_explanation_document(self, query_info: Dict[str, Any], 
                                    performance_analysis: Dict[str, Any],
                                    schema_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive explanation document for a query.
        
        Args:
            query_info: Query information including SQL, approach, complexity, etc.
            performance_analysis: Performance analysis results
            schema_context: Optional schema context used
            
        Returns:
            Structured explanation document
        """
        try:
            explanation = {
                "query_metadata": self._generate_query_metadata(query_info),
                "llm_reasoning": self._generate_llm_reasoning(query_info),
                "technical_analysis": self._generate_technical_analysis(query_info, performance_analysis),
                "performance_insights": self._generate_performance_insights(performance_analysis),
                "optimization_suggestions": self._generate_optimization_suggestions(query_info, performance_analysis),
                "business_impact": self._generate_business_impact(query_info),
                "implementation_notes": self._generate_implementation_notes(query_info, performance_analysis),
                "generated_at": datetime.now().isoformat(),
                "document_version": "1.0"
            }
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error generating explanation document: {e}")
            return self._create_error_explanation(str(e))
    
    def _generate_query_metadata(self, query_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate query metadata section."""
        return {
            "query_label": query_info.get("label", "Unknown Query"),
            "sql_approach": query_info.get("approach", "Unknown"),
            "complexity_level": query_info.get("complexity", "Unknown"),
            "sql_query": query_info.get("sql", ""),
            "performance_notes": query_info.get("performance_notes", ""),
            "business_rationale": query_info.get("business_rationale", ""),
            "query_type": self._classify_query_type(query_info.get("sql", "")),
            "estimated_execution_time": self._estimate_execution_time(query_info.get("sql", ""))
        }
    
    def _classify_query_type(self, sql_query: str) -> str:
        """Classify the type of SQL query."""
        query_upper = sql_query.upper()
        
        if "WITH" in query_upper and "SELECT" in query_upper:
            return "CTE (Common Table Expression)"
        elif query_upper.count("SELECT") > 1:
            return "Subquery"
        elif any(func in query_upper for func in ["ROW_NUMBER", "RANK", "DENSE_RANK", "LAG", "LEAD"]):
            return "Window Function"
        elif "JOIN" in query_upper:
            return "Join Query"
        elif "GROUP BY" in query_upper:
            return "Aggregation Query"
        elif "UNION" in query_upper:
            return "Union Query"
        else:
            return "Simple SELECT"
    
    def _estimate_execution_time(self, sql_query: str) -> str:
        """Estimate execution time based on query complexity."""
        query_upper = sql_query.upper()
        complexity_score = 0
        
        # Count complexity factors
        if "JOIN" in query_upper:
            complexity_score += 2
        if query_upper.count("SELECT") > 1:
            complexity_score += 1
        if "GROUP BY" in query_upper:
            complexity_score += 1
        if "ORDER BY" in query_upper:
            complexity_score += 1
        if "WITH" in query_upper:
            complexity_score += 1
        
        if complexity_score <= 1:
            return "Fast (< 100ms)"
        elif complexity_score <= 3:
            return "Medium (100ms - 1s)"
        elif complexity_score <= 5:
            return "Slow (1s - 10s)"
        else:
            return "Very Slow (> 10s)"
    
    def _generate_llm_reasoning(self, query_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate LLM reasoning section."""
        return {
            "approach_selection": {
                "chosen_approach": query_info.get("approach", "Unknown"),
                "reasoning": query_info.get("business_rationale", "No specific reasoning provided"),
                "complexity_justification": self._explain_complexity_choice(query_info),
                "alternative_approaches": self._suggest_alternatives(query_info)
            },
            "sql_construction": {
                "key_components": self._identify_key_components(query_info.get("sql", "")),
                "design_decisions": self._explain_design_decisions(query_info),
                "optimization_considerations": query_info.get("performance_notes", "")
            },
            "business_logic_integration": {
                "business_rules_applied": self._extract_business_rules(query_info),
                "data_relationships": self._identify_data_relationships(query_info.get("sql", "")),
                "expected_outcomes": self._predict_expected_outcomes(query_info)
            }
        }
    
    def _explain_complexity_choice(self, query_info: Dict[str, Any]) -> str:
        """Explain why this complexity level was chosen."""
        complexity = query_info.get("complexity", "Unknown")
        approach = query_info.get("approach", "")
        
        if complexity == "Simple":
            return "Simple approach chosen for straightforward data retrieval with minimal processing overhead"
        elif complexity == "Intermediate":
            return "Intermediate approach balances functionality with performance, using structured query patterns"
        elif complexity == "Complex":
            return "Complex approach necessary for advanced analytics and multi-step data processing"
        else:
            return f"Complexity level chosen based on {approach} requirements"
    
    def _suggest_alternatives(self, query_info: Dict[str, Any]) -> List[str]:
        """Suggest alternative approaches."""
        approach = query_info.get("approach", "").lower()
        alternatives = []
        
        if "cte" in approach:
            alternatives.extend(["Subquery approach", "Temporary table approach", "Window function approach"])
        elif "subquery" in approach:
            alternatives.extend(["CTE approach", "Join approach", "Window function approach"])
        elif "join" in approach:
            alternatives.extend(["Subquery approach", "CTE approach", "Multiple query approach"])
        elif "window" in approach:
            alternatives.extend(["Aggregation approach", "CTE approach", "Subquery approach"])
        else:
            alternatives.extend(["CTE approach", "Subquery approach", "Join approach"])
        
        return alternatives
    
    def _identify_key_components(self, sql_query: str) -> List[str]:
        """Identify key SQL components in the query."""
        components = []
        query_upper = sql_query.upper()
        
        if "WITH" in query_upper:
            components.append("Common Table Expressions (CTEs)")
        if "JOIN" in query_upper:
            components.append("Table Joins")
        if query_upper.count("SELECT") > 1:
            components.append("Subqueries")
        if "GROUP BY" in query_upper:
            components.append("Aggregation Functions")
        if "ORDER BY" in query_upper:
            components.append("Sorting Operations")
        if "WHERE" in query_upper:
            components.append("Filtering Conditions")
        if any(func in query_upper for func in ["ROW_NUMBER", "RANK", "DENSE_RANK"]):
            components.append("Window Functions")
        if "CASE" in query_upper:
            components.append("Conditional Logic")
        
        return components if components else ["Basic SELECT"]
    
    def _explain_design_decisions(self, query_info: Dict[str, Any]) -> List[str]:
        """Explain key design decisions made in the query."""
        decisions = []
        sql_query = query_info.get("sql", "").upper()
        approach = query_info.get("approach", "")
        
        if "WITH" in sql_query:
            decisions.append("Used CTEs for better readability and potential optimization")
        if "JOIN" in sql_query:
            decisions.append("Used joins to combine data from multiple tables efficiently")
        if "SELECT *" not in sql_query:
            decisions.append("Specified specific columns instead of SELECT * for better performance")
        if "LIMIT" in sql_query:
            decisions.append("Added LIMIT clause to control result set size")
        if "ORDER BY" in sql_query:
            decisions.append("Added sorting to organize results logically")
        
        if approach:
            decisions.append(f"Chose {approach} approach for optimal performance and maintainability")
        
        return decisions if decisions else ["Standard query design patterns applied"]
    
    def _extract_business_rules(self, query_info: Dict[str, Any]) -> List[str]:
        """Extract business rules applied in the query."""
        rules = []
        sql_query = query_info.get("sql", "").upper()
        
        if "WHERE" in sql_query:
            rules.append("Applied filtering conditions based on business requirements")
        if "GROUP BY" in sql_query:
            rules.append("Grouped data according to business categorization needs")
        if "ORDER BY" in sql_query:
            rules.append("Ordered results based on business priority")
        if "CASE" in sql_query:
            rules.append("Applied conditional business logic")
        
        return rules if rules else ["Standard business data retrieval"]
    
    def _identify_data_relationships(self, sql_query: str) -> List[str]:
        """Identify data relationships in the query."""
        relationships = []
        query_upper = sql_query.upper()
        
        if "JOIN" in query_upper:
            relationships.append("Multi-table relationships established through joins")
        if query_upper.count("SELECT") > 1:
            relationships.append("Nested data relationships through subqueries")
        if "WITH" in query_upper:
            relationships.append("Hierarchical data processing through CTEs")
        
        return relationships if relationships else ["Single table data access"]
    
    def _predict_expected_outcomes(self, query_info: Dict[str, Any]) -> List[str]:
        """Predict expected outcomes of the query."""
        outcomes = []
        approach = query_info.get("approach", "").lower()
        
        if "aggregation" in approach or "group" in approach:
            outcomes.append("Summary statistics and aggregated data")
        elif "join" in approach:
            outcomes.append("Combined data from multiple sources")
        elif "window" in approach:
            outcomes.append("Analytical insights with ranking and partitioning")
        elif "cte" in approach:
            outcomes.append("Structured multi-step analysis results")
        else:
            outcomes.append("Filtered and organized data records")
        
        return outcomes
    
    def _generate_technical_analysis(self, query_info: Dict[str, Any], 
                                   performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate technical analysis section."""
        return {
            "query_structure": {
                "complexity_metrics": self._calculate_complexity_metrics(query_info.get("sql", "")),
                "readability_score": self._assess_readability(query_info.get("sql", "")),
                "maintainability_factors": self._assess_maintainability(query_info.get("sql", ""))
            },
            "performance_characteristics": {
                "estimated_cost": performance_analysis.get("execution_plan", {}).get("Plan", {}).get("Total Cost", "Unknown"),
                "index_usage": self._analyze_index_usage(performance_analysis),
                "join_efficiency": self._analyze_join_efficiency(performance_analysis),
                "sort_operations": self._analyze_sort_operations(performance_analysis)
            },
            "database_optimization": {
                "suggested_indexes": self._suggest_indexes(query_info.get("sql", "")),
                "query_rewrite_opportunities": self._identify_rewrite_opportunities(query_info),
                "parameterization_notes": self._assess_parameterization(query_info.get("sql", ""))
            }
        }
    
    def _calculate_complexity_metrics(self, sql_query: str) -> Dict[str, Any]:
        """Calculate query complexity metrics."""
        query_upper = sql_query.upper()
        
        return {
            "subquery_count": query_upper.count("SELECT") - 1,
            "join_count": query_upper.count("JOIN"),
            "cte_count": query_upper.count("WITH"),
            "function_count": sum(1 for func in ["COUNT", "SUM", "AVG", "MAX", "MIN"] if func in query_upper),
            "condition_count": query_upper.count("WHERE") + query_upper.count("HAVING"),
            "complexity_score": self._calculate_complexity_score(sql_query)
        }
    
    def _calculate_complexity_score(self, sql_query: str) -> int:
        """Calculate overall complexity score (0-100)."""
        query_upper = sql_query.upper()
        score = 0
        
        # Base complexity
        score += 10
        
        # Add complexity for various features
        if "JOIN" in query_upper:
            score += 15
        if query_upper.count("SELECT") > 1:
            score += 20
        if "WITH" in query_upper:
            score += 15
        if "GROUP BY" in query_upper:
            score += 10
        if "ORDER BY" in query_upper:
            score += 5
        if any(func in query_upper for func in ["ROW_NUMBER", "RANK", "DENSE_RANK"]):
            score += 20
        if "UNION" in query_upper:
            score += 15
        if "RECURSIVE" in query_upper:
            score += 30
        
        return min(100, score)
    
    def _assess_readability(self, sql_query: str) -> Dict[str, Any]:
        """Assess query readability."""
        lines = sql_query.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        readability_score = 100
        
        # Penalize for very long lines
        for line in non_empty_lines:
            if len(line) > 100:
                readability_score -= 10
        
        # Reward for proper formatting
        if any(line.strip().startswith(('SELECT', 'FROM', 'WHERE', 'GROUP BY', 'ORDER BY')) for line in non_empty_lines):
            readability_score += 10
        
        # Penalize for lack of comments
        if '--' not in sql_query and '/*' not in sql_query:
            readability_score -= 5
        
        return {
            "score": max(0, min(100, readability_score)),
            "line_count": len(non_empty_lines),
            "average_line_length": sum(len(line) for line in non_empty_lines) / len(non_empty_lines) if non_empty_lines else 0,
            "formatting_quality": "Good" if readability_score > 70 else "Needs Improvement"
        }
    
    def _assess_maintainability(self, sql_query: str) -> List[str]:
        """Assess query maintainability factors."""
        factors = []
        query_upper = sql_query.upper()
        
        if "WITH" in query_upper:
            factors.append("Uses CTEs for better modularity")
        if "SELECT *" not in query_upper:
            factors.append("Explicit column selection improves maintainability")
        if '--' in sql_query or '/*' in sql_query:
            factors.append("Includes comments for documentation")
        if query_upper.count("SELECT") > 3:
            factors.append("High subquery count may impact maintainability")
        if "RECURSIVE" in query_upper:
            factors.append("Recursive CTEs require careful maintenance")
        
        return factors if factors else ["Standard maintainability characteristics"]
    
    def _analyze_index_usage(self, performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze index usage from performance analysis."""
        score_breakdown = performance_analysis.get("score_breakdown", {})
        index_usage = score_breakdown.get("index_usage", {})
        
        return {
            "index_score": index_usage.get("score", 0),
            "index_efficiency": index_usage.get("details", {}).get("index_efficiency", "Unknown"),
            "recommendations": index_usage.get("details", {}).get("index_operations", [])
        }
    
    def _analyze_join_efficiency(self, performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze join efficiency from performance analysis."""
        score_breakdown = performance_analysis.get("score_breakdown", {})
        join_optimization = score_breakdown.get("join_optimization", {})
        
        return {
            "join_score": join_optimization.get("score", 0),
            "join_efficiency": join_optimization.get("details", {}).get("join_efficiency", "Unknown"),
            "recommendations": join_optimization.get("details", {}).get("join_operations", [])
        }
    
    def _analyze_sort_operations(self, performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze sort operations from performance analysis."""
        score_breakdown = performance_analysis.get("score_breakdown", {})
        sort_operations = score_breakdown.get("sort_operations", {})
        
        return {
            "sort_score": sort_operations.get("score", 0),
            "sort_efficiency": sort_operations.get("details", {}).get("sort_efficiency", "Unknown"),
            "recommendations": sort_operations.get("details", {}).get("sort_operations", [])
        }
    
    def _suggest_indexes(self, sql_query: str) -> List[str]:
        """Suggest indexes based on query analysis."""
        suggestions = []
        query_upper = sql_query.upper()
        
        # Extract table and column information (simplified)
        if "WHERE" in query_upper:
            suggestions.append("Consider adding indexes on WHERE clause columns")
        if "ORDER BY" in query_upper:
            suggestions.append("Consider adding indexes on ORDER BY columns")
        if "JOIN" in query_upper:
            suggestions.append("Ensure indexes exist on JOIN columns")
        if "GROUP BY" in query_upper:
            suggestions.append("Consider composite indexes for GROUP BY columns")
        
        return suggestions if suggestions else ["No specific index suggestions"]
    
    def _identify_rewrite_opportunities(self, query_info: Dict[str, Any]) -> List[str]:
        """Identify query rewrite opportunities."""
        opportunities = []
        sql_query = query_info.get("sql", "").upper()
        
        if "SELECT *" in sql_query:
            opportunities.append("Replace SELECT * with specific columns")
        if sql_query.count("SELECT") > 2:
            opportunities.append("Consider using CTEs instead of nested subqueries")
        if "IN (" in sql_query:
            opportunities.append("Consider using EXISTS instead of IN for better performance")
        if "OR" in sql_query and "WHERE" in sql_query:
            opportunities.append("Consider using UNION instead of OR for better index usage")
        
        return opportunities if opportunities else ["Query appears well-structured"]
    
    def _assess_parameterization(self, sql_query: str) -> List[str]:
        """Assess parameterization opportunities."""
        notes = []
        
        if "WHERE" in sql_query.upper() and "=" in sql_query:
            notes.append("Query can be parameterized for better performance and security")
        if "LIMIT" in sql_query.upper():
            notes.append("LIMIT clause should be parameterized for pagination")
        
        return notes if notes else ["Standard parameterization considerations"]
    
    def _generate_performance_insights(self, performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate performance insights section."""
        return {
            "overall_performance": {
                "performance_score": performance_analysis.get("performance_score", 0),
                "performance_grade": performance_analysis.get("performance_grade", "F"),
                "grade_interpretation": self._interpret_performance_grade(performance_analysis.get("performance_grade", "F"))
            },
            "bottleneck_analysis": {
                "primary_bottlenecks": self._identify_bottlenecks(performance_analysis),
                "optimization_priority": self._prioritize_optimizations(performance_analysis)
            },
            "scalability_considerations": {
                "data_volume_impact": self._assess_data_volume_impact(performance_analysis),
                "concurrent_user_impact": self._assess_concurrent_impact(performance_analysis)
            }
        }
    
    def _interpret_performance_grade(self, grade: str) -> str:
        """Interpret performance grade."""
        grade_interpretations = {
            "A+": "Excellent performance - query is highly optimized",
            "A": "Very good performance - minor optimizations possible",
            "B": "Good performance - some optimization opportunities exist",
            "C": "Average performance - several optimization areas identified",
            "D": "Below average performance - significant optimization needed",
            "F": "Poor performance - major optimization required"
        }
        return grade_interpretations.get(grade, "Unknown performance level")
    
    def _identify_bottlenecks(self, performance_analysis: Dict[str, Any]) -> List[str]:
        """Identify performance bottlenecks."""
        bottlenecks = []
        score_breakdown = performance_analysis.get("score_breakdown", {})
        
        for factor, data in score_breakdown.items():
            if data.get("score", 0) < 30:
                bottlenecks.append(f"Low {factor.replace('_', ' ')} score: {data.get('score', 0)}")
        
        return bottlenecks if bottlenecks else ["No significant bottlenecks identified"]
    
    def _prioritize_optimizations(self, performance_analysis: Dict[str, Any]) -> List[str]:
        """Prioritize optimization recommendations."""
        priorities = []
        score_breakdown = performance_analysis.get("score_breakdown", {})
        
        # Sort by weighted score (lowest first)
        sorted_factors = sorted(score_breakdown.items(), 
                              key=lambda x: x[1].get("weighted_score", 0))
        
        for factor, data in sorted_factors[:3]:  # Top 3 priorities
            if data.get("score", 0) < 50:
                priorities.append(f"Priority 1: Optimize {factor.replace('_', ' ')} (score: {data.get('score', 0)})")
        
        return priorities if priorities else ["Query performance is acceptable"]
    
    def _assess_data_volume_impact(self, performance_analysis: Dict[str, Any]) -> str:
        """Assess impact of data volume on performance."""
        cost = performance_analysis.get("execution_plan", {}).get("Plan", {}).get("Total Cost", 0)
        
        if cost > 100:
            return "High data volume impact - consider partitioning or archiving"
        elif cost > 50:
            return "Medium data volume impact - monitor performance as data grows"
        else:
            return "Low data volume impact - query should scale well"
    
    def _assess_concurrent_impact(self, performance_analysis: Dict[str, Any]) -> str:
        """Assess impact of concurrent users on performance."""
        score = performance_analysis.get("performance_score", 0)
        
        if score > 80:
            return "Good concurrent performance - should handle multiple users well"
        elif score > 60:
            return "Moderate concurrent performance - monitor under load"
        else:
            return "Poor concurrent performance - may struggle under load"
    
    def _generate_optimization_suggestions(self, query_info: Dict[str, Any], 
                                         performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate optimization suggestions section."""
        return {
            "immediate_improvements": performance_analysis.get("optimization_recommendations", []),
            "index_optimization": self._generate_index_suggestions(query_info.get("sql", "")),
            "query_restructuring": self._generate_restructuring_suggestions(query_info),
            "database_tuning": self._generate_database_tuning_suggestions(performance_analysis),
            "monitoring_recommendations": self._generate_monitoring_suggestions(performance_analysis)
        }
    
    def _generate_index_suggestions(self, sql_query: str) -> List[str]:
        """Generate index-specific suggestions."""
        suggestions = []
        query_upper = sql_query.upper()
        
        if "WHERE" in query_upper:
            suggestions.append("Create indexes on WHERE clause columns")
        if "ORDER BY" in query_upper:
            suggestions.append("Create indexes on ORDER BY columns for faster sorting")
        if "JOIN" in query_upper:
            suggestions.append("Ensure foreign key columns are indexed")
        if "GROUP BY" in query_upper:
            suggestions.append("Consider composite indexes for GROUP BY columns")
        
        return suggestions if suggestions else ["No specific index suggestions"]
    
    def _generate_restructuring_suggestions(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate query restructuring suggestions."""
        suggestions = []
        sql_query = query_info.get("sql", "").upper()
        approach = query_info.get("approach", "").lower()
        
        if "subquery" in approach and sql_query.count("SELECT") > 2:
            suggestions.append("Consider using CTEs instead of nested subqueries")
        if "SELECT *" in sql_query:
            suggestions.append("Replace SELECT * with specific columns")
        if "OR" in sql_query and "WHERE" in sql_query:
            suggestions.append("Consider using UNION instead of OR conditions")
        
        return suggestions if suggestions else ["Query structure appears optimal"]
    
    def _generate_database_tuning_suggestions(self, performance_analysis: Dict[str, Any]) -> List[str]:
        """Generate database tuning suggestions."""
        suggestions = []
        score_breakdown = performance_analysis.get("score_breakdown", {})
        
        if score_breakdown.get("index_usage", {}).get("score", 0) < 50:
            suggestions.append("Review and optimize database indexes")
        if score_breakdown.get("join_optimization", {}).get("score", 0) < 50:
            suggestions.append("Optimize join strategies and foreign key relationships")
        if score_breakdown.get("sort_operations", {}).get("score", 0) < 50:
            suggestions.append("Consider adding indexes for sorting operations")
        
        return suggestions if suggestions else ["Database appears well-tuned"]
    
    def _generate_monitoring_suggestions(self, performance_analysis: Dict[str, Any]) -> List[str]:
        """Generate monitoring recommendations."""
        suggestions = [
            "Monitor query execution time in production",
            "Track index usage statistics",
            "Monitor database resource utilization",
            "Set up alerts for slow query detection"
        ]
        
        score = performance_analysis.get("performance_score", 0)
        if score < 70:
            suggestions.append("Implement more frequent performance monitoring")
        
        return suggestions
    
    def _generate_business_impact(self, query_info: Dict[str, Any]) -> Dict[str, Any]:
        """Generate business impact section."""
        return {
            "business_value": {
                "primary_purpose": query_info.get("business_rationale", "Data analysis and reporting"),
                "expected_insights": self._predict_business_insights(query_info),
                "decision_support": self._assess_decision_support(query_info)
            },
            "operational_considerations": {
                "execution_frequency": self._estimate_execution_frequency(query_info),
                "user_impact": self._assess_user_impact(query_info),
                "data_freshness_requirements": self._assess_data_freshness(query_info)
            },
            "risk_assessment": {
                "performance_risks": self._assess_performance_risks(query_info),
                "data_quality_risks": self._assess_data_quality_risks(query_info),
                "maintenance_risks": self._assess_maintenance_risks(query_info)
            }
        }
    
    def _predict_business_insights(self, query_info: Dict[str, Any]) -> List[str]:
        """Predict business insights from the query."""
        approach = query_info.get("approach", "").lower()
        insights = []
        
        if "aggregation" in approach or "group" in approach:
            insights.append("Summary statistics and trend analysis")
        elif "join" in approach:
            insights.append("Cross-functional data analysis")
        elif "window" in approach:
            insights.append("Ranking and comparative analysis")
        elif "cte" in approach:
            insights.append("Multi-step analytical insights")
        else:
            insights.append("Detailed data examination")
        
        return insights
    
    def _assess_decision_support(self, query_info: Dict[str, Any]) -> str:
        """Assess decision support capability."""
        approach = query_info.get("approach", "").lower()
        
        if "aggregation" in approach or "group" in approach:
            return "High - provides summary data for strategic decisions"
        elif "window" in approach:
            return "High - enables comparative and ranking analysis"
        elif "join" in approach:
            return "Medium - provides integrated view for operational decisions"
        else:
            return "Medium - supports tactical decision making"
    
    def _estimate_execution_frequency(self, query_info: Dict[str, Any]) -> str:
        """Estimate how frequently the query will be executed."""
        complexity = query_info.get("complexity", "").lower()
        
        if complexity == "simple":
            return "High frequency - likely used for regular reporting"
        elif complexity == "intermediate":
            return "Medium frequency - used for periodic analysis"
        elif complexity == "complex":
            return "Low frequency - used for detailed investigations"
        else:
            return "Variable frequency - depends on business needs"
    
    def _assess_user_impact(self, query_info: Dict[str, Any]) -> str:
        """Assess impact on end users."""
        complexity = query_info.get("complexity", "").lower()
        
        if complexity == "simple":
            return "Low impact - fast response times expected"
        elif complexity == "intermediate":
            return "Medium impact - acceptable response times"
        elif complexity == "complex":
            return "High impact - may require longer processing times"
        else:
            return "Variable impact - depends on data volume and complexity"
    
    def _assess_data_freshness(self, query_info: Dict[str, Any]) -> str:
        """Assess data freshness requirements."""
        approach = query_info.get("approach", "").lower()
        
        if "log" in approach or "event" in approach:
            return "High - requires real-time or near real-time data"
        elif "aggregation" in approach or "summary" in approach:
            return "Medium - can tolerate some data lag"
        else:
            return "Low - historical data analysis acceptable"
    
    def _assess_performance_risks(self, query_info: Dict[str, Any]) -> List[str]:
        """Assess performance-related risks."""
        risks = []
        complexity = query_info.get("complexity", "").lower()
        
        if complexity == "complex":
            risks.append("High computational overhead may impact system performance")
        if "join" in query_info.get("approach", "").lower():
            risks.append("Join operations may become slow with large datasets")
        if "subquery" in query_info.get("approach", "").lower():
            risks.append("Nested queries may cause performance degradation")
        
        return risks if risks else ["Low performance risk"]
    
    def _assess_data_quality_risks(self, query_info: Dict[str, Any]) -> List[str]:
        """Assess data quality risks."""
        risks = []
        sql_query = query_info.get("sql", "").upper()
        
        if "NULL" not in sql_query and "WHERE" in sql_query:
            risks.append("Query may not handle NULL values appropriately")
        if "GROUP BY" in sql_query and "HAVING" not in sql_query:
            risks.append("Aggregation without HAVING clause may include unwanted groups")
        
        return risks if risks else ["Low data quality risk"]
    
    def _assess_maintenance_risks(self, query_info: Dict[str, Any]) -> List[str]:
        """Assess maintenance risks."""
        risks = []
        complexity = query_info.get("complexity", "").lower()
        
        if complexity == "complex":
            risks.append("Complex queries require more maintenance and testing")
        if "recursive" in query_info.get("approach", "").lower():
            risks.append("Recursive queries require careful maintenance")
        
        return risks if risks else ["Low maintenance risk"]
    
    def _generate_implementation_notes(self, query_info: Dict[str, Any], 
                                     performance_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate implementation notes section."""
        return {
            "deployment_considerations": {
                "testing_requirements": self._generate_testing_requirements(query_info),
                "rollback_plan": self._generate_rollback_plan(query_info),
                "monitoring_setup": self._generate_monitoring_setup(performance_analysis)
            },
            "documentation_requirements": {
                "query_documentation": self._generate_query_documentation_requirements(query_info),
                "performance_baseline": self._generate_performance_baseline_requirements(performance_analysis),
                "maintenance_procedures": self._generate_maintenance_procedures(query_info)
            },
            "team_handoff": {
                "knowledge_transfer": self._generate_knowledge_transfer_notes(query_info),
                "training_requirements": self._generate_training_requirements(query_info),
                "support_escalation": self._generate_support_escalation_notes(query_info)
            }
        }
    
    def _generate_testing_requirements(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate testing requirements."""
        requirements = [
            "Unit testing with sample data",
            "Performance testing with production-like data volumes",
            "Integration testing with related queries"
        ]
        
        complexity = query_info.get("complexity", "").lower()
        if complexity == "complex":
            requirements.append("Stress testing for complex query logic")
        
        return requirements
    
    def _generate_rollback_plan(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate rollback plan."""
        return [
            "Document original query version",
            "Prepare simplified fallback query",
            "Establish performance monitoring alerts",
            "Define rollback triggers and procedures"
        ]
    
    def _generate_monitoring_setup(self, performance_analysis: Dict[str, Any]) -> List[str]:
        """Generate monitoring setup requirements."""
        setup = [
            "Configure query execution time monitoring",
            "Set up index usage tracking",
            "Implement performance alerting"
        ]
        
        score = performance_analysis.get("performance_score", 0)
        if score < 70:
            setup.append("Enhanced monitoring for performance-critical query")
        
        return setup
    
    def _generate_query_documentation_requirements(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate documentation requirements."""
        return [
            "Document business purpose and use cases",
            "Record performance characteristics and optimization history",
            "Maintain change log and version control",
            "Document dependencies and related queries"
        ]
    
    def _generate_performance_baseline_requirements(self, performance_analysis: Dict[str, Any]) -> List[str]:
        """Generate performance baseline requirements."""
        return [
            "Establish baseline performance metrics",
            "Document expected execution times",
            "Record resource utilization patterns",
            "Set up performance regression testing"
        ]
    
    def _generate_maintenance_procedures(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate maintenance procedures."""
        procedures = [
            "Regular performance review schedule",
            "Index maintenance and optimization procedures",
            "Query plan analysis and optimization"
        ]
        
        complexity = query_info.get("complexity", "").lower()
        if complexity == "complex":
            procedures.append("Enhanced testing procedures for complex logic")
        
        return procedures
    
    def _generate_knowledge_transfer_notes(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate knowledge transfer notes."""
        return [
            "Document query business logic and requirements",
            "Explain performance optimization decisions",
            "Provide troubleshooting guide for common issues",
            "Share best practices and lessons learned"
        ]
    
    def _generate_training_requirements(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate training requirements."""
        requirements = [
            "SQL query optimization training",
            "Database performance monitoring training"
        ]
        
        complexity = query_info.get("complexity", "").lower()
        if complexity == "complex":
            requirements.append("Advanced SQL techniques training")
        
        return requirements
    
    def _generate_support_escalation_notes(self, query_info: Dict[str, Any]) -> List[str]:
        """Generate support escalation notes."""
        return [
            "Define escalation procedures for performance issues",
            "Identify subject matter experts for complex queries",
            "Establish communication channels for query-related issues",
            "Document troubleshooting resources and contacts"
        ]
    
    def _create_error_explanation(self, error_message: str) -> Dict[str, Any]:
        """Create error explanation document."""
        return {
            "query_metadata": {"error": error_message},
            "llm_reasoning": {"error": "Could not generate reasoning due to error"},
            "technical_analysis": {"error": "Analysis failed"},
            "performance_insights": {"error": "Performance analysis unavailable"},
            "optimization_suggestions": {"error": "Suggestions unavailable"},
            "business_impact": {"error": "Impact analysis unavailable"},
            "implementation_notes": {"error": "Implementation notes unavailable"},
            "generated_at": datetime.now().isoformat(),
            "document_version": "1.0",
            "status": "error"
        }
