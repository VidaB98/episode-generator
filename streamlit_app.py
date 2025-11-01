"""
Celebrity Voice Replacement Application
Upload acapella voices, map celebrities, and create videos with celebrity voices.
"""

import streamlit as st
import os
import tempfile
from typing import List, Dict
import numpy as np

from audio_processing import AudioProcessor
from video_processing import VideoProcessor
from voice_matching import VoiceMatcher
from youtube_utils import YouTubeManager

# Page configuration
st.set_page_config(
    page_title="Celebrity Voice Replacement",
    page_icon="🎤",
    layout="wide"
)

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'acapella_files' not in st.session_state:
    st.session_state.acapella_files = []
if 'instrumental_file' not in st.session_state:
    st.session_state.instrumental_file = None
if 'celebrity_mapping' not in st.session_state:
    st.session_state.celebrity_mapping = {}
if 'processed_video' not in st.session_state:
    st.session_state.processed_video = None

# Initialize processors
audio_processor = AudioProcessor()
video_processor = VideoProcessor()
voice_matcher = VoiceMatcher()
youtube_manager = YouTubeManager()


def main():
    st.title("🎤 Celebrity Voice Replacement")
    st.markdown("Transform acapella voices into celebrity performances!")
    
    # Progress indicator
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Step 1", "Upload" if st.session_state.step >= 1 else "⏳")
    with col2:
        st.metric("Step 2", "Map Celebrities" if st.session_state.step >= 2 else "⏳")
    with col3:
        st.metric("Step 3", "Process" if st.session_state.step >= 3 else "⏳")
    with col4:
        st.metric("Step 4", "Preview/Download" if st.session_state.step >= 4 else "⏳")
    
    st.markdown("---")
    
    # Step 1: Upload Files
    if st.session_state.step == 1:
        show_upload_step()
    
    # Step 2: Map Celebrities
    elif st.session_state.step == 2:
        show_celebrity_mapping_step()
    
    # Step 3: Process
    elif st.session_state.step == 3:
        show_processing_step()
    
    # Step 4: Preview and Download
    elif st.session_state.step == 4:
        show_preview_step()


def show_upload_step():
    st.header("Step 1: Upload Audio Files")
    
    st.subheader("Upload Acapella Voice(s)")
    st.info("Upload one or more acapella tracks (singing, rapping, or talking)")
    
    acapella_files = st.file_uploader(
        "Choose acapella audio files",
        type=['mp3', 'wav', 'ogg', 'm4a'],
        accept_multiple_files=True,
        key="acapella_uploader"
    )
    
    if acapella_files:
        st.success(f"✅ {len(acapella_files)} acapella file(s) uploaded")
        for i, file in enumerate(acapella_files):
            st.write(f"{i+1}. {file.name}")
    
    st.subheader("Upload Instrumental (Optional)")
    instrumental_file = st.file_uploader(
        "Choose instrumental track",
        type=['mp3', 'wav', 'ogg', 'm4a'],
        key="instrumental_uploader"
    )
    
    if instrumental_file:
        st.success(f"✅ Instrumental uploaded: {instrumental_file.name}")
    
    if st.button("Next: Map Celebrities", disabled=not acapella_files):
        # Save uploaded files to temp directory
        temp_dir = tempfile.mkdtemp()
        
        saved_acapella_files = []
        for file in acapella_files:
            file_path = os.path.join(temp_dir, file.name)
            with open(file_path, 'wb') as f:
                f.write(file.getbuffer())
            saved_acapella_files.append(file_path)
        
        st.session_state.acapella_files = saved_acapella_files
        
        if instrumental_file:
            inst_path = os.path.join(temp_dir, instrumental_file.name)
            with open(inst_path, 'wb') as f:
                f.write(instrumental_file.getbuffer())
            st.session_state.instrumental_file = inst_path
        
        st.session_state.step = 2
        st.rerun()


def show_celebrity_mapping_step():
    st.header("Step 2: Map Celebrities to Voices")
    
    st.info("Assign a celebrity to each voice track. The celebrity will speak/sing the words from that track.")
    
    # Create mapping interface for each acapella file
    for i, acapella_file in enumerate(st.session_state.acapella_files):
        st.subheader(f"Voice Track {i+1}: {os.path.basename(acapella_file)}")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            celebrity_name = st.text_input(
                f"Celebrity name for track {i+1}",
                key=f"celebrity_{i}",
                placeholder="e.g., Morgan Freeman, Barack Obama, etc."
            )
        
        with col2:
            if celebrity_name:
                if st.button(f"Search Videos", key=f"search_{i}"):
                    with st.spinner(f"Searching for {celebrity_name} videos..."):
                        videos = youtube_manager.search_celebrity_videos(celebrity_name, max_results=5)
                        if videos:
                            st.success(f"Found {len(videos)} videos!")
                            st.session_state.celebrity_mapping[i] = {
                                'name': celebrity_name,
                                'videos': videos
                            }
                        else:
                            st.error("No videos found. Try a different name.")
        
        # Show found videos
        if i in st.session_state.celebrity_mapping:
            mapping = st.session_state.celebrity_mapping[i]
            st.write(f"✅ Celebrity: **{mapping['name']}**")
            st.write(f"📹 Found {len(mapping['videos'])} videos")
            
            with st.expander("View videos"):
                for video in mapping['videos'][:3]:
                    st.write(f"- {video['title']}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("← Back to Upload"):
            st.session_state.step = 1
            st.rerun()
    
    with col2:
        all_mapped = len(st.session_state.celebrity_mapping) == len(st.session_state.acapella_files)
        if st.button("Next: Process", disabled=not all_mapped):
            st.session_state.step = 3
            st.rerun()


def show_processing_step():
    st.header("Step 3: Processing")
    
    st.info("🎬 Creating your celebrity voice replacement video...")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Download celebrity videos
        status_text.text("📥 Downloading celebrity videos...")
        progress_bar.progress(10)
        
        celebrity_video_paths = {}
        for i, mapping in st.session_state.celebrity_mapping.items():
            celebrity_name = mapping['name']
            videos = mapping['videos']
            
            # Download first few videos
            video_paths = []
            for video in videos[:3]:
                video_path = youtube_manager.download_video(video['url'])
                if video_path:
                    video_paths.append(video_path)
            
            celebrity_video_paths[i] = video_paths
        
        progress_bar.progress(30)
        
        # Step 2: Transcribe original audio
        status_text.text("📝 Transcribing original audio...")
        
        transcriptions = []
        for acapella_file in st.session_state.acapella_files:
            segments = audio_processor.extract_words_with_timing(acapella_file)
            transcriptions.append(segments)
        
        progress_bar.progress(50)
        
        # Step 3: Match words from celebrity videos
        status_text.text("🔍 Matching words from celebrity videos...")
        
        celebrity_clips = {}
        for i, segments in enumerate(transcriptions):
            words = [seg['word'] for seg in segments]
            video_paths = celebrity_video_paths.get(i, [])
            
            if video_paths:
                word_matches = voice_matcher.find_matching_words(words, video_paths)
                clips = voice_matcher.extract_word_clips(word_matches)
                celebrity_clips[i] = {
                    'clips': clips,
                    'timings': segments
                }
        
        progress_bar.progress(70)
        
        # Step 4: Synthesize celebrity speech
        status_text.text("🎙️ Synthesizing celebrity voices...")
        
        temp_dir = tempfile.mkdtemp()
        synthesized_videos = []
        
        for i, clip_data in celebrity_clips.items():
            words = [seg['word'] for seg in transcriptions[i]]
            output_path = os.path.join(temp_dir, f"celebrity_{i}.mp4")
            
            video_path = voice_matcher.synthesize_speech_from_clips(
                words,
                clip_data['clips'],
                output_path,
                clip_data['timings']
            )
            
            if video_path:
                synthesized_videos.append(video_path)
        
        progress_bar.progress(85)
        
        # Step 5: Combine videos and add subtitles
        status_text.text("🎬 Creating final video...")
        
        final_output = os.path.join(temp_dir, "final_output.mp4")
        
        if len(synthesized_videos) > 1:
            # Place videos side by side
            combined_video = video_processor.place_videos_side_by_side(
                synthesized_videos,
                final_output
            )
        else:
            combined_video = synthesized_videos[0] if synthesized_videos else None
        
        # Add subtitles
        if combined_video:
            all_subtitles = []
            for segments in transcriptions:
                for seg in segments:
                    all_subtitles.append({
                        'text': seg['word'],
                        'start': seg['start'],
                        'end': seg['end']
                    })
            
            final_with_subs = os.path.join(temp_dir, "final_with_subtitles.mp4")
            video_processor.add_subtitles_to_video(
                combined_video,
                all_subtitles,
                final_with_subs
            )
            
            # Add instrumental if provided
            if st.session_state.instrumental_file:
                final_with_music = os.path.join(temp_dir, "final_complete.mp4")
                video_processor.add_audio_to_video(
                    final_with_subs,
                    st.session_state.instrumental_file,
                    final_with_music
                )
                st.session_state.processed_video = final_with_music
            else:
                st.session_state.processed_video = final_with_subs
        
        progress_bar.progress(100)
        status_text.text("✅ Processing complete!")
        
        st.success("🎉 Your celebrity voice replacement video is ready!")
        
        if st.button("View Result"):
            st.session_state.step = 4
            st.rerun()
    
    except Exception as e:
        st.error(f"❌ Error during processing: {str(e)}")
        st.write("Please try again or adjust your settings.")
        
        if st.button("← Back to Mapping"):
            st.session_state.step = 2
            st.rerun()


def show_preview_step():
    st.header("Step 4: Preview & Download")
    
    if st.session_state.processed_video and os.path.exists(st.session_state.processed_video):
        st.success("✅ Video ready!")
        
        # Preview video
        st.subheader("Preview")
        st.video(st.session_state.processed_video)
        
        # Download button
        st.subheader("Download")
        with open(st.session_state.processed_video, 'rb') as f:
            video_bytes = f.read()
            st.download_button(
                label="📥 Download Video",
                data=video_bytes,
                file_name="celebrity_voice_replacement.mp4",
                mime="video/mp4"
            )
        
        # Video info
        video_info = video_processor.get_video_info(st.session_state.processed_video)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Duration", f"{video_info['duration']:.1f}s")
        with col2:
            st.metric("Resolution", f"{video_info['width']}x{video_info['height']}")
        with col3:
            st.metric("FPS", f"{video_info['fps']}")
    
    else:
        st.error("No processed video found. Please go back and process again.")
    
    st.markdown("---")
    
    if st.button("🔄 Start New Project"):
        # Reset session state
        st.session_state.step = 1
        st.session_state.acapella_files = []
        st.session_state.instrumental_file = None
        st.session_state.celebrity_mapping = {}
        st.session_state.processed_video = None
        st.rerun()


if __name__ == "__main__":
    main()
