# 🚀 Quick Start Guide

Get started with the Celebrity Voice Replacement application in minutes!

## Prerequisites

- Python 3.8 or higher
- FFmpeg (for video/audio processing)
- Internet connection (for YouTube downloads)

## Installation

### Option 1: Automatic Setup (Linux/macOS)

```bash
./setup.sh
```

### Option 2: Manual Setup

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg:**
   - **Ubuntu/Debian:** `sudo apt-get install ffmpeg`
   - **macOS:** `brew install ffmpeg`
   - **Windows:** Download from [ffmpeg.org](https://ffmpeg.org/download.html)

## Running the Application

```bash
streamlit run streamlit_app.py
```

The application will open in your default web browser at `http://localhost:8501`

## First-Time Usage

### Step 1: Prepare Your Audio

You'll need:
- **Acapella voice(s)**: Audio files with just the voice (no background music)
  - Formats: MP3, WAV, OGG, M4A
  - Can be singing, rapping, or talking
  - Multiple tracks supported for different voices

- **Instrumental (optional)**: Background music track
  - Same formats as above
  - Will be mixed with the final celebrity voices

### Step 2: Upload Files

1. Click "Browse files" under "Upload Acapella Voice(s)"
2. Select one or more acapella audio files
3. Optionally upload an instrumental track
4. Click "Next: Map Celebrities"

### Step 3: Map Celebrities

For each voice track:
1. Enter a celebrity name (e.g., "Morgan Freeman", "Barack Obama")
2. Click "Search Videos"
3. Review the found videos
4. Repeat for each voice track

Click "Next: Process" when all tracks are mapped.

### Step 4: Processing

The app will automatically:
- Download celebrity videos from YouTube
- Transcribe your audio
- Match words from celebrity videos
- Apply pitch correction
- Create the final video with subtitles

This may take several minutes depending on:
- Length of your audio
- Number of voice tracks
- Internet speed

### Step 5: Preview & Download

- Preview your video in the browser
- Download the final MP4 file
- Start a new project or adjust settings

## Tips for Best Results

### Audio Quality
- Use clear, high-quality audio files
- Remove background noise if possible
- Ensure voices are clearly audible

### Celebrity Selection
- Choose celebrities with lots of interview/speech content on YouTube
- Popular celebrities = more video content = better word matching
- Avoid celebrities with limited English content if using English audio

### Voice Tracks
- Separate different speakers into different tracks
- Label tracks clearly (e.g., "Verse 1", "Chorus", "Rapper 1")
- Keep tracks synchronized if timing is important

### Processing Time
- Shorter audio = faster processing
- Fewer celebrities = faster processing
- First run may take longer (downloading videos)

## Troubleshooting

### "No videos found"
- Try a different celebrity name
- Use full name (e.g., "Morgan Freeman" not just "Freeman")
- Check your internet connection

### "Processing failed"
- Check that FFmpeg is installed: `ffmpeg -version`
- Ensure audio files are valid and not corrupted
- Try with shorter audio clips first

### "Out of memory"
- Close other applications
- Process shorter audio clips
- Reduce video quality in settings

### "YouTube download error"
- Some videos may be restricted
- Try a different celebrity
- Check internet connection

## Example Workflow

Here's a complete example:

1. **Prepare audio:**
   - `acapella_verse1.mp3` - First verse
   - `acapella_chorus.mp3` - Chorus
   - `instrumental.mp3` - Background music

2. **Upload files:**
   - Upload both acapella files
   - Upload instrumental

3. **Map celebrities:**
   - Verse 1 → "Morgan Freeman"
   - Chorus → "Samuel L Jackson"

4. **Process:**
   - Wait for processing to complete (~5-10 minutes)

5. **Result:**
   - Video with Morgan Freeman speaking verse 1
   - Samuel L Jackson speaking chorus
   - Both displayed side-by-side during chorus
   - White subtitles with black outline
   - Background music playing

## Advanced Usage

### Programmatic API

See `example_usage.py` for examples of using the modules directly:

```python
from voice_matching import VoiceMatcher
from youtube_utils import YouTubeManager

# Search for celebrity videos
youtube = YouTubeManager()
videos = youtube.search_celebrity_videos("Morgan Freeman")

# Match and synthesize voice
matcher = VoiceMatcher()
# ... (see example_usage.py for complete examples)
```

### Configuration

Edit `config.py` to customize:
- Video resolution and FPS
- Subtitle styling
- Word matching threshold
- Processing parameters

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [example_usage.py](example_usage.py) for programmatic usage
- Experiment with different celebrities and audio types
- Share your creations!

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the full README.md
3. Check that all dependencies are installed
4. Ensure FFmpeg is working: `ffmpeg -version`

## Have Fun! 🎉

Create amazing celebrity voice replacements and share your results!
