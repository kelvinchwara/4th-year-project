import numpy as np
import librosa
import os

class SoundComparator:
    def __init__(self):
        self.reference_sounds = {}
        self.load_reference_sounds()
    
    def load_reference_sounds(self):
        """Load reference sounds for each animal"""
        # Reference data directory
        ref_dir = os.path.join(os.path.dirname(__file__), '..', 'reference_sounds')
        
        # Create directory if it doesn't exist
        os.makedirs(ref_dir, exist_ok=True)
        
        # Animal classes
        animals = ['elephant', 'lion', 'zebra']
        
        for animal in animals:
            ref_file = os.path.join(ref_dir, f'{animal}_reference.npy')
            if os.path.exists(ref_file):
                self.reference_sounds[animal] = np.load(ref_file, allow_pickle=True)
            else:
                # Generate synthetic reference sounds for demonstration
                self.generate_reference_sound(animal, ref_file)
    
    def generate_reference_sound(self, animal, save_path):
        """Generate synthetic reference sound for an animal"""
        sample_rate = 22050
        duration = 3.0
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        if animal == 'elephant':
            # Low frequency rumble
            frequency = 20  # Hz
            sound = 0.5 * np.sin(2 * np.pi * frequency * t)
            # Add harmonics
            for i in range(2, 5):
                sound += 0.3 * np.sin(2 * np.pi * frequency * i * t)
            # Add some noise
            sound += 0.1 * np.random.normal(0, 1, len(t))
        
        elif animal == 'lion':
            # Low to medium frequency roar
            frequency = 100  # Hz
            sound = 0.5 * np.sin(2 * np.pi * frequency * t)
            # Add frequency modulation
            sound *= (1 + 0.3 * np.sin(2 * np.pi * 2 * t))
            # Add harmonics
            for i in range(2, 4):
                sound += 0.2 * np.sin(2 * np.pi * frequency * i * t)
            # Add some noise
            sound += 0.15 * np.random.normal(0, 1, len(t))
        
        elif animal == 'zebra':
            # Higher frequency bark-like sound
            frequency = 300  # Hz
            sound = 0.4 * np.sin(2 * np.pi * frequency * t)
            # Add chirp-like modulation
            sound *= (1 + 0.5 * np.sin(2 * np.pi * 10 * t))
            # Add harmonics
            for i in range(2, 3):
                sound += 0.1 * np.sin(2 * np.pi * frequency * i * t)
            # Add some noise
            sound += 0.2 * np.random.normal(0, 1, len(t))
        
        # Normalize
        sound = sound / np.max(np.abs(sound))
        
        # Extract MFCC features
        mfcc = librosa.feature.mfcc(y=sound, sr=sample_rate, n_mfcc=13)
        mfcc = librosa.util.normalize(mfcc)
        
        # Pad to fixed length
        max_pad_len = 130
        if mfcc.shape[1] < max_pad_len:
            pad_width = max_pad_len - mfcc.shape[1]
            mfcc = np.pad(mfcc, pad_width=((0, 0), (0, pad_width)), mode='constant')
        else:
            mfcc = mfcc[:, :max_pad_len]
        
        # Save reference
        np.save(save_path, mfcc)
        self.reference_sounds[animal] = mfcc
    
    def compare_with_references(self, audio_data, custom_refs=None):
        """Compare audio data with reference sounds (built-in + optional custom).
        custom_refs: list of (name, mfcc_array) for user-added sounds.
        If no reference matches above threshold, is_match is False -> triggers alert."""
        sample_rate = 22050
        n_mfcc = 13
        max_pad_len = 130
        threshold = 0.7

        all_refs = dict(self.reference_sounds)
        if custom_refs:
            for name, ref_mfcc in custom_refs:
                all_refs[name] = ref_mfcc

        try:
            mfcc = librosa.feature.mfcc(y=audio_data, sr=sample_rate, n_mfcc=n_mfcc)
            mfcc = librosa.util.normalize(mfcc)
            if mfcc.shape[1] < max_pad_len:
                pad_width = max_pad_len - mfcc.shape[1]
                mfcc = np.pad(mfcc, pad_width=((0, 0), (0, pad_width)), mode='constant')
            else:
                mfcc = mfcc[:, :max_pad_len]

            similarities = {}
            for name, ref_mfcc in all_refs.items():
                sim = np.dot(mfcc.flatten(), ref_mfcc.flatten()) / (
                    np.linalg.norm(mfcc.flatten()) * np.linalg.norm(ref_mfcc.flatten()) + 1e-10
                )
                similarities[name] = float(sim)

            best_match = max(similarities, key=similarities.get)
            best_similarity = similarities[best_match]
            is_match = best_similarity >= threshold

            return {
                'best_match': best_match,
                'similarity': best_similarity,
                'is_match': is_match,
                'all_similarities': similarities,
                'threshold': threshold
            }
        except Exception as e:
            print(f"Error comparing sounds: {e}")
            return {
                'best_match': 'other',
                'similarity': 0.0,
                'is_match': False,
                'all_similarities': {},
                'threshold': threshold
            }

    @staticmethod
    def generate_builtin_audio(animal):
        """Generate raw audio (numpy) for built-in animal (elephant, lion, zebra). For playback."""
        sample_rate = 22050
        duration = 3.0
        t = np.linspace(0, duration, int(sample_rate * duration))

        if animal == 'elephant':
            frequency = 20
            sound = 0.5 * np.sin(2 * np.pi * frequency * t)
            for i in range(2, 5):
                sound += 0.3 * np.sin(2 * np.pi * frequency * i * t)
            sound += 0.1 * np.random.normal(0, 1, len(t))
        elif animal == 'lion':
            frequency = 100
            sound = 0.5 * np.sin(2 * np.pi * frequency * t)
            sound *= (1 + 0.3 * np.sin(2 * np.pi * 2 * t))
            for i in range(2, 4):
                sound += 0.2 * np.sin(2 * np.pi * frequency * i * t)
            sound += 0.15 * np.random.normal(0, 1, len(t))
        elif animal == 'zebra':
            frequency = 300
            sound = 0.4 * np.sin(2 * np.pi * frequency * t)
            sound *= (1 + 0.5 * np.sin(2 * np.pi * 10 * t))
            for i in range(2, 3):
                sound += 0.1 * np.sin(2 * np.pi * frequency * i * t)
            sound += 0.2 * np.random.normal(0, 1, len(t))
        else:
            return None, sample_rate

        sound = sound / (np.max(np.abs(sound)) + 1e-10)
        return sound.astype(np.float32), sample_rate


def create_sample_audio_files():
    """Create sample audio files for testing"""
    import soundfile as sf
    from detection.utils.sound_comparison import SoundComparator
    
    ref_dir = os.path.join(os.path.dirname(__file__), '..', 'reference_sounds')
    os.makedirs(ref_dir, exist_ok=True)
    
    comparator = SoundComparator()
    
    animals = ['elephant', 'lion', 'zebra']
    sample_rate = 22050
    duration = 3.0
    
    for animal in animals:
        # Generate audio
        comparator.generate_reference_sound(animal, os.path.join(ref_dir, f'{animal}_reference.npy'))
        
        # Create WAV file for reference
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        if animal == 'elephant':
            frequency = 20
            sound = 0.5 * np.sin(2 * np.pi * frequency * t)
            for i in range(2, 5):
                sound += 0.3 * np.sin(2 * np.pi * frequency * i * t)
            sound += 0.1 * np.random.normal(0, 1, len(t))
        
        elif animal == 'lion':
            frequency = 100
            sound = 0.5 * np.sin(2 * np.pi * frequency * t)
            sound *= (1 + 0.3 * np.sin(2 * np.pi * 2 * t))
            for i in range(2, 4):
                sound += 0.2 * np.sin(2 * np.pi * frequency * i * t)
            sound += 0.15 * np.random.normal(0, 1, len(t))
        
        elif animal == 'zebra':
            frequency = 300
            sound = 0.4 * np.sin(2 * np.pi * frequency * t)
            sound *= (1 + 0.5 * np.sin(2 * np.pi * 10 * t))
            for i in range(2, 3):
                sound += 0.1 * np.sin(2 * np.pi * frequency * i * t)
            sound += 0.2 * np.random.normal(0, 1, len(t))
        
        sound = sound / np.max(np.abs(sound))
        sf.write(os.path.join(ref_dir, f'{animal}_sample.wav'), sound, sample_rate)
        print(f"Created {animal} sample audio file")


if __name__ == "__main__":
    create_sample_audio_files()