"""
Script to generate the audio classification model and metadata.
Run this once to create the required model files.
"""
import os
import sys
import numpy as np
import pickle
import django

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bioacoustic_system.settings')
django.setup()

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from detection.models.audio_classifier import AudioClassifier

def generate_model():
    """Generate and save the audio classification model."""
    print("Generating audio classification model...")
    
    # Create classifier
    classifier = AudioClassifier()
    model = classifier.create_model()
    
    # Create models directory
    model_dir = os.path.join(os.path.dirname(__file__), 'detection', 'models')
    os.makedirs(model_dir, exist_ok=True)
    
    # Save the model
    model_path = os.path.join(model_dir, 'audio_model.h5')
    model.save(model_path)
    print(f"✓ Model saved to {model_path}")
    
    # Save metadata
    metadata = {
        'classes': classifier.classes,
        'sample_rate': classifier.sample_rate,
        'n_mfcc': classifier.n_mfcc,
        'duration': classifier.duration
    }
    
    metadata_path = os.path.join(model_dir, 'audio_model_metadata.pkl')
    with open(metadata_path, 'wb') as f:
        pickle.dump(metadata, f)
    print(f"✓ Metadata saved to {metadata_path}")
    
    print("\n✓ Model generation complete!")
    print(f"  Model file: {model_path}")
    print(f"  Metadata file: {metadata_path}")
    
    return model_path, metadata_path

if __name__ == "__main__":
    try:
        generate_model()
    except Exception as e:
        print(f"Error generating model: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)