from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import os
import numpy as np
from datetime import datetime
import librosa
import soundfile as sf
import tempfile
from io import BytesIO
from .models.audio_classifier import AudioClassifier
from .models.detection_log import DetectionLog, SecurityAlert
from .utils.sound_comparison import SoundComparator

# Initialize the classifier
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'audio_model.h5')
classifier = AudioClassifier(MODEL_PATH)

# Initialize sound comparator
sound_comparator = SoundComparator()

def home(request):
    """Home page with dashboard"""
    return render(request, 'detection/home_enhanced.html')

@csrf_exempt
@require_http_methods(["POST"])
def detect_audio(request):
    """Process uploaded audio file and classify"""
    try:
        if 'audio' not in request.FILES:
            return JsonResponse({'error': 'No audio file provided'}, status=400)
        
        audio_file = request.FILES['audio']
        
        # Save temporary audio file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
            for chunk in audio_file.chunks():
                tmp_file.write(chunk)
            tmp_file_path = tmp_file.name
        
        try:
            # Try to load audio using soundfile first (more reliable on Windows)
            import soundfile as sf
            y, sr = sf.read(tmp_file_path, sr=22050)
            
            # If stereo, convert to mono
            if len(y.shape) > 1:
                y = np.mean(y, axis=1)
            
            # Ensure correct length (3 seconds at 22050 Hz)
            target_length = 22050 * 3
            if len(y) < target_length:
                y = np.pad(y, (0, target_length - len(y)))
            else:
                y = y[:target_length]
        except Exception as e:
            # Fallback to librosa if soundfile fails
            try:
                y, sr = librosa.load(tmp_file_path, sr=22050, duration=3)
            except Exception as e2:
                # Clean up and return error
                os.unlink(tmp_file_path)
                return JsonResponse({'error': f'Failed to load audio: {str(e2)}'}, status=500)
        
        # Classify audio
        result = classifier.predict(audio_path=tmp_file_path)
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        if result is None:
            return JsonResponse({'error': 'Failed to process audio'}, status=500)
        
        # Compare with reference sounds
        comparison_result = sound_comparator.compare_with_references(y)
        
        # Determine if alert should be triggered
        # Alert if ML says 'other' OR if sound doesn't match any reference
        is_alert = result['class'] == 'other' or not comparison_result['is_match']
        
        # Log detection
        log = DetectionLog.objects.create(
            detected_class=result['class'],
            confidence=result['confidence'],
            is_alert=is_alert,
            timestamp=datetime.now()
        )
        
        # Create security alert if needed
        alert_id = None
        if is_alert:
            alert_type = 'suspicious_sound' if not comparison_result['is_match'] else 'unknown_animal'
            alert = SecurityAlert.objects.create(
                alert_type=alert_type,
                message=f"Suspicious acoustic signal detected. ML classification: {result['class']}, Sound match: {comparison_result['best_match']} ({comparison_result['similarity']:.2f})",
                confidence=result['confidence'],
                related_detection=log
            )
            alert_id = alert.id
        
        response_data = {
            'success': True,
            'class': result['class'],
            'confidence': result['confidence'],
            'all_probabilities': result['all_probabilities'],
            'is_alert': is_alert,
            'sound_comparison': comparison_result,
            'alert_id': alert_id,
            'message': f"{'SECURITY ALERT' if is_alert else 'Normal wildlife activity'}: {result['class'].upper()} detected"
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def detect_audio_data(request):
    """Process audio data sent as base64"""
    try:
        data = json.loads(request.body)
        audio_data_base64 = data.get('audio_data')
        
        if not audio_data_base64:
            return JsonResponse({'error': 'No audio data provided'}, status=400)
        
        # Decode base64 audio data
        import base64
        audio_bytes = base64.b64decode(audio_data_base64)
        
        # Write to temporary file and load
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_file_path = tmp_file.name
        
        try:
            # Load audio using soundfile first (more reliable)
            import soundfile as sf
            y, sr = sf.read(tmp_file_path, sr=22050)
            
            # If stereo, convert to mono
            if len(y.shape) > 1:
                y = np.mean(y, axis=1)
            
            # Ensure correct length (3 seconds at 22050 Hz)
            target_length = 22050 * 3
            if len(y) < target_length:
                y = np.pad(y, (0, target_length - len(y)))
            else:
                y = y[:target_length]
            
        except Exception as e:
            # Fallback to librosa if soundfile fails
            try:
                y, sr = librosa.load(tmp_file_path, sr=22050, duration=3)
            except Exception as e2:
                # Clean up and return error
                os.unlink(tmp_file_path)
                return JsonResponse({'error': f'Failed to load audio: {str(e2)}'}, status=500)
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        # Classify audio
        result = classifier.predict(audio_data=y)
        
        if result is None:
            return JsonResponse({'error': 'Failed to process audio'}, status=500)
        
        # Compare with reference sounds
        comparison_result = sound_comparator.compare_with_references(y)
        
        # Determine if alert should be triggered
        is_alert = result['class'] == 'other' or not comparison_result['is_match']
        
        # Log detection
        log = DetectionLog.objects.create(
            detected_class=result['class'],
            confidence=result['confidence'],
            is_alert=is_alert,
            timestamp=datetime.now()
        )
        
        # Create security alert if needed
        alert_id = None
        if is_alert:
            alert_type = 'suspicious_sound' if not comparison_result['is_match'] else 'unknown_animal'
            alert = SecurityAlert.objects.create(
                alert_type=alert_type,
                message=f"Suspicious acoustic signal detected. ML classification: {result['class']}, Sound match: {comparison_result['best_match']} ({comparison_result['similarity']:.2f})",
                confidence=result['confidence'],
                related_detection=log
            )
            alert_id = alert.id
        
        response_data = {
            'success': True,
            'class': result['class'],
            'confidence': result['confidence'],
            'all_probabilities': result['all_probabilities'],
            'is_alert': is_alert,
            'sound_comparison': comparison_result,
            'alert_id': alert_id,
            'message': f"{'SECURITY ALERT' if is_alert else 'Normal wildlife activity'}: {result['class'].upper()} detected"
        }
        
        return JsonResponse(response_data)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def detection_logs(request):
    """Get detection logs for dashboard"""
    logs = DetectionLog.objects.all().order_by('-timestamp')[:50]
    logs_data = [
        {
            'id': log.id,
            'class': log.detected_class,
            'confidence': log.confidence,
            'is_alert': log.is_alert,
            'timestamp': log.timestamp.isoformat()
        }
        for log in logs
    ]
    
    return JsonResponse({'logs': logs_data})

def statistics(request):
    """Get statistics for dashboard"""
    total_detections = DetectionLog.objects.count()
    alerts = DetectionLog.objects.filter(is_alert=True).count()
    normal_activities = total_detections - alerts
    
    # Class distribution
    class_counts = {}
    for cls in ['elephant', 'lion', 'zebra', 'other']:
        count = DetectionLog.objects.filter(detected_class=cls).count()
        class_counts[cls] = count
    
    # Recent detections (last hour)
    from django.utils import timezone
    from datetime import timedelta
    one_hour_ago = timezone.now() - timedelta(hours=1)
    recent_detections = DetectionLog.objects.filter(timestamp__gte=one_hour_ago).count()
    
    stats = {
        'total_detections': total_detections,
        'alerts': alerts,
        'normal_activities': normal_activities,
        'class_distribution': class_counts,
        'alert_rate': round((alerts / total_detections * 100) if total_detections > 0 else 0, 2),
        'recent_detections': recent_detections
    }
    
    return JsonResponse(stats)

def insights(request):
    """Insights page"""
    return render(request, 'detection/insights_enhanced.html')

def system_status(request):
    """System status page"""
    return render(request, 'detection/status_enhanced.html')

def real_time_system_metrics(request):
    """Get real-time system metrics"""
    from detection.utils import get_system_metrics
    
    metrics = get_system_metrics()
    if metrics:
        return JsonResponse({
            'success': True,
            'metrics': {
                'cpu_usage': metrics['cpu_usage'],
                'memory_usage': metrics['memory_usage'],
                'memory_used': metrics['memory_used'],
                'memory_total': metrics['memory_total'],
                'disk_usage': metrics['disk_usage'],
                'disk_used': metrics['disk_used'],
                'disk_total': metrics['disk_total'],
                'network_latency': metrics['network_latency'],
                'active_processes': metrics['active_processes']
            }
        })
    return JsonResponse({'success': False, 'error': 'Failed to get metrics'})

def system_metrics_history(request):
    """Get system metrics history"""
    from detection.utils import get_recent_metrics
    
    hours = int(request.GET.get('hours', 1))
    metrics = get_recent_metrics(hours)
    
    metrics_data = [
        {
            'timestamp': m.timestamp.isoformat(),
            'cpu_usage': m.cpu_usage,
            'memory_usage': m.memory_usage,
            'disk_usage': m.disk_usage,
            'network_latency': m.network_latency
        }
        for m in metrics
    ]
    
    return JsonResponse({'metrics': metrics_data})

def unread_alerts(request):
    """Get unread security alerts"""
    alerts = SecurityAlert.objects.filter(is_read=False).order_by('-timestamp')
    alerts_data = [
        {
            'id': alert.id,
            'type': alert.alert_type,
            'message': alert.message,
            'confidence': alert.confidence,
            'timestamp': alert.timestamp.isoformat()
        }
        for alert in alerts
    ]
    
    return JsonResponse({
        'count': alerts.count(),
        'alerts': alerts_data
    })

@csrf_exempt
@require_http_methods(["POST"])
def mark_alert_read(request):
    """Mark an alert as read"""
    try:
        data = json.loads(request.body)
        alert_id = data.get('alert_id')
        
        if alert_id:
            alert = SecurityAlert.objects.get(id=alert_id)
            alert.mark_as_read()
            return JsonResponse({'success': True})
        
        return JsonResponse({'success': False, 'error': 'Alert ID not provided'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def acknowledge_alert(request):
    """Acknowledge an alert"""
    try:
        data = json.loads(request.body)
        alert_id = data.get('alert_id')
        user = data.get('user', 'Anonymous')
        
        if alert_id:
            alert = SecurityAlert.objects.get(id=alert_id)
            alert.acknowledge(user)
            return JsonResponse({'success': True})
        
        return JsonResponse({'success': False, 'error': 'Alert ID not provided'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

def reference_sounds_status(request):
    """Get status of reference sounds"""
    status = {
        'elephant': os.path.exists(os.path.join(os.path.dirname(__file__), 'reference_sounds', 'elephant_reference.npy')),
        'lion': os.path.exists(os.path.join(os.path.dirname(__file__), 'reference_sounds', 'lion_reference.npy')),
        'zebra': os.path.exists(os.path.join(os.path.dirname(__file__), 'reference_sounds', 'zebra_reference.npy'))
    }
    return JsonResponse({'sounds_loaded': status})