import time
import statistics
from typing import Dict, List, Any, Optional
import logging
import re

logger = logging.getLogger(__name__)

class PerformanceAnalyzer:
    """Analyzes query performance and provides optimization recommendations"""
    
    def __init__(self):
        self.cost_weights = {
            'table_scan': 10,
            'index_scan': 3,
            'index_seek': 1,
            'nested_loop': 15,
            'hash_join': 8,
            'merge_join': 5,
            'sort': 12,
            'aggregation': 6
        }
    
    def analyze_performance(self, query: str, schema: Dict[str, Any], db_type: str, execution_plan: List[Dict]) -> Dict[str, Any]:
        """Analyze query performance based on execution plan and structure"""
        try:
            performance_metrics = {
                'estimated_cost': self._calculate_estimated_cost(query, schema, execution_plan),
                'complexity_factors': self._identify_complexity_factors(query),
                'resource_usage': self._estimate_resource_usage(query, schema),
                'scalability_assessment': self._assess_scalability(query, schema),
                'optimization_potential': self._assess_optimization_potential(query, execution_plan),
                'execution_plan_analysis': self._analyze_execution_plan(execution_plan, db_type)
            }
            
            # Calculate overall performance score (0-100, higher is better)
            performance_metrics['performance_score'] = self._calculate_performance_score(performance_metrics)
            
            return performance_metrics
            
        except Exception as e:
            logger.error(f"Performance analysis error: {str(e)}")
            return {
                'error': f'Failed to analyze performance: {str(e)}',
                'performance_score': 50  # Default middle score
            }
    
    def _calculate_estimated_cost(self, query: str, schema: Dict[str, Any], execution_plan: List[Dict]) -> Dict[str, Any]:
        """Calculate estimated query execution cost"""
        cost = 0
        query_upper = query.upper()
        
        # Base cost for query type
        if 'SELECT' in query_upper:
            cost += 10
        elif 'INSERT' in query_upper:
            cost += 15
        elif 'UPDATE' in query_upper:
            cost += 20
        elif 'DELETE' in query_upper:
            cost += 25
        
        # Cost for table scans
        tables_count = len(re.findall(r'FROM\s+(\w+)', query_upper))
        cost += tables_count * self.cost_weights['table_scan']
        
        # Cost for JOINs
        join_count = len(re.findall(r'\bJOIN\b', query_upper))
        cost += join_count * self.cost_weights['nested_loop']
        
        # Cost for subqueries
        subquery_count = query_upper.count('(SELECT')
        cost += subquery_count * 30
        
        # Cost for sorting (ORDER BY)
        if 'ORDER BY' in query_upper:
            cost += self.cost_weights['sort']
        
        # Cost for aggregations
        agg_functions = ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'GROUP BY']
        for func in agg_functions:
            if func in query_upper:
                cost += self.cost_weights['aggregation']
        
        # Adjust cost based on execution plan
        if execution_plan:
            plan_cost = self._extract_cost_from_plan(execution_plan)
            if plan_cost:
                cost = plan_cost
        
        return {
            'estimated_cost': cost,
            'cost_category': self._categorize_cost(cost),
            'cost_breakdown': {
                'base_operations': min(cost * 0.3, 100),
                'joins': min(join_count * 15, 200),
                'subqueries': min(subquery_count * 30, 300),
                'aggregations': min(len([f for f in agg_functions if f in query_upper]) * 10, 100)
            }
        }
    
    def _identify_complexity_factors(self, query: str) -> Dict[str, Any]:
        """Identify factors that contribute to query complexity"""
        query_upper = query.upper()
        
        factors = {
            'join_complexity': len(re.findall(r'\bJOIN\b', query_upper)),
            'subquery_depth': self._calculate_subquery_depth(query),
            'aggregation_complexity': len([f for f in ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN'] if f in query_upper]),
            'condition_complexity': self._analyze_condition_complexity(query),
            'window_functions': len(re.findall(r'\bOVER\s*\(', query_upper)),
            'cte_usage': len(re.findall(r'\bWITH\b', query_upper))
        }
        
        # Calculate overall complexity score
        complexity_score = (
            factors['join_complexity'] * 15 +
            factors['subquery_depth'] * 20 +
            factors['aggregation_complexity'] * 10 +
            factors['condition_complexity'] * 5 +
            factors['window_functions'] * 25 +
            factors['cte_usage'] * 15
        )
        
        factors['overall_complexity'] = min(complexity_score, 100)
        factors['complexity_level'] = self._categorize_complexity(complexity_score)
        
        return factors
    
    def _estimate_resource_usage(self, query: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate resource usage (CPU, memory, I/O)"""
        query_upper = query.upper()
        
        # Estimate CPU usage
        cpu_factors = {
            'joins': len(re.findall(r'\bJOIN\b', query_upper)) * 20,
            'sorting': 30 if 'ORDER BY' in query_upper else 0,
            'aggregations': len([f for f in ['COUNT', 'SUM', 'AVG'] if f in query_upper]) * 15,
            'functions': len(re.findall(r'\w+\(', query)) * 5
        }
        cpu_usage = min(sum(cpu_factors.values()), 100)
        
        # Estimate memory usage
        memory_factors = {
            'sorting': 40 if 'ORDER BY' in query_upper else 0,
            'grouping': 30 if 'GROUP BY' in query_upper else 0,
            'window_functions': len(re.findall(r'\bOVER\s*\(', query_upper)) * 25,
            'large_results': 20 if 'SELECT *' in query_upper and 'LIMIT' not in query_upper else 0
        }
        memory_usage = min(sum(memory_factors.values()), 100)
        
        # Estimate I/O usage
        io_factors = {
            'table_scans': len(re.findall(r'FROM\s+(\w+)', query_upper)) * 25,
            'joins': len(re.findall(r'\bJOIN\b', query_upper)) * 15,
            'subqueries': query_upper.count('(SELECT') * 20
        }
        io_usage = min(sum(io_factors.values()), 100)
        
        return {
            'cpu_usage': cpu_usage,
            'memory_usage': memory_usage,
            'io_usage': io_usage,
            'resource_factors': {
                'cpu_factors': cpu_factors,
                'memory_factors': memory_factors,
                'io_factors': io_factors
            }
        }
    
    def _assess_scalability(self, query: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Assess how the query will scale with data growth"""
        query_upper = query.upper()
        
        scalability_issues = []
        scalability_score = 100
        
        # Check for full table scans
        if 'WHERE' not in query_upper and 'SELECT' in query_upper:
            scalability_issues.append("No WHERE clause - will scan entire table")
            scalability_score -= 30
        
        # Check for missing LIMIT
        if 'SELECT' in query_upper and 'LIMIT' not in query_upper and 'TOP' not in query_upper:
            scalability_issues.append("No result limit - could return large datasets")
            scalability_score -= 20
        
        # Check for cartesian products
        if query_upper.count('FROM') > 0 and ',' in query and 'JOIN' not in query_upper:
            scalability_issues.append("Potential cartesian product")
            scalability_score -= 40
        
        # Check for inefficient LIKE patterns
        if re.search(r"LIKE\s+['\"]%", query_upper):
            scalability_issues.append("Leading wildcard in LIKE prevents index usage")
            scalability_score -= 25
        
        # Check for functions in WHERE clause
        if any(func in query_upper for func in ['UPPER(', 'LOWER(', 'SUBSTRING(']):
            scalability_issues.append("Functions in WHERE clause prevent index usage")
            scalability_score -= 20
        
        # Check for multiple OR conditions
        if query_upper.count(' OR ') > 3:
            scalability_issues.append("Multiple OR conditions may not use indexes efficiently")
            scalability_score -= 15
        
        scalability_score = max(scalability_score, 0)
        
        return {
            'scalability_score': scalability_score,
            'scalability_level': self._categorize_scalability(scalability_score),
            'issues': scalability_issues,
            'recommendations': self._generate_scalability_recommendations(scalability_issues)
        }
    
    def _assess_optimization_potential(self, query: str, execution_plan: List[Dict]) -> Dict[str, Any]:
        """Assess potential for query optimization"""
        optimization_opportunities = []
        potential_score = 0
        
        query_upper = query.upper()
        
        # Check for common optimization opportunities
        if 'SELECT *' in query_upper:
            optimization_opportunities.append("Replace SELECT * with specific columns")
            potential_score += 15
        
        if query_upper.count('(SELECT') > 0:
            optimization_opportunities.append("Consider converting subqueries to JOINs")
            potential_score += 25
        
        if ' OR ' in query_upper:
            optimization_opportunities.append("Consider using UNION instead of OR")
            potential_score += 20
        
        if 'ORDER BY' in query_upper and 'LIMIT' not in query_upper:
            optimization_opportunities.append("Add LIMIT clause to reduce sorting overhead")
            potential_score += 10
        
        if re.search(r'WHERE\s+.*\bLIKE\s+[\'"]%', query_upper):
            optimization_opportunities.append("Optimize LIKE patterns to use indexes")
            potential_score += 30
        
        # Check execution plan for optimization hints
        if execution_plan:
            plan_opportunities = self._analyze_plan_for_optimization(execution_plan)
            optimization_opportunities.extend(plan_opportunities)
            potential_score += len(plan_opportunities) * 15
        
        return {
            'optimization_score': min(potential_score, 100),
            'opportunities': optimization_opportunities,
            'priority_level': self._categorize_optimization_priority(potential_score)
        }
    
    def _analyze_execution_plan(self, execution_plan: List[Dict], db_type: str) -> Dict[str, Any]:
        """Analyze database execution plan"""
        if not execution_plan:
            return {'available': False, 'message': 'No execution plan available'}
        
        analysis = {
            'available': True,
            'operations': [],
            'bottlenecks': [],
            'recommendations': []
        }
        
        try:
            for step in execution_plan:
                if isinstance(step, dict):
                    # Extract operation type and cost
                    operation = self._extract_operation_info(step, db_type)
                    if operation:
                        analysis['operations'].append(operation)
                        
                        # Identify potential bottlenecks
                        if operation.get('cost', 0) > 1000:
                            analysis['bottlenecks'].append(f"High cost operation: {operation['type']}")
                        
                        if 'scan' in operation.get('type', '').lower():
                            analysis['bottlenecks'].append(f"Table scan detected: {operation['type']}")
            
            # Generate recommendations based on plan analysis
            analysis['recommendations'] = self._generate_plan_recommendations(analysis['operations'])
            
        except Exception as e:
            logger.error(f"Execution plan analysis error: {str(e)}")
            analysis['error'] = str(e)
        
        return analysis
    
    def _calculate_performance_score(self, metrics: Dict[str, Any]) -> int:
        """Calculate overall performance score (0-100, higher is better)"""
        try:
            base_score = 100
            
            # Deduct points for high cost
            estimated_cost = metrics.get('estimated_cost', {}).get('estimated_cost', 0)
            if estimated_cost > 100:
                base_score -= min((estimated_cost - 100) // 10, 40)
            
            # Deduct points for high complexity
            complexity = metrics.get('complexity_factors', {}).get('overall_complexity', 0)
            base_score -= min(complexity // 4, 25)
            
            # Deduct points for poor scalability
            scalability_score = metrics.get('scalability_assessment', {}).get('scalability_score', 100)
            base_score -= (100 - scalability_score) // 2
            
            return max(base_score, 0)
            
        except Exception:
            return 50  # Default middle score
    
    def compare_performance(self, original_metrics: Dict[str, Any], optimized_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Compare performance between original and optimized queries"""
        comparison = {
            'performance_improvement': {},
            'cost_reduction': {},
            'complexity_change': {},
            'overall_improvement': 'none'
        }
        
        try:
            # Compare performance scores
            orig_score = original_metrics.get('performance_score', 50)
            opt_score = optimized_metrics.get('performance_score', 50)
            score_improvement = opt_score - orig_score
            
            comparison['performance_improvement'] = {
                'original_score': orig_score,
                'optimized_score': opt_score,
                'improvement': score_improvement,
                'improvement_percentage': (score_improvement / orig_score * 100) if orig_score > 0 else 0
            }
            
            # Compare costs
            orig_cost = original_metrics.get('estimated_cost', {}).get('estimated_cost', 0)
            opt_cost = optimized_metrics.get('estimated_cost', {}).get('estimated_cost', 0)
            cost_reduction = orig_cost - opt_cost
            
            comparison['cost_reduction'] = {
                'original_cost': orig_cost,
                'optimized_cost': opt_cost,
                'reduction': cost_reduction,
                'reduction_percentage': (cost_reduction / orig_cost * 100) if orig_cost > 0 else 0
            }
            
            # Compare complexity
            orig_complexity = original_metrics.get('complexity_factors', {}).get('overall_complexity', 0)
            opt_complexity = optimized_metrics.get('complexity_factors', {}).get('overall_complexity', 0)
            complexity_reduction = orig_complexity - opt_complexity
            
            comparison['complexity_change'] = {
                'original_complexity': orig_complexity,
                'optimized_complexity': opt_complexity,
                'reduction': complexity_reduction
            }
            
            # Determine overall improvement
            if score_improvement > 10:
                comparison['overall_improvement'] = 'significant'
            elif score_improvement > 5:
                comparison['overall_improvement'] = 'moderate'
            elif score_improvement > 0:
                comparison['overall_improvement'] = 'minor'
            else:
                comparison['overall_improvement'] = 'none'
            
        except Exception as e:
            logger.error(f"Performance comparison error: {str(e)}")
            comparison['error'] = str(e)
        
        return comparison
    
    def generate_optimization_suggestions(self, query: str, schema: Dict[str, Any], db_type: str, 
                                        analysis: Dict[str, Any], execution_plan: List[Dict]) -> List[Dict[str, Any]]:
        """Generate specific optimization suggestions"""
        suggestions = []
        
        query_upper = query.upper()
        
        # Index suggestions
        if 'WHERE' in query_upper:
            suggestions.append({
                'type': 'indexing',
                'priority': 'high',
                'description': 'Add indexes on WHERE clause columns',
                'impact': 'Significant reduction in query execution time',
                'implementation': 'CREATE INDEX idx_column_name ON table_name (column_name)'
            })
        
        # SELECT * optimization
        if 'SELECT *' in query_upper:
            suggestions.append({
                'type': 'column_selection',
                'priority': 'medium',
                'description': 'Replace SELECT * with specific column names',
                'impact': 'Reduced data transfer and memory usage',
                'implementation': 'Specify only the columns you need in the SELECT clause'
            })
        
        # Subquery optimization
        if query_upper.count('(SELECT') > 0:
            suggestions.append({
                'type': 'subquery_optimization',
                'priority': 'high',
                'description': 'Convert correlated subqueries to JOINs',
                'impact': 'Improved execution efficiency and reduced CPU usage',
                'implementation': 'Rewrite subqueries as INNER/LEFT JOINs where possible'
            })
        
        # LIKE optimization
        if re.search(r"LIKE\s+['\"]%", query_upper):
            suggestions.append({
                'type': 'pattern_matching',
                'priority': 'high',
                'description': 'Optimize LIKE patterns to enable index usage',
                'impact': 'Dramatically improved search performance',
                'implementation': 'Use full-text search or restructure pattern matching'
            })
        
        # LIMIT clause
        if 'SELECT' in query_upper and 'LIMIT' not in query_upper and 'TOP' not in query_upper:
            suggestions.append({
                'type': 'result_limiting',
                'priority': 'medium',
                'description': 'Add LIMIT clause to control result set size',
                'impact': 'Reduced memory usage and faster response times',
                'implementation': 'Add LIMIT n clause to restrict the number of returned rows'
            })
        
        # OR to UNION optimization
        if query_upper.count(' OR ') > 2:
            suggestions.append({
                'type': 'logical_optimization',
                'priority': 'medium',
                'description': 'Consider replacing multiple OR conditions with UNION',
                'impact': 'Better index utilization and improved performance',
                'implementation': 'Split OR conditions into separate SELECT statements with UNION'
            })
        
        return suggestions
    
    def benchmark_query(self, query: str, db_manager, iterations: int = 3) -> Dict[str, Any]:
        """Benchmark query execution times"""
        execution_times = []
        errors = []
        
        for i in range(iterations):
            try:
                start_time = time.time()
                result = db_manager.execute_query(query)
                end_time = time.time()
                
                if result['success']:
                    execution_times.append((end_time - start_time) * 1000)  # Convert to milliseconds
                else:
                    errors.append(f"Iteration {i+1}: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                errors.append(f"Iteration {i+1}: {str(e)}")
        
        if execution_times:
            return {
                'success': True,
                'iterations': len(execution_times),
                'execution_times': execution_times,
                'average_time': statistics.mean(execution_times),
                'min_time': min(execution_times),
                'max_time': max(execution_times),
                'std_deviation': statistics.stdev(execution_times) if len(execution_times) > 1 else 0,
                'errors': errors
            }
        else:
            return {
                'success': False,
                'errors': errors,
                'message': 'All benchmark iterations failed'
            }
    
    def generate_comparison_summary(self, comparison_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary of query comparisons"""
        if not comparison_results:
            return {'message': 'No queries to compare'}
        
        # Find the best performing query
        best_query = min(comparison_results, 
                        key=lambda x: x.get('performance_metrics', {}).get('estimated_cost', {}).get('estimated_cost', float('inf')))
        
        # Calculate average metrics
        total_cost = sum(q.get('performance_metrics', {}).get('estimated_cost', {}).get('estimated_cost', 0) 
                        for q in comparison_results)
        avg_cost = total_cost / len(comparison_results)
        
        return {
            'total_queries': len(comparison_results),
            'best_performing': best_query.get('label', 'Unknown'),
            'average_cost': avg_cost,
            'cost_range': {
                'min': min(q.get('performance_metrics', {}).get('estimated_cost', {}).get('estimated_cost', 0) 
                          for q in comparison_results),
                'max': max(q.get('performance_metrics', {}).get('estimated_cost', {}).get('estimated_cost', 0) 
                          for q in comparison_results)
            }
        }
    
    def get_recommendation(self, comparison_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get recommendation for best query choice"""
        if not comparison_results:
            return {'message': 'No queries to analyze'}
        
        # Score each query based on multiple factors
        scored_queries = []
        
        for query_result in comparison_results:
            metrics = query_result.get('performance_metrics', {})
            cost = metrics.get('estimated_cost', {}).get('estimated_cost', 0)
            complexity = metrics.get('complexity_factors', {}).get('overall_complexity', 0)
            scalability = metrics.get('scalability_assessment', {}).get('scalability_score', 0)
            
            # Calculate composite score (lower is better for cost and complexity)
            score = (200 - cost) + (100 - complexity) + scalability
            
            scored_queries.append({
                'query': query_result,
                'composite_score': score,
                'reasoning': self._generate_query_reasoning(metrics)
            })
        
        # Sort by score (higher is better)
        scored_queries.sort(key=lambda x: x['composite_score'], reverse=True)
        
        best_query = scored_queries[0]
        
        return {
            'recommended_query': best_query['query']['label'],
            'reasoning': best_query['reasoning'],
            'all_scores': [(sq['query']['label'], sq['composite_score']) for sq in scored_queries]
        }
    
    def generate_benchmark_summary(self, benchmark_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary of benchmark results"""
        if not benchmark_results:
            return {'message': 'No benchmark results available'}
        
        successful_benchmarks = [br for br in benchmark_results if br.get('benchmark', {}).get('success', False)]
        
        if not successful_benchmarks:
            return {'message': 'All benchmarks failed'}
        
        # Find fastest query
        fastest_query = min(successful_benchmarks, 
                           key=lambda x: x.get('benchmark', {}).get('average_time', float('inf')))
        
        # Calculate performance statistics
        avg_times = [br.get('benchmark', {}).get('average_time', 0) for br in successful_benchmarks]
        
        return {
            'total_benchmarks': len(benchmark_results),
            'successful_benchmarks': len(successful_benchmarks),
            'fastest_query': fastest_query.get('label', 'Unknown'),
            'fastest_time': fastest_query.get('benchmark', {}).get('average_time', 0),
            'performance_spread': {
                'min_time': min(avg_times),
                'max_time': max(avg_times),
                'average_time': statistics.mean(avg_times),
                'std_deviation': statistics.stdev(avg_times) if len(avg_times) > 1 else 0
            }
        }
    
    # Helper methods
    def _categorize_cost(self, cost: float) -> str:
        if cost < 50:
            return 'low'
        elif cost < 150:
            return 'medium'
        elif cost < 300:
            return 'high'
        else:
            return 'very_high'
    
    def _categorize_complexity(self, complexity: float) -> str:
        if complexity < 30:
            return 'simple'
        elif complexity < 60:
            return 'moderate'
        elif complexity < 80:
            return 'complex'
        else:
            return 'very_complex'
    
    def _categorize_scalability(self, score: float) -> str:
        if score >= 80:
            return 'excellent'
        elif score >= 60:
            return 'good'
        elif score >= 40:
            return 'fair'
        else:
            return 'poor'
    
    def _categorize_optimization_priority(self, score: float) -> str:
        if score >= 50:
            return 'high'
        elif score >= 25:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_subquery_depth(self, query: str) -> int:
        depth = 0
        max_depth = 0
        
        for char in query:
            if char == '(':
                depth += 1
                max_depth = max(max_depth, depth)
            elif char == ')':
                depth -= 1
        
        return max_depth
    
    def _analyze_condition_complexity(self, query: str) -> int:
        query_upper = query.upper()
        complexity = 0
        
        # Count AND/OR conditions
        complexity += query_upper.count(' AND ') + query_upper.count(' OR ')
        
        # Count comparison operators
        complexity += len(re.findall(r'[<>=!]+', query))
        
        # Count IN clauses
        complexity += len(re.findall(r'\bIN\s*\(', query_upper))
        
        # Count LIKE patterns
        complexity += len(re.findall(r'\bLIKE\b', query_upper))
        
        return complexity
    
    def _extract_cost_from_plan(self, execution_plan: List[Dict]) -> Optional[float]:
        """Extract cost information from execution plan"""
        # This would need to be implemented based on specific database types
        # For now, return None to use estimated cost
        return None
    
    def _extract_operation_info(self, step: Dict, db_type: str) -> Optional[Dict[str, Any]]:
        """Extract operation information from execution plan step"""
        # This would need to be implemented based on specific database types
        return {
            'type': 'unknown',
            'cost': 0,
            'rows': 0
        }
    
    def _analyze_plan_for_optimization(self, execution_plan: List[Dict]) -> List[str]:
        """Analyze execution plan for optimization opportunities"""
        opportunities = []
        
        # This would analyze the actual execution plan structure
        # For now, return generic suggestions
        opportunities.append("Consider adding appropriate indexes")
        opportunities.append("Review JOIN order and conditions")
        
        return opportunities
    
    def _generate_plan_recommendations(self, operations: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on execution plan operations"""
        recommendations = []
        
        for op in operations:
            if 'scan' in op.get('type', '').lower():
                recommendations.append("Consider adding indexes to avoid table scans")
            elif 'sort' in op.get('type', '').lower():
                recommendations.append("Consider adding indexes to avoid sorting operations")
        
        return recommendations
    
    def _generate_scalability_recommendations(self, issues: List[str]) -> List[str]:
        """Generate recommendations based on scalability issues"""
        recommendations = []
        
        for issue in issues:
            if "WHERE clause" in issue:
                recommendations.append("Add appropriate WHERE clauses to filter data")
            elif "result limit" in issue:
                recommendations.append("Add LIMIT clause to control result set size")
            elif "cartesian product" in issue:
                recommendations.append("Use explicit JOINs instead of comma-separated tables")
            elif "wildcard" in issue:
                recommendations.append("Avoid leading wildcards in LIKE patterns")
            elif "functions" in issue:
                recommendations.append("Avoid functions in WHERE clauses or create functional indexes")
        
        return recommendations
    
    def _generate_query_reasoning(self, metrics: Dict[str, Any]) -> str:
        """Generate reasoning for query recommendation"""
        cost = metrics.get('estimated_cost', {}).get('estimated_cost', 0)
        complexity = metrics.get('complexity_factors', {}).get('overall_complexity', 0)
        scalability = metrics.get('scalability_assessment', {}).get('scalability_score', 0)
        
        reasoning_parts = []
        
        if cost < 50:
            reasoning_parts.append("low execution cost")
        elif cost > 200:
            reasoning_parts.append("high execution cost")
        
        if complexity < 30:
            reasoning_parts.append("simple structure")
        elif complexity > 70:
            reasoning_parts.append("complex structure")
        
        if scalability > 80:
            reasoning_parts.append("excellent scalability")
        elif scalability < 40:
            reasoning_parts.append("poor scalability")
        
        if reasoning_parts:
            return f"This query has {', '.join(reasoning_parts)}"
        else:
            return "Balanced performance characteristics"
