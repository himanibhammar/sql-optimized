"""
Performance Monitoring System

This module provides performance monitoring capabilities including:
- Timing decorators for different operations
- Metrics collection and aggregation
- Performance analysis and reporting
"""

import time
import threading
from typing import Dict, Any, Callable, Optional
from functools import wraps
from collections import defaultdict, deque
import json

class PerformanceMonitor:
    """
    Thread-safe performance monitoring system.
    
    Features:
    - Operation timing
    - Metrics collection
    - Performance statistics
    - Real-time monitoring
    """
    
    def __init__(self):
        self.metrics = defaultdict(list)
        self.counters = defaultdict(int)
        self.timers = {}
        self.lock = threading.RLock()
        self.max_history = 1000  # Keep last 1000 measurements
    
    def time_operation(self, operation_name: str):
        """
        Decorator to time an operation.
        
        Args:
            operation_name: Name of the operation to track
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    duration = time.time() - start_time
                    self.record_metric(operation_name, duration)
            return wrapper
        return decorator
    
    def record_metric(self, name: str, value: float, metadata: Optional[Dict[str, Any]] = None):
        """
        Record a performance metric.
        
        Args:
            name: Metric name
            value: Metric value
            metadata: Optional metadata
        """
        with self.lock:
            metric_data = {
                'value': value,
                'timestamp': time.time(),
                'metadata': metadata or {}
            }
            
            self.metrics[name].append(metric_data)
            
            # Keep only the last max_history measurements
            if len(self.metrics[name]) > self.max_history:
                self.metrics[name] = self.metrics[name][-self.max_history:]
    
    def increment_counter(self, name: str, value: int = 1):
        """
        Increment a counter metric.
        
        Args:
            name: Counter name
            value: Value to increment by
        """
        with self.lock:
            self.counters[name] += value
    
    def start_timer(self, name: str) -> str:
        """
        Start a named timer.
        
        Args:
            name: Timer name
            
        Returns:
            Timer ID for stopping the timer
        """
        timer_id = f"{name}_{int(time.time() * 1000000)}"
        with self.lock:
            self.timers[timer_id] = time.time()
        return timer_id
    
    def stop_timer(self, timer_id: str) -> Optional[float]:
        """
        Stop a named timer and record the duration.
        
        Args:
            timer_id: Timer ID returned by start_timer
            
        Returns:
            Duration in seconds or None if timer not found
        """
        with self.lock:
            if timer_id in self.timers:
                duration = time.time() - self.timers[timer_id]
                del self.timers[timer_id]
                
                # Extract operation name from timer_id
                operation_name = timer_id.rsplit('_', 1)[0]
                self.record_metric(operation_name, duration)
                
                return duration
        return None
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all metrics.
        
        Returns:
            Dictionary with metric summaries
        """
        with self.lock:
            summary = {}
            
            for name, values in self.metrics.items():
                if not values:
                    continue
                
                metric_values = [v['value'] for v in values]
                summary[name] = {
                    'count': len(metric_values),
                    'min': min(metric_values),
                    'max': max(metric_values),
                    'avg': sum(metric_values) / len(metric_values),
                    'total': sum(metric_values),
                    'latest': metric_values[-1] if metric_values else 0
                }
            
            # Add counter metrics
            for name, value in self.counters.items():
                summary[f"{name}_count"] = value
            
            return summary
    
    def get_operation_stats(self, operation_name: str) -> Optional[Dict[str, Any]]:
        """
        Get statistics for a specific operation.
        
        Args:
            operation_name: Name of the operation
            
        Returns:
            Statistics dictionary or None if no data
        """
        with self.lock:
            if operation_name not in self.metrics or not self.metrics[operation_name]:
                return None
            
            values = [v['value'] for v in self.metrics[operation_name]]
            
            return {
                'operation': operation_name,
                'count': len(values),
                'min': min(values),
                'max': max(values),
                'avg': sum(values) / len(values),
                'total': sum(values),
                'latest': values[-1]
            }
    
    def get_recent_metrics(self, operation_name: str, limit: int = 10) -> list:
        """
        Get recent metric values for an operation.
        
        Args:
            operation_name: Name of the operation
            limit: Maximum number of recent values to return
            
        Returns:
            List of recent metric values
        """
        with self.lock:
            if operation_name not in self.metrics:
                return []
            
            return self.metrics[operation_name][-limit:]
    
    def clear_metrics(self, operation_name: Optional[str] = None):
        """
        Clear metrics for an operation or all operations.
        
        Args:
            operation_name: Specific operation to clear, or None for all
        """
        with self.lock:
            if operation_name:
                if operation_name in self.metrics:
                    del self.metrics[operation_name]
                if operation_name in self.counters:
                    del self.counters[operation_name]
            else:
                self.metrics.clear()
                self.counters.clear()
                self.timers.clear()
    
    def export_metrics(self) -> str:
        """
        Export all metrics as JSON.
        
        Returns:
            JSON string of all metrics
        """
        with self.lock:
            export_data = {
                'metrics': dict(self.metrics),
                'counters': dict(self.counters),
                'summary': self.get_metrics_summary()
            }
            return json.dumps(export_data, indent=2)

# Global performance monitor instance
performance_monitor = PerformanceMonitor()

# Convenience decorators
def time_query_generation(func: Callable) -> Callable:
    """Decorator to time query generation operations."""
    return performance_monitor.time_operation('query_generation')(func)

def time_query_optimization(func: Callable) -> Callable:
    """Decorator to time query optimization operations."""
    return performance_monitor.time_operation('query_optimization')(func)

def time_database_operation(func: Callable) -> Callable:
    """Decorator to time database operations."""
    return performance_monitor.time_operation('database_operation')(func)

def time_rag_operation(func: Callable) -> Callable:
    """Decorator to time RAG operations."""
    return performance_monitor.time_operation('rag_operation')(func)
