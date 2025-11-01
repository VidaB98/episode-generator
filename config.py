"""
Configuration settings for the Celebrity Voice Replacement application.
"""

import os

# YouTube API Configuration
YOUTUBE_API_KEY = "AIzaSyAG_-qSoorCPJbro2EQleenFyToQb3I2ak"

# Video Processing Settings
DEFAULT_VIDEO_WIDTH = 1920
DEFAULT_VIDEO_HEIGHT = 1080
DEFAULT_FPS = 30

# Audio Processing Settings
DEFAULT_SAMPLE_RATE = 22050
PITCH_DETECTION_HOP_LENGTH = 512
PITCH_DETECTION_FRAME_LENGTH = 2048

# Voice Matching Settings
WORD_SIMILARITY_THRESHOLD = 0.8  # 80% similarity required for word matching
MAX_CELEBRITY_VIDEOS = 5  # Maximum number of videos to download per celebrity

# Subtitle Settings
SUBTITLE_FONT_SIZE = 60
SUBTITLE_FONT_COLOR = (255, 255, 255, 255)  # White
SUBTITLE_OUTLINE_COLOR = (0, 0, 0, 255)  # Black
SUBTITLE_OUTLINE_WIDTH = 3
SUBTITLE_POSITION = 'bottom'  # 'top', 'center', or 'bottom'

# File Settings
SUPPORTED_AUDIO_FORMATS = ['mp3', 'wav', 'ogg', 'm4a', 'flac']
SUPPORTED_VIDEO_FORMATS = ['mp4', 'avi', 'mov', 'mkv']
TEMP_DIR = os.path.join(os.path.dirname(__file__), 'temp')

# Processing Settings
SILENCE_THRESHOLD_DB = -40  # dBFS
MIN_SILENCE_LENGTH_MS = 500  # milliseconds
KEEP_SILENCE_MS = 100  # milliseconds

# YouTube Download Settings
YOUTUBE_VIDEO_QUALITY = 'best[ext=mp4]/best'
YOUTUBE_AUDIO_QUALITY = 'bestaudio/best'

# Singing Detection Settings
SINGING_PITCH_STD_THRESHOLD = 50  # Hz
SINGING_PITCH_RANGE_THRESHOLD = 200  # Hz

# Performance Settings
MAX_CONCURRENT_DOWNLOADS = 3
CHUNK_SIZE = 1024 * 1024  # 1MB chunks for file processing

# UI Settings
PROGRESS_UPDATE_INTERVAL = 0.5  # seconds
MAX_UPLOAD_SIZE_MB = 100  # Maximum file upload size in MB

# Debug Settings
DEBUG_MODE = False
VERBOSE_LOGGING = False
SAVE_INTERMEDIATE_FILES = False  # Keep intermediate processing files for debugging
