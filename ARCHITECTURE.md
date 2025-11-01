# 🏗️ Architecture Documentation

## System Overview

The Celebrity Voice Replacement application is a modular Python system that transforms acapella audio into celebrity-voiced videos with synchronized subtitles.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit Web UI                        │
│                   (streamlit_app.py)                        │
└────────────┬────────────────────────────────────────────────┘
             │
             ├──────────────────────────────────────────────┐
             │                                              │
             ▼                                              ▼
┌────────────────────────┐                    ┌────────────────────────┐
│   YouTube Manager      │                    │   Audio Processor      │
│  (youtube_utils.py)    │                    │ (audio_processing.py)  │
│                        │                    │                        │
│ • Search videos        │                    │ • Transcribe speech    │
│ • Download videos      │                    │ • Detect pitch         │
│ • Extract segments     │                    │ • Pitch correction     │
└────────────┬───────────┘                    │ • Time stretching      │
             │                                └───────────┬────────────┘
             │                                            │
             ▼                                            ▼
┌────────────────────────┐                    ┌────────────────────────┐
│   Voice Matcher        │◄───────────────────│   Video Processor      │
│  (voice_matching.py)   │                    │ (video_processing.py)  │
│                        │                    │                        │
│ • Match words          │                    │ • Compose videos       │
│ • Extract clips        │                    │ • Add subtitles        │
│ • Synthesize speech    │                    │ • Side-by-side layout  │
│ • Apply pitch          │                    │ • Audio mixing         │
└────────────────────────┘                    └────────────────────────┘
             │                                            │
             └──────────────────┬─────────────────────────┘
                                ▼
                    ┌───────────────────────┐
                    │   Final Video Output  │
                    │   (MP4 with subs)     │
                    └───────────────────────┘
```

## Module Descriptions

### 1. streamlit_app.py
**Purpose:** Main application interface and workflow orchestration

**Responsibilities:**
- User interface rendering
- File upload handling
- Workflow state management
- Progress tracking
- Video preview and download

**Key Functions:**
- `show_upload_step()` - Handle file uploads
- `show_celebrity_mapping_step()` - Map celebrities to tracks
- `show_processing_step()` - Orchestrate processing pipeline
- `show_preview_step()` - Display results

### 2. youtube_utils.py
**Purpose:** YouTube integration for video search and download

**Key Classes:**
- `YouTubeManager` - Main YouTube operations handler

**Key Methods:**
- `search_celebrity_videos()` - Search YouTube using API
- `download_video()` - Download full video
- `download_audio_only()` - Extract audio only
- `get_video_segments()` - Extract specific time segments

**Dependencies:**
- `google-api-python-client` - YouTube Data API v3
- `yt-dlp` - Video downloading

### 3. audio_processing.py
**Purpose:** Audio analysis, transcription, and manipulation

**Key Classes:**
- `AudioProcessor` - Audio processing operations

**Key Methods:**
- `transcribe_speech()` - Convert speech to text with timestamps
- `detect_pitch()` - Extract pitch information
- `shift_pitch()` - Modify audio pitch
- `match_pitch()` - Match source to target pitch
- `detect_singing_vs_speech()` - Classify audio segments
- `time_stretch()` - Change speed without pitch change
- `mix_audio_tracks()` - Combine multiple audio tracks

**Dependencies:**
- `librosa` - Audio analysis
- `scipy` - Signal processing
- `speech_recognition` - Speech-to-text
- `pydub` - Audio manipulation

### 4. video_processing.py
**Purpose:** Video composition, editing, and subtitle rendering

**Key Classes:**
- `VideoProcessor` - Video operations handler

**Key Methods:**
- `create_subtitle_frame()` - Generate subtitle overlays
- `add_subtitles_to_video()` - Burn subtitles into video
- `place_videos_side_by_side()` - Multi-video layout
- `concatenate_video_clips()` - Join videos sequentially
- `add_audio_to_video()` - Replace/add audio track
- `extract_video_segment()` - Cut video segments

**Dependencies:**
- `moviepy` - Video editing
- `opencv-python` - Video processing
- `pillow` - Image manipulation

### 5. voice_matching.py
**Purpose:** Match and synthesize celebrity voices from video clips

**Key Classes:**
- `VoiceMatcher` - Voice matching and synthesis

**Key Methods:**
- `transcribe_video_audio()` - Extract text from video
- `find_matching_words()` - Match words to celebrity clips
- `calculate_similarity()` - Word similarity scoring
- `extract_word_clips()` - Cut individual word videos
- `synthesize_speech_from_clips()` - Concatenate word clips
- `apply_pitch_correction_to_video()` - Adjust pitch in video
- `create_celebrity_voice_library()` - Build word database

**Dependencies:**
- All audio and video processing modules

### 6. config.py
**Purpose:** Centralized configuration management

**Key Settings:**
- API keys and credentials
- Video/audio processing parameters
- Subtitle styling
- Performance tuning
- File format specifications

## Data Flow

### Complete Processing Pipeline

```
1. INPUT STAGE
   ├─ User uploads acapella audio file(s)
   ├─ User uploads optional instrumental
   └─ User specifies celebrity names

2. CELEBRITY VIDEO ACQUISITION
   ├─ Search YouTube for celebrity videos
   ├─ Download top N videos per celebrity
   └─ Store in temporary directory

3. TRANSCRIPTION STAGE
   ├─ Transcribe original acapella audio
   │  ├─ Extract words
   │  ├─ Get timestamps
   │  └─ Detect singing vs speech
   │
   └─ Transcribe celebrity videos
      ├─ Extract all spoken words
      ├─ Get precise timestamps
      └─ Store word-to-clip mappings

4. MATCHING STAGE
   ├─ For each word in original audio:
   │  ├─ Find matching word in celebrity videos
   │  ├─ Calculate similarity score
   │  └─ Select best match
   │
   └─ Extract matched video clips

5. SYNTHESIS STAGE
   ├─ Concatenate celebrity word clips
   ├─ Time-stretch to match original timing
   ├─ Apply pitch correction for singing
   └─ Create synthesized video per track

6. COMPOSITION STAGE
   ├─ Arrange multiple celebrities (if applicable)
   │  ├─ Side-by-side layout
   │  └─ Synchronized timing
   │
   ├─ Add subtitles
   │  ├─ White text with black outline
   │  └─ Synchronized with audio
   │
   └─ Mix with instrumental (if provided)

7. OUTPUT STAGE
   ├─ Render final video
   ├─ Encode as MP4
   └─ Present for preview/download
```

## Key Algorithms

### 1. Word Matching Algorithm

```python
def find_matching_words(target_words, celebrity_videos):
    for each target_word:
        best_match = None
        best_similarity = 0
        
        for each celebrity_video:
            transcribe video
            
            for each word in transcription:
                similarity = calculate_similarity(target_word, word)
                
                if similarity > best_similarity:
                    best_match = word
                    best_similarity = similarity
        
        if best_similarity > THRESHOLD:
            extract_clip(best_match)
```

### 2. Pitch Correction Algorithm

```python
def match_pitch(source_audio, target_pitch):
    # Detect current pitch
    current_pitch = detect_pitch(source_audio)
    
    # Calculate semitone difference
    semitones = 12 * log2(target_pitch / current_pitch)
    
    # Apply pitch shift
    corrected_audio = pitch_shift(source_audio, semitones)
    
    return corrected_audio
```

### 3. Singing Detection Algorithm

```python
def detect_singing_vs_speech(audio):
    pitches = detect_pitch(audio)
    
    for each window in audio:
        pitch_std = std(pitches[window])
        pitch_range = max(pitches[window]) - min(pitches[window])
        
        # Singing has more sustained pitches and wider range
        if pitch_std > THRESHOLD or pitch_range > THRESHOLD:
            classify as "singing"
        else:
            classify as "speech"
```

## Performance Considerations

### Bottlenecks
1. **YouTube Downloads** - Network I/O bound
2. **Video Processing** - CPU and memory intensive
3. **Pitch Detection** - Computationally expensive
4. **Video Rendering** - Disk I/O and CPU bound

### Optimizations
1. **Parallel Downloads** - Download multiple videos concurrently
2. **Caching** - Store processed celebrity word libraries
3. **Chunked Processing** - Process audio in segments
4. **Resolution Scaling** - Lower resolution for faster processing
5. **Temporary Files** - Use SSD for temp storage

### Memory Management
- Stream large files instead of loading entirely
- Clean up temporary files after processing
- Use generators for large datasets
- Limit concurrent video clips in memory

## Error Handling

### Common Errors and Recovery

1. **YouTube API Quota Exceeded**
   - Fallback to cached videos
   - Prompt user to try later
   - Use alternative search terms

2. **Video Download Failure**
   - Retry with exponential backoff
   - Try alternative videos
   - Skip unavailable content

3. **Transcription Errors**
   - Use multiple recognition engines
   - Manual word input option
   - Phonetic matching fallback

4. **Insufficient Word Matches**
   - Suggest alternative celebrities
   - Allow manual clip selection
   - Use phonetically similar words

## Security Considerations

1. **API Key Protection**
   - Store in environment variables
   - Never commit to version control
   - Rotate keys regularly

2. **User Input Validation**
   - Sanitize file names
   - Validate file types
   - Limit file sizes

3. **Temporary File Cleanup**
   - Delete after processing
   - Use secure temp directories
   - Prevent path traversal

## Testing Strategy

### Unit Tests
- Individual module functions
- Algorithm correctness
- Edge case handling

### Integration Tests
- Module interactions
- End-to-end workflows
- API connectivity

### Performance Tests
- Processing time benchmarks
- Memory usage profiling
- Concurrent operation handling

## Future Enhancements

### Planned Features
1. **AI Voice Cloning** - Use deep learning for better voice matching
2. **Real-time Preview** - Show progress during processing
3. **Batch Processing** - Process multiple projects simultaneously
4. **Cloud Processing** - Offload heavy computation
5. **Mobile App** - iOS/Android versions
6. **Social Sharing** - Direct upload to social media

### Technical Debt
1. Improve word-level timestamp accuracy
2. Implement proper forced alignment
3. Add comprehensive error recovery
4. Optimize memory usage for long videos
5. Add unit test coverage

## Dependencies Graph

```
streamlit_app.py
    ├── youtube_utils.py
    │   ├── google-api-python-client
    │   └── yt-dlp
    │
    ├── audio_processing.py
    │   ├── librosa
    │   ├── scipy
    │   ├── speech_recognition
    │   └── pydub
    │
    ├── video_processing.py
    │   ├── moviepy
    │   ├── opencv-python
    │   └── pillow
    │
    └── voice_matching.py
        ├── audio_processing.py
        ├── video_processing.py
        └── youtube_utils.py
```

## Deployment

### Local Deployment
```bash
streamlit run streamlit_app.py
```

### Cloud Deployment Options
1. **Streamlit Cloud** - Native hosting
2. **Heroku** - Container deployment
3. **AWS EC2** - Full control
4. **Google Cloud Run** - Serverless containers
5. **Docker** - Containerized deployment

### Environment Requirements
- Python 3.8+
- FFmpeg
- 4GB+ RAM recommended
- 10GB+ disk space for temp files
- Internet connection for YouTube access

## Monitoring and Logging

### Key Metrics
- Processing time per video
- Success/failure rates
- API quota usage
- Memory consumption
- User engagement

### Logging Strategy
- Error logs for debugging
- Performance logs for optimization
- User action logs for analytics
- API call logs for quota management

## License and Attribution

See LICENSE file for software license.

### Third-Party Licenses
- YouTube content subject to original creator rights
- Celebrity likeness used under fair use
- Open source dependencies have their own licenses
