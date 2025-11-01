# 🎤 Celebrity Voice Replacement Application

Transform acapella voices into celebrity performances! This Streamlit application allows you to upload voice recordings and replace them with celebrity voices extracted from YouTube videos.

## Features

- 🎵 **Upload Multiple Acapella Tracks** - Support for singing, rapping, or talking
- 🎹 **Optional Instrumental** - Add background music to your final video
- 🌟 **Celebrity Mapping** - Assign different celebrities to different voice tracks
- 🔍 **YouTube Integration** - Automatically search and download celebrity videos
- 🎙️ **Voice Synthesis** - Extract and match words from celebrity videos
- 🎼 **Pitch Correction** - Automatic pitch correction for singing sections
- 📹 **Multi-Celebrity Support** - Display multiple celebrities side-by-side
- 📝 **Automatic Subtitles** - White text with black outline
- 🎬 **Preview & Download** - Preview and download your final video

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

2. Make sure you have FFmpeg installed on your system:

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

## Usage

1. Run the Streamlit application:

```bash
streamlit run streamlit_app.py
```

2. Follow the 4-step workflow:

### Step 1: Upload Audio Files
- Upload one or more acapella voice tracks (MP3, WAV, OGG, M4A)
- Optionally upload an instrumental track

### Step 2: Map Celebrities
- Assign a celebrity name to each voice track
- The app will search YouTube for videos of that celebrity
- Review the found videos

### Step 3: Process
- The app will:
  - Download celebrity videos
  - Transcribe your original audio
  - Match words from celebrity videos
  - Synthesize celebrity speech
  - Apply pitch correction for singing
  - Create the final video with subtitles

### Step 4: Preview & Download
- Preview your final video
- Download the result

## Technical Details

### Architecture

The application consists of several modular components:

- **`streamlit_app.py`** - Main UI and workflow orchestration
- **`youtube_utils.py`** - YouTube API integration and video downloading
- **`audio_processing.py`** - Audio transcription, pitch detection, and correction
- **`video_processing.py`** - Video composition and subtitle rendering
- **`voice_matching.py`** - Word extraction and voice synthesis

### Key Technologies

- **Streamlit** - Web interface
- **librosa** - Audio analysis and pitch detection
- **moviepy** - Video editing and composition
- **yt-dlp** - YouTube video downloading (free, no API limits)
- **YouTube Data API v3** - Video search
- **scipy** - Pitch correction algorithms
- **OpenCV/Pillow** - Subtitle rendering
- **SpeechRecognition** - Audio transcription

### API Keys

The application uses the YouTube Data API v3 for searching videos. The API key is already configured in the code:

```python
YOUTUBE_API_KEY = "AIzaSyAG_-qSoorCPJbro2EQleenFyToQb3I2ak"
```

**Note:** This is a shared API key. For production use, you should obtain your own API key from the [Google Cloud Console](https://console.cloud.google.com/).

## Limitations

- **No Paid APIs** - All processing uses free tools and APIs
- **YouTube Content** - Quality depends on available YouTube videos of the celebrity
- **Processing Time** - Video processing can take several minutes depending on length
- **Word Matching** - Accuracy depends on the clarity of celebrity videos
- **Pitch Correction** - Simplified algorithm; professional results may require manual tuning

## How It Works

1. **Transcription**: The app transcribes your acapella audio to extract words and timing
2. **YouTube Search**: Searches for videos of the specified celebrity
3. **Video Download**: Downloads celebrity videos using yt-dlp
4. **Word Extraction**: Transcribes celebrity videos and extracts individual words
5. **Word Matching**: Matches words from your audio to celebrity video clips
6. **Voice Synthesis**: Concatenates celebrity word clips to recreate your audio
7. **Pitch Correction**: Adjusts pitch of celebrity clips to match original melody
8. **Video Composition**: Combines multiple celebrities side-by-side if needed
9. **Subtitles**: Adds white text with black outline
10. **Final Mix**: Combines with instrumental track if provided

## Troubleshooting

### FFmpeg Not Found
Make sure FFmpeg is installed and in your system PATH.

### YouTube Download Errors
- Check your internet connection
- Some videos may be restricted or unavailable
- Try a different celebrity or search term

### Audio Transcription Issues
- Ensure audio files are clear and not too noisy
- Supported formats: MP3, WAV, OGG, M4A
- Try converting to WAV for best results

### Memory Issues
- Large video files may require significant RAM
- Try processing shorter audio clips
- Close other applications to free up memory

## Future Enhancements

- [ ] Real-time preview during processing
- [ ] Advanced pitch correction algorithms
- [ ] Voice cloning using AI models
- [ ] Custom subtitle styling
- [ ] Batch processing multiple projects
- [ ] Export to different video formats
- [ ] Social media optimization (Instagram, TikTok, etc.)

## License

See LICENSE file for details.

## Credits

Built with:
- [Streamlit](https://streamlit.io/)
- [librosa](https://librosa.org/)
- [MoviePy](https://zulko.github.io/moviepy/)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [YouTube Data API](https://developers.google.com/youtube/v3)

## Support

For issues, questions, or contributions, please open an issue on the project repository.
