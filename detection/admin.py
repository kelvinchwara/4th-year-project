from django.contrib import admin
from datetime import datetime
from .models import DetectionLog, SecurityAlert, SystemMetrics, CustomWildlifeSound

@admin.register(DetectionLog)
class DetectionLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'detected_class', 'confidence', 'is_alert']
    list_filter = ['detected_class', 'is_alert', 'timestamp']
    search_fields = ['detected_class']
    readonly_fields = ['timestamp']
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Detection Information', {
            'fields': ('detected_class', 'confidence', 'is_alert')
        }),
        ('Timestamp', {
            'fields': ('timestamp',)
        }),
    )
    
    def has_add_permission(self, request):
        return False  # Prevent manual addition through admin
    
    def has_change_permission(self, request, obj=None):
        return False  # Prevent manual changes


@admin.register(SecurityAlert)
class SecurityAlertAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'alert_type', 'confidence', 'is_read', 'is_acknowledged']
    list_filter = ['alert_type', 'is_read', 'is_acknowledged', 'timestamp']
    search_fields = ['alert_type', 'message']
    readonly_fields = ['timestamp', 'acknowledged_at']
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Alert Information', {
            'fields': ('alert_type', 'message', 'confidence', 'related_detection')
        }),
        ('Status', {
            'fields': ('is_read', 'is_acknowledged', 'acknowledged_by', 'acknowledged_at')
        }),
        ('Timestamp', {
            'fields': ('timestamp',)
        }),
    )
    
    actions = ['mark_as_read_action', 'acknowledge_alerts']
    
    def mark_as_read_action(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} alert(s) marked as read.')
    mark_as_read_action.short_description = "Mark selected alerts as read"
    
    def acknowledge_alerts(self, request, queryset):
        updated = queryset.update(
            is_read=True,
            is_acknowledged=True,
            acknowledged_by=request.user.username,
            acknowledged_at=datetime.now()
        )
        self.message_user(request, f'{updated} alert(s) acknowledged.')
    acknowledge_alerts.short_description = "Acknowledge selected alerts"


@admin.register(SystemMetrics)
class SystemMetricsAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'cpu_usage', 'memory_usage', 'disk_usage', 'network_latency']
    list_filter = ['timestamp']
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False