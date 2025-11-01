"""
Example usage of the Celebrity Voice Replacement modules.
This script demonstrates how to use the various components programmatically.
"""

from audio_processing import AudioProcessor
from video_processing import VideoProcessor
from voice_matching import VoiceMatcher
from youtube_utils import YouTubeManager
import os


def example_basic_workflow():
    """
    Basic workflow example: Replace a single voice with a celebrity.
    """
    print("=== Basic Celebrity Voice Replacement Example ===\n")
    
    # Initialize components
    audio_processor = AudioProcessor()
    video_processor = VideoProcessor()
    voice_matcher = VoiceMatcher()
    youtube_manager = YouTubeManager()
    
    # Step 1: Load and transcribe original audio
    print("Step 1: Transcribing original audio...")
    original_audio = "path/to/your/acapella.mp3"
    
    if os.path.exists(original_audio):
        segments = audio_processor.extract_words_with_timing(original_audio)
        print(f"  Found {len(segments)} words")
        
        # Step 2: Search for celebrity videos
        print("\nStep 2: Searching for celebrity videos...")
        celebrity_name = "Morgan Freeman"
        videos = youtube_manager.search_celebrity_videos(celebrity_name, max_results=5)
        print(f"  Found {len(videos)} videos of {celebrity_name}")
        
        # Step 3: Download celebrity videos
        print("\nStep 3: Downloading celebrity videos...")
        video_paths = []
        for video in videos[:3]:  # Download first 3 videos
            video_path = youtube_manager.download_video(video['url'])
            if video_path:
                video_paths.append(video_path)
                print(f"  Downloaded: {video['title'][:50]}...")
        
        # Step 4: Extract words from celebrity videos
        print("\nStep 4: Matching words from celebrity videos...")
        words = [seg['word'] for seg in segments]
        word_matches = voice_matcher.find_matching_words(words, video_paths)
        print(f"  Matched {len(word_matches)} out of {len(words)} words")
        
        # Step 5: Create celebrity voice video
        print("\nStep 5: Synthesizing celebrity voice...")
        word_clips = voice_matcher.extract_word_clips(word_matches)
        output_video = "output_celebrity_voice.mp4"
        
        result = voice_matcher.synthesize_speech_from_clips(
            words,
            word_clips,
            output_video,
            segments
        )
        
        if result:
            print(f"  ✅ Success! Video saved to: {output_video}")
        else:
            print("  ❌ Failed to create video")
    else:
        print(f"  ⚠️  Audio file not found: {original_audio}")
        print("  Please provide a valid audio file path")


def example_pitch_correction():
    """
    Example: Apply pitch correction to audio.
    """
    print("\n=== Pitch Correction Example ===\n")
    
    audio_processor = AudioProcessor()
    
    audio_file = "path/to/singing.mp3"
    
    if os.path.exists(audio_file):
        # Load audio
        print("Loading audio...")
        audio, sr = audio_processor.load_audio(audio_file)
        
        # Detect pitch
        print("Detecting pitch...")
        pitches = audio_processor.detect_pitch(audio, sr)
        avg_pitch = pitches[pitches > 0].mean() if len(pitches[pitches > 0]) > 0 else 0
        print(f"  Average pitch: {avg_pitch:.2f} Hz")
        
        # Shift pitch up by 2 semitones
        print("Shifting pitch up by 2 semitones...")
        shifted_audio = audio_processor.shift_pitch(audio, sr, 2)
        
        # Save result
        output_file = "pitch_shifted_output.wav"
        audio_processor.save_audio(shifted_audio, output_file, sr)
        print(f"  ✅ Saved to: {output_file}")
    else:
        print(f"  ⚠️  Audio file not found: {audio_file}")


def example_video_composition():
    """
    Example: Compose multiple videos side by side with subtitles.
    """
    print("\n=== Video Composition Example ===\n")
    
    video_processor = VideoProcessor()
    
    video1 = "path/to/celebrity1.mp4"
    video2 = "path/to/celebrity2.mp4"
    
    if os.path.exists(video1) and os.path.exists(video2):
        # Place videos side by side
        print("Placing videos side by side...")
        output = "side_by_side_output.mp4"
        video_processor.place_videos_side_by_side([video1, video2], output)
        print(f"  ✅ Created: {output}")
        
        # Add subtitles
        print("Adding subtitles...")
        subtitles = [
            {'text': 'Hello', 'start': 0.0, 'end': 1.0},
            {'text': 'World', 'start': 1.0, 'end': 2.0},
        ]
        
        output_with_subs = "with_subtitles_output.mp4"
        video_processor.add_subtitles_to_video(output, subtitles, output_with_subs)
        print(f"  ✅ Created: {output_with_subs}")
    else:
        print("  ⚠️  Video files not found")


def example_youtube_search():
    """
    Example: Search and download YouTube videos.
    """
    print("\n=== YouTube Search Example ===\n")
    
    youtube_manager = YouTubeManager()
    
    # Search for videos
    celebrity = "Barack Obama"
    print(f"Searching for {celebrity} videos...")
    videos = youtube_manager.search_celebrity_videos(celebrity, max_results=5)
    
    print(f"\nFound {len(videos)} videos:")
    for i, video in enumerate(videos, 1):
        print(f"  {i}. {video['title']}")
        print(f"     URL: {video['url']}")
        print()
    
    # Download first video
    if videos:
        print("Downloading first video...")
        video_path = youtube_manager.download_video(videos[0]['url'])
        if video_path:
            print(f"  ✅ Downloaded to: {video_path}")
        else:
            print("  ❌ Download failed")


def example_singing_detection():
    """
    Example: Detect singing vs speech in audio.
    """
    print("\n=== Singing Detection Example ===\n")
    
    audio_processor = AudioProcessor()
    
    audio_file = "path/to/audio_with_singing.mp3"
    
    if os.path.exists(audio_file):
        print("Analyzing audio...")
        audio, sr = audio_processor.load_audio(audio_file)
        
        segments = audio_processor.detect_singing_vs_speech(audio, sr)
        
        print(f"\nFound {len(segments)} segments:")
        for seg in segments[:10]:  # Show first 10 segments
            print(f"  {seg['start']:.2f}s - {seg['end']:.2f}s: {seg['type'].upper()}")
            print(f"    Pitch std: {seg['pitch_std']:.2f} Hz")
            print(f"    Pitch range: {seg['pitch_range']:.2f} Hz")
    else:
        print(f"  ⚠️  Audio file not found: {audio_file}")


def main():
    """
    Run all examples.
    """
    print("=" * 60)
    print("Celebrity Voice Replacement - Example Usage")
    print("=" * 60)
    
    # Uncomment the examples you want to run:
    
    # example_basic_workflow()
    # example_pitch_correction()
    # example_video_composition()
    example_youtube_search()
    # example_singing_detection()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
