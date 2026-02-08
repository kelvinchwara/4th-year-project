import psutil
import time
import socket
from datetime import datetime

def get_system_metrics():
    """Get real-time system metrics"""
    try:
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_total = memory.total / (1024 ** 3)  # Convert to GB
        memory_used = memory.used / (1024 ** 3)  # Convert to GB
        
        # Disk usage
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        disk_total = disk.total / (1024 ** 3)  # Convert to GB
        disk_used = disk.used / (1024 ** 3)  # Convert to GB
        
        # Network latency (ping to localhost)
        try:
            start_time = time.time()
            socket.create_connection(("127.0.0.1", 80), timeout=1)
            end_time = time.time()
            network_latency = (end_time - start_time) * 1000  # Convert to ms
        except:
            network_latency = 0.0
        
        # Active processes
        active_processes = len(psutil.pids())
        
        return {
            'cpu_usage': round(cpu_percent, 2),
            'memory_usage': round(memory_percent, 2),
            'memory_total': round(memory_total, 2),
            'memory_used': round(memory_used, 2),
            'disk_usage': round(disk_percent, 2),
            'disk_total': round(disk_total, 2),
            'disk_used': round(disk_used, 2),
            'network_latency': round(network_latency, 2),
            'active_processes': active_processes,
            'timestamp': datetime.now()
        }
    except Exception as e:
        print(f"Error getting system metrics: {e}")
        return None


def save_system_metrics():
    """Save system metrics to database"""
    from detection.models import SystemMetrics
    
    metrics = get_system_metrics()
    if metrics:
        SystemMetrics.objects.create(
            cpu_usage=metrics['cpu_usage'],
            memory_usage=metrics['memory_usage'],
            memory_total=metrics['memory_total'],
            disk_usage=metrics['disk_usage'],
            disk_total=metrics['disk_total'],
            network_latency=metrics['network_latency'],
            active_processes=metrics['active_processes']
        )
        return metrics
    return None


def get_recent_metrics(hours=1):
    """Get system metrics from the last N hours"""
    from detection.models import SystemMetrics
    from django.utils import timezone
    from datetime import timedelta
    
    time_threshold = timezone.now() - timedelta(hours=hours)
    return SystemMetrics.objects.filter(timestamp__gte=time_threshold).order_by('-timestamp')


def get_average_metrics(hours=1):
    """Get average system metrics over the last N hours"""
    metrics = get_recent_metrics(hours)
    if not metrics:
        return None
    
    count = len(metrics)
    avg_cpu = sum(m.cpu_usage for m in metrics) / count
    avg_memory = sum(m.memory_usage for m in metrics) / count
    avg_disk = sum(m.disk_usage for m in metrics) / count
    avg_latency = sum(m.network_latency for m in metrics) / count
    
    return {
        'cpu_usage': round(avg_cpu, 2),
        'memory_usage': round(avg_memory, 2),
        'disk_usage': round(avg_disk, 2),
        'network_latency': round(avg_latency, 2),
        'count': count
    }