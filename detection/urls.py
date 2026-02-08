from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/detect', views.detect_audio, name='detect_audio'),
    path('api/detect-data', views.detect_audio_data, name='detect_audio_data'),
    path('api/logs', views.detection_logs, name='detection_logs'),
    path('api/statistics', views.statistics, name='statistics'),
    path('api/system-metrics', views.real_time_system_metrics, name='system_metrics'),
    path('api/system-metrics-history', views.system_metrics_history, name='system_metrics_history'),
    path('api/unread-alerts', views.unread_alerts, name='unread_alerts'),
    path('api/mark-alert-read', views.mark_alert_read, name='mark_alert_read'),
    path('api/acknowledge-alert', views.acknowledge_alert, name='acknowledge_alert'),
    path('api/reference-sounds', views.reference_sounds_status, name='reference_sounds'),
    path('insights', views.insights, name='insights'),
    path('status', views.system_status, name='status'),
]