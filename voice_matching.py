"""
Voice matching utilities for extracting and synthesizing celebrity voices.
"""

import os
import tempfile
from typing import List, Dict, Optional, Tuple
import numpy as np
from difflib import SequenceMatcher
from audio_processing import AudioProcessor
from youtube_utils import YouTubeManager
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_audioclips
import speech_recognition as sr


class VoiceMatcher:
    """Matches words from original audio to celebrity video clips."""
    
    def __init__(self):
        self.audio_processor = AudioProcessor()
        self.youtube_manager = YouTubeManager()
        self.recognizer = sr.Recognizer()
    
    def transcribe_video_audio(self, video_path: str) -> List[Dict]:
        """
        Transcribe audio from a video file with word-level timestamps.
        
        Args:
            video_path: Path to video file
            
        Returns:
            List of word segments with timestamps
        """
        # Extract audio from video
        video = VideoFileClip(video_path)
        audio_path = video_path.replace('.mp4', '_audio.wav')
        video.audio.write_audiofile(audio_path, verbose=False, logger=None)
        video.close()
        
        # Transcribe
        segments = self.audio_processor.extract_words_with_timing(audio_path)
        
        # Clean up temp audio file
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        return segments
    
    def find_matching_words(self, target_words: List[str], 
                           celebrity_videos: List[str]) -> Dict[str, Dict]:
        """
        Find matching words in celebrity videos.
        
        Args:
            target_words: List of words to find
            celebrity_videos: List of paths to celebrity video files
            
        Returns:
            Dictionary mapping words to video segments
        """
        word_matches = {}
        
        for video_path in celebrity_videos:
            # Transcribe celebrity video
            segments = self.transcribe_video_audio(video_path)
            
            # Match words
            for segment in segments:
                word = segment['word'].lower()
                
                # Check if this word is needed
                for target_word in target_words:
                    similarity = self.calculate_similarity(word, target_word.lower())
                    
                    if similarity > 0.8:  # 80% similarity threshold
                        if target_word not in word_matches or \
                           word_matches[target_word]['similarity'] < similarity:
                            word_matches[target_word] = {
                                'video_path': video_path,
                                'start': segment['start'],
                                'end': segment['end'],
                                'similarity': similarity,
                                'actual_word': word
                            }
        
        return word_matches
    
    def calculate_similarity(self, word1: str, word2: str) -> float:
        """
        Calculate similarity between two words.
        
        Args:
            word1: First word
            word2: Second word
            
        Returns:
            Similarity score (0-1)
        """
        return SequenceMatcher(None, word1, word2).ratio()
    
    def extract_word_clips(self, word_matches: Dict[str, Dict], 
                          output_dir: Optional[str] = None) -> Dict[str, str]:
        """
        Extract video clips for matched words.
        
        Args:
            word_matches: Dictionary of word matches from find_matching_words
            output_dir: Directory to save clips (uses temp dir if None)
            
        Returns:
            Dictionary mapping words to clip file paths
        """
        if output_dir is None:
            output_dir = tempfile.gettempdir()
        
        word_clips = {}
        
        for word, match_info in word_matches.items():
            video_path = match_info['video_path']
            start = match_info['start']
            end = match_info['end']
            
            # Extract clip
            video = VideoFileClip(video_path)
            clip = video.subclip(start, end)
            
            clip_path = os.path.join(output_dir, f"{word}_{hash(video_path)}.mp4")
            clip.write_videofile(clip_path, codec='libx264', audio_codec='aac',
                               verbose=False, logger=None)
            
            video.close()
            word_clips[word] = clip_path
        
        return word_clips
    
    def synthesize_speech_from_clips(self, words: List[str], 
                                    word_clips: Dict[str, str],
                                    output_path: str,
                                    target_timings: Optional[List[Dict]] = None) -> str:
        """
        Synthesize speech by concatenating word clips.
        
        Args:
            words: List of words in order
            word_clips: Dictionary mapping words to clip paths
            output_path: Path to save synthesized video
            target_timings: Optional list of target timings for each word
            
        Returns:
            Path to synthesized video
        """
        clips_to_concat = []
        
        for i, word in enumerate(words):
            word_lower = word.lower()
            
            if word_lower in word_clips:
                clip_path = word_clips[word_lower]
                clip = VideoFileClip(clip_path)
                
                # Time stretch if target timing is provided
                if target_timings and i < len(target_timings):
                    target_duration = target_timings[i]['end'] - target_timings[i]['start']
                    current_duration = clip.duration
                    
                    if current_duration > 0:
                        speed_factor = current_duration / target_duration
                        clip = clip.speedx(speed_factor)
                
                clips_to_concat.append(clip)
        
        if clips_to_concat:
            from moviepy.editor import concatenate_videoclips
            final_clip = concatenate_videoclips(clips_to_concat, method="compose")
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac',
                                      verbose=False, logger=None)
            
            # Clean up
            for clip in clips_to_concat:
                clip.close()
            
            return output_path
        
        return None
    
    def apply_pitch_correction_to_video(self, video_path: str, 
                                       target_pitches: List[float],
                                       output_path: str) -> str:
        """
        Apply pitch correction to video audio.
        
        Args:
            video_path: Path to input video
            target_pitches: List of target pitch values over time
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        # Extract audio
        video = VideoFileClip(video_path)
        audio_path = video_path.replace('.mp4', '_temp_audio.wav')
        video.audio.write_audiofile(audio_path, verbose=False, logger=None)
        
        # Load and process audio
        audio, sr = self.audio_processor.load_audio(audio_path)
        
        # Apply pitch correction (simplified - would need more sophisticated approach)
        if target_pitches:
            avg_target_pitch = np.mean(target_pitches)
            corrected_audio = self.audio_processor.match_pitch(audio, avg_target_pitch, sr)
        else:
            corrected_audio = audio
        
        # Save corrected audio
        corrected_audio_path = video_path.replace('.mp4', '_corrected_audio.wav')
        self.audio_processor.save_audio(corrected_audio, corrected_audio_path, sr)
        
        # Replace video audio
        corrected_audio_clip = AudioFileClip(corrected_audio_path)
        final_video = video.set_audio(corrected_audio_clip)
        final_video.write_videofile(output_path, codec='libx264', audio_codec='aac',
                                   verbose=False, logger=None)
        
        # Clean up
        video.close()
        corrected_audio_clip.close()
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(corrected_audio_path):
            os.remove(corrected_audio_path)
        
        return output_path
    
    def download_and_process_celebrity_videos(self, celebrity_name: str,
                                              max_videos: int = 5) -> List[str]:
        """
        Download and process celebrity videos for word extraction.
        
        Args:
            celebrity_name: Name of celebrity
            max_videos: Maximum number of videos to download
            
        Returns:
            List of paths to downloaded video files
        """
        # Search for videos
        videos = self.youtube_manager.search_celebrity_videos(celebrity_name, max_videos)
        
        if not videos:
            return []
        
        # Download videos
        video_paths = []
        for video in videos[:max_videos]:
            video_path = self.youtube_manager.download_video(video['url'])
            if video_path:
                video_paths.append(video_path)
        
        return video_paths
    
    def create_celebrity_voice_library(self, celebrity_name: str,
                                      output_dir: Optional[str] = None) -> Dict[str, str]:
        """
        Create a library of words spoken by a celebrity.
        
        Args:
            celebrity_name: Name of celebrity
            output_dir: Directory to save word clips
            
        Returns:
            Dictionary mapping words to clip paths
        """
        if output_dir is None:
            output_dir = tempfile.mkdtemp()
        
        # Download celebrity videos
        video_paths = self.download_and_process_celebrity_videos(celebrity_name)
        
        if not video_paths:
            return {}
        
        # Extract all words from videos
        all_words = {}
        
        for video_path in video_paths:
            segments = self.transcribe_video_audio(video_path)
            
            for segment in segments:
                word = segment['word'].lower()
                
                # Only keep if we don't have this word yet or this is a better match
                if word not in all_words:
                    # Extract clip for this word
                    video = VideoFileClip(video_path)
                    clip = video.subclip(segment['start'], segment['end'])
                    
                    clip_path = os.path.join(output_dir, f"{celebrity_name}_{word}.mp4")
                    clip.write_videofile(clip_path, codec='libx264', audio_codec='aac',
                                       verbose=False, logger=None)
                    
                    video.close()
                    all_words[word] = clip_path
        
        return all_words
