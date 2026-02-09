"""
Standalone script to generate the audio classification model.
This doesn't require Django to be configured.
"""
import os
import numpy as np
import pickle
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Conv2D, Flatten, MaxPooling2D
from tensorflow.keras.optimizers import Adam

def create_model():
    """Create a CNN model for audio classification"""
    n_mfcc = 13
    max_pad_len = 130
    classes = ['elephant', 'lion', 'zebra', 'other']
    
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', padding='same', 
               input_shape=(n_mfcc, max_pad_len, 1)),
        MaxPooling2D((2, 2)),
        Dropout(0.3),
        
        Conv2D(64, (3, 3), activation='relu', padding='same'),
        MaxPooling2D((2, 2)),
        Dropout(0.3),
        
        Conv2D(128, (3, 3), activation='relu', padding='same'),
        MaxPooling2D((2, 2)),
        Dropout(0.3),
        
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.5),
        Dense(64, activation='relu'),
        Dense(len(classes), activation='softmax')
    ])
    
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model, classes, n_mfcc, max_pad_len

def generate_model():
    """Generate and save the audio classification model."""
    print("Generating audio classification model...")
    
    # Create model
    model, classes, n_mfcc, max_pad_len = create_model()
    
    # Create models directory
    model_dir = os.path.join(os.path.dirname(__file__), 'detection', 'models')
    os.makedirs(model_dir, exist_ok=True)
    
    # Save the model
    model_path = os.path.join(model_dir, 'audio_model.h5')
    model.save(model_path)
    print(f"✓ Model saved to {model_path}")
    
    # Save metadata
    metadata = {
        'classes': classes,
        'sample_rate': 22050,
        'n_mfcc': n_mfcc,
        'duration': 3.0
    }
    
    metadata_path = os.path.join(model_dir, 'audio_model_metadata.pkl')
    with open(metadata_path, 'wb') as f:
        pickle.dump(metadata, f)
    print(f"✓ Metadata saved to {metadata_path}")
    
    print("\n✓ Model generation complete!")
    print(f"  Model file: {model_path}")
    print(f"  Metadata file: {metadata_path}")
    print(f"  Classes: {classes}")
    
    return model_path, metadata_path

if __name__ == "__main__":
    try:
        generate_model()
        print("\nModel files generated successfully!")
    except Exception as e:
        print(f"Error generating model: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)