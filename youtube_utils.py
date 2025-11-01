"""
YouTube utilities for searching and downloading celebrity videos.
"""

import os
import re
from typing import List, Dict, Optional
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import yt_dlp
import tempfile

YOUTUBE_API_KEY = "AIzaSyAG_-qSoorCPJbro2EQleenFyToQb3I2ak"


class YouTubeManager:
    """Manages YouTube video search and download operations."""
    
    def __init__(self, api_key: str = YOUTUBE_API_KEY):
        self.api_key = api_key
        self.youtube = build('youtube', 'v3', developerKey=api_key)
    
    def search_celebrity_videos(self, celebrity_name: str, max_results: int = 10) -> List[Dict]:
        """
        Search for videos featuring the specified celebrity.
        
        Args:
            celebrity_name: Name of the celebrity to search for
            max_results: Maximum number of results to return
            
        Returns:
            List of video information dictionaries
        """
        try:
            search_query = f"{celebrity_name} interview talking speaking"
            
            request = self.youtube.search().list(
                part="snippet",
                q=search_query,
                type="video",
                maxResults=max_results,
                videoDefinition="any",
                videoDuration="medium",
                relevanceLanguage="en"
            )
            
            response = request.execute()
            
            videos = []
            for item in response.get('items', []):
                video_info = {
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'],
                    'thumbnail': item['snippet']['thumbnails']['default']['url'],
                    'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                }
                videos.append(video_info)
            
            return videos
            
        except HttpError as e:
            print(f"YouTube API error: {e}")
            return []
    
    def download_video(self, video_url: str, output_dir: Optional[str] = None) -> Optional[str]:
        """
        Download a YouTube video.
        
        Args:
            video_url: URL of the YouTube video
            output_dir: Directory to save the video (uses temp dir if None)
            
        Returns:
            Path to the downloaded video file, or None if failed
        """
        if output_dir is None:
            output_dir = tempfile.gettempdir()
        
        output_template = os.path.join(output_dir, '%(id)s.%(ext)s')
        
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': output_template,
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=True)
                video_id = info['id']
                ext = info['ext']
                downloaded_file = os.path.join(output_dir, f"{video_id}.{ext}")
                return downloaded_file
                
        except Exception as e:
            print(f"Error downloading video: {e}")
            return None
    
    def download_audio_only(self, video_url: str, output_dir: Optional[str] = None) -> Optional[str]:
        """
        Download only the audio from a YouTube video.
        
        Args:
            video_url: URL of the YouTube video
            output_dir: Directory to save the audio (uses temp dir if None)
            
        Returns:
            Path to the downloaded audio file, or None if failed
        """
        if output_dir is None:
            output_dir = tempfile.gettempdir()
        
        output_template = os.path.join(output_dir, '%(id)s.%(ext)s')
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'wav',
            }],
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=True)
                video_id = info['id']
                audio_file = os.path.join(output_dir, f"{video_id}.wav")
                return audio_file
                
        except Exception as e:
            print(f"Error downloading audio: {e}")
            return None
    
    def get_video_segments(self, video_path: str, word_timestamps: List[Dict]) -> List[str]:
        """
        Extract specific segments from a video based on word timestamps.
        
        Args:
            video_path: Path to the video file
            word_timestamps: List of dicts with 'word', 'start', 'end' keys
            
        Returns:
            List of paths to extracted video segments
        """
        from moviepy.editor import VideoFileClip
        
        segments = []
        
        try:
            video = VideoFileClip(video_path)
            
            for i, timestamp in enumerate(word_timestamps):
                start_time = timestamp['start']
                end_time = timestamp['end']
                
                segment = video.subclip(start_time, end_time)
                segment_path = video_path.replace('.mp4', f'_segment_{i}.mp4')
                segment.write_videofile(segment_path, codec='libx264', audio_codec='aac', verbose=False, logger=None)
                segments.append(segment_path)
            
            video.close()
            
        except Exception as e:
            print(f"Error extracting video segments: {e}")
        
        return segments


def sanitize_filename(filename: str) -> str:
    """Remove invalid characters from filename."""
    return re.sub(r'[<>:"/\\|?*]', '', filename)
