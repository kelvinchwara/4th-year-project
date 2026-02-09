# Wildlife Bioacoustic Detection System - VS Code Setup Guide

## Overview
This is a Django-based wildlife bioacoustic detection system that uses machine learning to classify animal sounds from audio recordings. The system can detect elephants, lions, zebras, and identify suspicious sounds.

## Prerequisites

### Required Software
- **Python 3.11** or higher
- **Git**
- **VS Code** (recommended IDE)
- **Virtual Environment** (venv)

### Optional but Recommended
- **Git Extension** for VS Code
- **Python Extension** for VS Code
- **Django Extension** for VS Code

---

## Quick Start Guide

### 1. Clone the Repository
```bash
git clone https://github.com/kelvinchwara/4th-year-project.git
cd 4th-year-project
```

### 2. Create Virtual Environment
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\activate

# Windows (Command Prompt)
python -m venv venv
venv\Scripts\activate.bat

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- Django 5.2+
- TensorFlow/Keras
- Librosa (audio processing)
- NumPy, SciPy
- Soundfile
- psutil (system monitoring)

### 4. Run Database Migrations
```bash
python manage.py migrate
```

### 5. Create Superuser (Optional)
```bash
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

### 6. Run the Development Server
```bash
python manage.py runserver
```

The application will be available at: **http://localhost:8000**

---

## VS Code Setup Instructions

### 1. Install VS Code Extensions
Open VS Code and install these extensions:
- **Python** (by Microsoft)
- **Django** (by Baptiste Darthenay)
- **GitLens** (by GitKraken)
- **Prettier** (by Prettier)

### 2. Open Project in VS Code
```bash
# From your terminal
code .
```

### 3. Select Python Interpreter
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type "Python: Select Interpreter"
3. Choose the virtual environment interpreter (venv)

### 4. Debug Configuration
The project includes a pre-configured `.vscode/launch.json` file for debugging.

**To debug Django:**
1. Press `F5` or click "Run and Debug" in the left sidebar
2. Select "Python: Django"
3. The server will start in debug mode

**To use Django Shell:**
1. Press `F5`
2. Select "Python: Django Shell"

---

## Project Structure

```
4th-year-project/
├── bioacoustic_system/          # Django project settings
│   ├── settings.py              # Project configuration
│   ├── urls.py                  # Main URL routing
│   └── wsgi.py                  # WSGI configuration
├── detection/                   # Main Django app
│   ├── models/                  # Database models
│   │   ├── detection_log.py     # Detection logs, alerts, metrics
│   │   ├── audio_classifier.py  # ML model wrapper
│   │   └── __init__.py
│   ├── views.py                 # View functions
│   ├── urls.py                  # App URL routing
│   ├── utils/                   # Utility functions
│   │   ├── sound_comparison.py  # Audio comparison logic
│   │   └── system_monitor.py    # System monitoring
│   ├── templates/               # HTML templates
│   ├── reference_sounds/        # Reference audio files
│   └── models/                  # ML model files
│       ├── audio_model.h5       # Trained model
│       └── audio_model_metadata.pkl
├── media/                       # User uploaded files
├── db.sqlite3                   # SQLite database
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
└── .gitignore                   # Git ignore rules
```

---

## Available Commands

### Django Management Commands
```bash
# Run development server
python manage.py runserver

# Run server on different port
python manage.py runserver 8080

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic
```

### Custom Scripts
```bash
# Generate/recreate ML model (if needed)
python create_model_standalone.py

# Generate reference sound files
python -c "from detection.utils.sound_comparison import create_sample_audio_files; create_sample_audio_files()"
```

---

## Features

### 1. Audio Classification
- Upload audio files for classification
- Real-time detection using ML model
- Supports .wav, .mp3, .ogg formats

### 2. Dashboard
- Real-time detection logs
- Statistics and insights
- Security alerts management

### 3. Sound Comparison
- Compare with reference sounds
- Detect anomalies
- Custom sound library support

### 4. System Monitoring
- CPU, memory, disk usage
- Network latency tracking
- Active process monitoring

---

## Troubleshooting

### Issue: ModuleNotFoundError
**Solution:** Activate virtual environment and install dependencies
```bash
pip install -r requirements.txt
```

### Issue: Database locked
**Solution:** Delete the database and run migrations again
```bash
rm db.sqlite3
python manage.py migrate
```

### Issue: Model not found
**Solution:** Generate the model files
```bash
python create_model_standalone.py
```

### Issue: Port already in use
**Solution:** Run server on different port
```bash
python manage.py runserver 8080
```

### Issue: TensorFlow CUDA warnings
**Solution:** These are normal for CPU-only systems. The app will work fine without GPU.

---

## API Endpoints

### Public Endpoints
- `GET /` - Main dashboard
- `GET /insights` - Insights page
- `GET /status` - System status page

### API Endpoints
- `POST /api/detect` - Upload and classify audio
- `POST /api/detect-data` - Classify base64 audio data
- `GET /api/logs` - Get detection logs
- `GET /api/statistics` - Get system statistics
- `GET /api/system-metrics` - Get real-time metrics
- `GET /api/unread-alerts` - Get unread security alerts
- `POST /api/mark-alert-read` - Mark alert as read
- `POST /api/acknowledge-alert` - Acknowledge alert
- `GET /api/reference-sounds` - Get reference sounds status

---

## Development Tips

### 1. Hot Reloading
Django's development server automatically reloads when you save changes.

### 2. Database Access
Use Django shell to interact with the database:
```bash
python manage.py shell
```

Example:
```python
from detection.models.detection_log import DetectionLog, SecurityAlert
logs = DetectionLog.objects.all()
print(logs)
```

### 3. View Debugging
Add print statements in views.py to debug, or use VS Code debugger.

### 4. Static Files
Static files are served automatically in development.

---

## Production Deployment

### Security Checklist
- [ ] Change `SECRET_KEY` in settings.py
- [ ] Set `DEBUG = False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use PostgreSQL instead of SQLite
- [ ] Configure proper static files serving
- [ ] Set up environment variables
- [ ] Use HTTPS
- [ ] Configure firewall rules

### Deployment Options
- **Heroku**: Easy deployment with PostgreSQL
- **AWS EC2**: Full control, requires setup
- **DigitalOcean**: Good balance of control and ease
- **Render**: Modern, simple deployment

---

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Django documentation: https://docs.djangoproject.com/
3. Check TensorFlow documentation: https://www.tensorflow.org/guide

---

## License

This project is part of a 4th-year academic project.

---

## Acknowledgments

- Django Framework
- TensorFlow/Keras
- Librosa for audio processing
- Bootstrap for UI components
- Font Awesome for icons