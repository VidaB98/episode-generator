"""
Audio processing utilities for transcription, pitch detection, and correction.
"""

import numpy as np
import librosa
import soundfile as sf
from scipy import signal
from typing import List, Dict, Tuple, Optional
import speech_recognition as sr
from pydub import AudioSegment
import tempfile
import os


class AudioProcessor:
    """Handles audio transcription, analysis, and pitch correction."""
    
    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate
        self.recognizer = sr.Recognizer()
    
    def load_audio(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """
        Load audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Tuple of (audio data, sample rate)
        """
        audio, sr = librosa.load(audio_path, sr=self.sample_rate)
        return audio, sr
    
    def transcribe_speech(self, audio_path: str) -> List[Dict]:
        """
        Transcribe speech from audio file using speech recognition.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of transcription segments with timestamps
        """
        try:
            # Convert to WAV if needed
            audio = AudioSegment.from_file(audio_path)
            wav_path = audio_path.replace(os.path.splitext(audio_path)[1], '.wav')
            audio.export(wav_path, format='wav')
            
            with sr.AudioFile(wav_path) as source:
                audio_data = self.recognizer.record(source)
                
            try:
                text = self.recognizer.recognize_google(audio_data)
                
                # Simple word-level segmentation (approximate timestamps)
                words = text.split()
                duration = librosa.get_duration(path=audio_path)
                time_per_word = duration / len(words) if words else 0
                
                segments = []
                for i, word in enumerate(words):
                    segments.append({
                        'word': word,
                        'start': i * time_per_word,
                        'end': (i + 1) * time_per_word,
                        'confidence': 1.0
                    })
                
                return segments
                
            except sr.UnknownValueError:
                print("Speech recognition could not understand audio")
                return []
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
                return []
                
        except Exception as e:
            print(f"Error transcribing speech: {e}")
            return []
    
    def detect_pitch(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """
        Detect pitch (fundamental frequency) from audio.
        
        Args:
            audio: Audio data
            sr: Sample rate
            
        Returns:
            Array of pitch values (in Hz) over time
        """
        pitches, magnitudes = librosa.piptrack(y=audio, sr=sr)
        
        # Extract the pitch with highest magnitude at each time frame
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            pitch_values.append(pitch)
        
        return np.array(pitch_values)
    
    def shift_pitch(self, audio: np.ndarray, sr: int, semitones: float) -> np.ndarray:
        """
        Shift pitch of audio by specified semitones.
        
        Args:
            audio: Audio data
            sr: Sample rate
            semitones: Number of semitones to shift (positive = higher, negative = lower)
            
        Returns:
            Pitch-shifted audio
        """
        return librosa.effects.pitch_shift(audio, sr=sr, n_steps=semitones)
    
    def match_pitch(self, source_audio: np.ndarray, target_pitch: float, 
                    source_sr: int) -> np.ndarray:
        """
        Match the pitch of source audio to a target pitch.
        
        Args:
            source_audio: Audio to modify
            target_pitch: Target pitch in Hz
            source_sr: Sample rate of source audio
            
        Returns:
            Pitch-corrected audio
        """
        # Detect current pitch
        current_pitch = self.detect_pitch(source_audio, source_sr)
        avg_current_pitch = np.median(current_pitch[current_pitch > 0])
        
        if avg_current_pitch == 0:
            return source_audio
        
        # Calculate semitone shift needed
        semitones = 12 * np.log2(target_pitch / avg_current_pitch)
        
        # Apply pitch shift
        return self.shift_pitch(source_audio, source_sr, semitones)
    
    def detect_singing_vs_speech(self, audio: np.ndarray, sr: int) -> List[Dict]:
        """
        Detect segments that are singing vs speech.
        
        Args:
            audio: Audio data
            sr: Sample rate
            
        Returns:
            List of segments with type ('singing' or 'speech') and timestamps
        """
        # Use pitch variation and energy to distinguish singing from speech
        pitches = self.detect_pitch(audio, sr)
        
        # Calculate pitch variation in windows
        hop_length = 512
        frame_length = 2048
        
        segments = []
        window_size = sr // hop_length  # ~1 second windows
        
        for i in range(0, len(pitches), window_size):
            window_pitches = pitches[i:i+window_size]
            valid_pitches = window_pitches[window_pitches > 0]
            
            if len(valid_pitches) > 0:
                pitch_std = np.std(valid_pitches)
                pitch_range = np.max(valid_pitches) - np.min(valid_pitches)
                
                # Singing typically has more sustained pitches and wider range
                is_singing = pitch_std > 50 or pitch_range > 200
                
                start_time = i * hop_length / sr
                end_time = min((i + window_size) * hop_length / sr, len(audio) / sr)
                
                segments.append({
                    'type': 'singing' if is_singing else 'speech',
                    'start': start_time,
                    'end': end_time,
                    'pitch_std': pitch_std,
                    'pitch_range': pitch_range
                })
        
        return segments
    
    def extract_words_with_timing(self, audio_path: str) -> List[Dict]:
        """
        Extract words with precise timing information.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of words with start/end timestamps
        """
        # This is a simplified version - in production, you'd use a more sophisticated
        # forced alignment tool or the Web Speech API with timestamps
        segments = self.transcribe_speech(audio_path)
        return segments
    
    def time_stretch(self, audio: np.ndarray, rate: float) -> np.ndarray:
        """
        Time-stretch audio without changing pitch.
        
        Args:
            audio: Audio data
            rate: Stretch rate (>1 = faster, <1 = slower)
            
        Returns:
            Time-stretched audio
        """
        return librosa.effects.time_stretch(audio, rate=rate)
    
    def mix_audio_tracks(self, tracks: List[np.ndarray], sr: int) -> np.ndarray:
        """
        Mix multiple audio tracks together.
        
        Args:
            tracks: List of audio arrays
            sr: Sample rate
            
        Returns:
            Mixed audio
        """
        if not tracks:
            return np.array([])
        
        # Pad all tracks to same length
        max_length = max(len(track) for track in tracks)
        padded_tracks = [np.pad(track, (0, max_length - len(track))) for track in tracks]
        
        # Mix by averaging
        mixed = np.mean(padded_tracks, axis=0)
        
        # Normalize to prevent clipping
        max_val = np.max(np.abs(mixed))
        if max_val > 0:
            mixed = mixed / max_val * 0.9
        
        return mixed
    
    def save_audio(self, audio: np.ndarray, output_path: str, sr: int):
        """
        Save audio to file.
        
        Args:
            audio: Audio data
            output_path: Path to save audio
            sr: Sample rate
        """
        sf.write(output_path, audio, sr)
    
    def split_audio_by_silence(self, audio_path: str, min_silence_len: int = 500,
                               silence_thresh: int = -40) -> List[Dict]:
        """
        Split audio into segments based on silence.
        
        Args:
            audio_path: Path to audio file
            min_silence_len: Minimum silence length in ms
            silence_thresh: Silence threshold in dBFS
            
        Returns:
            List of audio segments with timestamps
        """
        audio = AudioSegment.from_file(audio_path)
        
        from pydub.silence import split_on_silence
        
        chunks = split_on_silence(
            audio,
            min_silence_len=min_silence_len,
            silence_thresh=silence_thresh,
            keep_silence=100
        )
        
        segments = []
        current_time = 0
        
        for i, chunk in enumerate(chunks):
            duration = len(chunk) / 1000.0  # Convert to seconds
            segments.append({
                'index': i,
                'start': current_time,
                'end': current_time + duration,
                'audio': chunk
            })
            current_time += duration
        
        return segments
