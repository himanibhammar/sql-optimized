"""
Performance Monitoring API Routes

This module provides API endpoints for performance monitoring and metrics collection.
"""

from flask import Blueprint, jsonify, request
from backend.utils.performance_monitor import performance_monitor
from backend.utils.cache import query_cache
import json
import time

performance_bp = Blueprint('performance', __name__)

@performance_bp.route('/metrics', methods=['GET'])
def get_metrics():
    """
    Get performance metrics summary.
    
    Returns:
        JSON response with performance metrics
    """
    try:
        metrics = performance_monitor.get_metrics_summary()
        cache_stats = query_cache.get_stats()
        
        return jsonify({
            'success': True,
            'performance_metrics': metrics,
            'cache_stats': cache_stats,
            'timestamp': time.time()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/metrics/operation/<operation_name>', methods=['GET'])
def get_operation_metrics(operation_name):
    """
    Get metrics for a specific operation.
    
    Args:
        operation_name: Name of the operation
        
    Returns:
        JSON response with operation metrics
    """
    try:
        stats = performance_monitor.get_operation_stats(operation_name)
        
        if stats is None:
            return jsonify({
                'success': False,
                'error': f'No metrics found for operation: {operation_name}'
            }), 404
        
        return jsonify({
            'success': True,
            'operation': operation_name,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/metrics/recent/<operation_name>', methods=['GET'])
def get_recent_metrics(operation_name):
    """
    Get recent metrics for a specific operation.
    
    Args:
        operation_name: Name of the operation
        
    Returns:
        JSON response with recent metrics
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        recent_metrics = performance_monitor.get_recent_metrics(operation_name, limit)
        
        return jsonify({
            'success': True,
            'operation': operation_name,
            'recent_metrics': recent_metrics,
            'limit': limit
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/metrics/clear', methods=['POST'])
def clear_metrics():
    """
    Clear performance metrics.
    
    Body:
        operation_name (optional): Specific operation to clear, or all if not provided
        
    Returns:
        JSON response confirming clearing
    """
    try:
        data = request.get_json() or {}
        operation_name = data.get('operation_name')
        
        performance_monitor.clear_metrics(operation_name)
        
        message = f'Cleared metrics for operation: {operation_name}' if operation_name else 'Cleared all metrics'
        
        return jsonify({
            'success': True,
            'message': message
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/cache/stats', methods=['GET'])
def get_cache_stats():
    """
    Get cache statistics.
    
    Returns:
        JSON response with cache statistics
    """
    try:
        stats = query_cache.get_stats()
        
        return jsonify({
            'success': True,
            'cache_stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/cache/clear', methods=['POST'])
def clear_cache():
    """
    Clear the query cache.
    
    Returns:
        JSON response confirming cache clearing
    """
    try:
        query_cache.clear()
        
        return jsonify({
            'success': True,
            'message': 'Cache cleared successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/cache/entries', methods=['GET'])
def get_cache_entries():
    """
    Get all cache entries (for debugging).
    
    Returns:
        JSON response with cache entries
    """
    try:
        entries = query_cache.get_entries()
        
        return jsonify({
            'success': True,
            'cache_entries': entries,
            'count': len(entries)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/export', methods=['GET'])
def export_metrics():
    """
    Export all metrics as JSON.
    
    Returns:
        JSON response with all metrics
    """
    try:
        metrics_json = performance_monitor.export_metrics()
        
        return jsonify({
            'success': True,
            'metrics': json.loads(metrics_json)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@performance_bp.route('/health', methods=['GET'])
def health_check():
    """
    Check performance monitoring system health.
    
    Returns:
        JSON response with system health status
    """
    try:
        # Basic health checks
        metrics_count = len(performance_monitor.metrics)
        cache_size = len(query_cache.cache)
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'metrics_tracked': metrics_count,
            'cache_size': cache_size,
            'timestamp': time.time()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'unhealthy',
            'error': str(e)
        }), 500
