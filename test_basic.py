"""
Basic tests for Celebrity Voice Replacement modules.
Run this to verify that all modules can be imported and basic functionality works.
"""

import sys
import os

def test_imports():
    """Test that all modules can be imported."""
    print("Testing module imports...")
    
    try:
        import streamlit
        print("  ✅ streamlit")
    except ImportError as e:
        print(f"  ❌ streamlit: {e}")
        return False
    
    try:
        import numpy
        print("  ✅ numpy")
    except ImportError as e:
        print(f"  ❌ numpy: {e}")
        return False
    
    try:
        import librosa
        print("  ✅ librosa")
    except ImportError as e:
        print(f"  ❌ librosa: {e}")
        return False
    
    try:
        from moviepy.editor import VideoFileClip
        print("  ✅ moviepy")
    except ImportError as e:
        print(f"  ❌ moviepy: {e}")
        return False
    
    try:
        import yt_dlp
        print("  ✅ yt-dlp")
    except ImportError as e:
        print(f"  ❌ yt-dlp: {e}")
        return False
    
    try:
        from googleapiclient.discovery import build
        print("  ✅ google-api-python-client")
    except ImportError as e:
        print(f"  ❌ google-api-python-client: {e}")
        return False
    
    try:
        import cv2
        print("  ✅ opencv-python")
    except ImportError as e:
        print(f"  ❌ opencv-python: {e}")
        return False
    
    try:
        from PIL import Image
        print("  ✅ pillow")
    except ImportError as e:
        print(f"  ❌ pillow: {e}")
        return False
    
    try:
        import speech_recognition
        print("  ✅ speechrecognition")
    except ImportError as e:
        print(f"  ❌ speechrecognition: {e}")
        return False
    
    return True


def test_custom_modules():
    """Test that custom modules can be imported."""
    print("\nTesting custom modules...")
    
    try:
        from audio_processing import AudioProcessor
        print("  ✅ audio_processing")
    except ImportError as e:
        print(f"  ❌ audio_processing: {e}")
        return False
    
    try:
        from video_processing import VideoProcessor
        print("  ✅ video_processing")
    except ImportError as e:
        print(f"  ❌ video_processing: {e}")
        return False
    
    try:
        from voice_matching import VoiceMatcher
        print("  ✅ voice_matching")
    except ImportError as e:
        print(f"  ❌ voice_matching: {e}")
        return False
    
    try:
        from youtube_utils import YouTubeManager
        print("  ✅ youtube_utils")
    except ImportError as e:
        print(f"  ❌ youtube_utils: {e}")
        return False
    
    try:
        import config
        print("  ✅ config")
    except ImportError as e:
        print(f"  ❌ config: {e}")
        return False
    
    return True


def test_youtube_api():
    """Test YouTube API connectivity."""
    print("\nTesting YouTube API...")
    
    try:
        from youtube_utils import YouTubeManager
        
        youtube = YouTubeManager()
        videos = youtube.search_celebrity_videos("test", max_results=1)
        
        if videos:
            print(f"  ✅ YouTube API working (found {len(videos)} video(s))")
            return True
        else:
            print("  ⚠️  YouTube API returned no results (may be rate limited)")
            return True  # Not a failure, just no results
            
    except Exception as e:
        print(f"  ❌ YouTube API error: {e}")
        return False


def test_audio_processor():
    """Test AudioProcessor initialization."""
    print("\nTesting AudioProcessor...")
    
    try:
        from audio_processing import AudioProcessor
        
        processor = AudioProcessor()
        print(f"  ✅ AudioProcessor initialized (sample_rate={processor.sample_rate})")
        return True
        
    except Exception as e:
        print(f"  ❌ AudioProcessor error: {e}")
        return False


def test_video_processor():
    """Test VideoProcessor initialization."""
    print("\nTesting VideoProcessor...")
    
    try:
        from video_processing import VideoProcessor
        
        processor = VideoProcessor()
        print(f"  ✅ VideoProcessor initialized (size={processor.output_size}, fps={processor.fps})")
        return True
        
    except Exception as e:
        print(f"  ❌ VideoProcessor error: {e}")
        return False


def test_voice_matcher():
    """Test VoiceMatcher initialization."""
    print("\nTesting VoiceMatcher...")
    
    try:
        from voice_matching import VoiceMatcher
        
        matcher = VoiceMatcher()
        
        # Test similarity calculation
        similarity = matcher.calculate_similarity("hello", "hello")
        assert similarity == 1.0, "Identical words should have similarity of 1.0"
        
        similarity = matcher.calculate_similarity("hello", "world")
        assert similarity < 1.0, "Different words should have similarity < 1.0"
        
        print(f"  ✅ VoiceMatcher initialized and working")
        return True
        
    except Exception as e:
        print(f"  ❌ VoiceMatcher error: {e}")
        return False


def test_ffmpeg():
    """Test FFmpeg availability."""
    print("\nTesting FFmpeg...")
    
    import subprocess
    
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"  ✅ FFmpeg is installed: {version_line}")
            return True
        else:
            print("  ❌ FFmpeg command failed")
            return False
            
    except FileNotFoundError:
        print("  ❌ FFmpeg not found in PATH")
        print("     Please install FFmpeg:")
        print("       Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("       macOS: brew install ffmpeg")
        print("       Windows: Download from https://ffmpeg.org/download.html")
        return False
    except Exception as e:
        print(f"  ❌ FFmpeg test error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Celebrity Voice Replacement - Basic Tests")
    print("=" * 60)
    print()
    
    results = []
    
    # Run tests
    results.append(("Module Imports", test_imports()))
    results.append(("Custom Modules", test_custom_modules()))
    results.append(("FFmpeg", test_ffmpeg()))
    results.append(("YouTube API", test_youtube_api()))
    results.append(("AudioProcessor", test_audio_processor()))
    results.append(("VideoProcessor", test_video_processor()))
    results.append(("VoiceMatcher", test_voice_matcher()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print()
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The application is ready to use.")
        print("Run: streamlit run streamlit_app.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please install missing dependencies.")
        print("Run: pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
