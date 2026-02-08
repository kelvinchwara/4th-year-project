import numpy as np
import librosa
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense, Dropout, Conv2D, Flatten, MaxPooling2D
from tensorflow.keras.optimizers import Adam
import os
import pickle

class AudioClassifier:
    def __init__(self, model_path=None):
        self.model_path = model_path
        self.model = None
        self.classes = ['elephant', 'lion', 'zebra', 'other']
        self.sample_rate = 22050
        self.n_mfcc = 13
        self.duration = 3  # seconds
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
    
    def extract_features(self, audio_path=None, audio_data=None):
        """Extract MFCC features from audio file or audio data"""
        try:
            if audio_path:
                # Load audio file
                y, sr = librosa.load(audio_path, sr=self.sample_rate, duration=self.duration)
            elif audio_data is not None:
                # Use provided audio data
                y = audio_data
                sr = self.sample_rate
            else:
                return None
            
            # Extract MFCC features
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc)
            
            # Normalize
            mfcc = librosa.util.normalize(mfcc)
            
            # Pad or truncate to fixed length
            max_pad_len = 130
            if mfcc.shape[1] < max_pad_len:
                pad_width = max_pad_len - mfcc.shape[1]
                mfcc = np.pad(mfcc, pad_width=((0, 0), (0, pad_width)), mode='constant')
            else:
                mfcc = mfcc[:, :max_pad_len]
            
            # Reshape for CNN (add channel dimension)
            mfcc = mfcc.reshape(mfcc.shape[0], mfcc.shape[1], 1)
            
            return mfcc
            
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None
    
    def create_model(self):
        """Create a CNN model for audio classification"""
        model = Sequential([
            Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=(self.n_mfcc, 130, 1)),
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
            Dense(len(self.classes), activation='softmax')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train_model(self, X_train, y_train, X_val=None, y_val=None, epochs=50, batch_size=32):
        """Train the model"""
        if self.model is None:
            self.model = self.create_model()
        
        callbacks = [
            tf.keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True),
            tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=5)
        ]
        
        validation_data = (X_val, y_val) if X_val is not None else None
        
        history = self.model.fit(
            X_train, y_train,
            validation_data=validation_data,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        return history
    
    def predict(self, audio_path=None, audio_data=None):
        """Predict the class of audio input"""
        if self.model is None:
            return None
        
        features = self.extract_features(audio_path, audio_data)
        if features is None:
            return None
        
        # Add batch dimension
        features = np.expand_dims(features, axis=0)
        
        # Get predictions
        predictions = self.model.predict(features, verbose=0)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = predictions[0][predicted_class_idx]
        
        result = {
            'class': self.classes[predicted_class_idx],
            'confidence': float(confidence),
            'all_probabilities': {self.classes[i]: float(predictions[0][i]) for i in range(len(self.classes))}
        }
        
        return result
    
    def save_model(self, path):
        """Save the trained model"""
        if self.model:
            self.model.save(path)
            
            # Save metadata
            metadata = {
                'classes': self.classes,
                'sample_rate': self.sample_rate,
                'n_mfcc': self.n_mfcc,
                'duration': self.duration
            }
            
            metadata_path = path.replace('.h5', '_metadata.pkl')
            with open(metadata_path, 'wb') as f:
                pickle.dump(metadata, f)
    
    def load_model(self, path):
        """Load a trained model"""
        self.model = load_model(path)
        self.model_path = path
        
        # Load metadata
        metadata_path = path.replace('.h5', '_metadata.pkl')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'rb') as f:
                metadata = pickle.load(f)
                self.classes = metadata.get('classes', self.classes)
                self.sample_rate = metadata.get('sample_rate', self.sample_rate)
                self.n_mfcc = metadata.get('n_mfcc', self.n_mfcc)
                self.duration = metadata.get('duration', self.duration)


def create_pretrained_model():
    """Create and save a pretrained model for demonstration"""
    classifier = AudioClassifier()
    model = classifier.create_model()
    
    # Save the model structure
    model_dir = '/workspace/bioacoustic_system/detection/models'
    os.makedirs(model_dir, exist_ok=True)
    
    model_path = os.path.join(model_dir, 'audio_model.h5')
    model.save(model_path)
    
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
    
    print(f"Model saved to {model_path}")
    return model_path


if __name__ == "__main__":
    # Create and save the model structure
    create_pretrained_model()
    print("Audio classifier model created successfully!")