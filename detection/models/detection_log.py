from django.db import models
from datetime import datetime

class DetectionLog(models.Model):
    """Model to store audio detection logs"""
    
    CLASS_CHOICES = [
        ('elephant', 'Elephant'),
        ('lion', 'Lion'),
        ('zebra', 'Zebra'),
        ('other', 'Other/Suspicious'),
    ]
    
    detected_class = models.CharField(
        max_length=20,
        choices=CLASS_CHOICES,
        default='other'
    )
    confidence = models.FloatField()
    is_alert = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Detection Log'
        verbose_name_plural = 'Detection Logs'
    
    def __str__(self):
        alert_status = 'ALERT' if self.is_alert else 'Normal'
        return f"{self.timestamp} - {self.detected_class} ({alert_status})"


class SecurityAlert(models.Model):
    """Model to store security alerts that need acknowledgment"""
    
    ALERT_TYPES = [
        ('suspicious_sound', 'Suspicious Sound Detected'),
        ('unknown_animal', 'Unknown Animal Sound'),
        ('human_activity', 'Human Activity Detected'),
    ]
    
    alert_type = models.CharField(max_length=50, choices=ALERT_TYPES)
    message = models.TextField()
    confidence = models.FloatField()
    is_read = models.BooleanField(default=False)
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.CharField(max_length=100, blank=True, null=True)
    acknowledged_at = models.DateTimeField(blank=True, null=True)
    related_detection = models.ForeignKey(DetectionLog, on_delete=models.CASCADE, related_name='alerts')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Security Alert'
        verbose_name_plural = 'Security Alerts'
    
    def __str__(self):
        status = 'READ' if self.is_read else 'UNREAD'
        return f"{self.timestamp} - {self.alert_type} ({status})"
    
    def mark_as_read(self):
        self.is_read = True
        self.save()
    
    def acknowledge(self, user):
        self.is_read = True
        self.is_acknowledged = True
        self.acknowledged_by = user
        self.acknowledged_at = datetime.now()
        self.save()


class SystemMetrics(models.Model):
    """Model to store system performance metrics"""
    
    cpu_usage = models.FloatField()
    memory_usage = models.FloatField()
    memory_total = models.FloatField()
    disk_usage = models.FloatField()
    disk_total = models.FloatField()
    network_latency = models.FloatField()
    active_processes = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'System Metric'
        verbose_name_plural = 'System Metrics'
    
    def __str__(self):
        return f"{self.timestamp} - CPU: {self.cpu_usage}%, Memory: {self.memory_usage}%"


class CustomWildlifeSound(models.Model):
    """User-added wildlife reference sound for comparison and playback"""
    name = models.CharField(max_length=100)
    audio_file = models.FileField(upload_to='reference_sounds/custom/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Custom Wildlife Sound'
        verbose_name_plural = 'Custom Wildlife Sounds'

    def __str__(self):
        return self.name