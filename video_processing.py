"""
Video processing utilities for composition and subtitle rendering.
"""

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (VideoFileClip, AudioFileClip, CompositeVideoClip, 
                            concatenate_videoclips, ImageClip, TextClip)
from typing import List, Dict, Tuple, Optional
import tempfile
import os


class VideoProcessor:
    """Handles video composition, subtitle rendering, and effects."""
    
    def __init__(self, output_size: Tuple[int, int] = (1920, 1080)):
        self.output_size = output_size
        self.fps = 30
    
    def create_subtitle_frame(self, text: str, size: Tuple[int, int], 
                             font_size: int = 60) -> np.ndarray:
        """
        Create a frame with subtitle text (white with black outline).
        
        Args:
            text: Subtitle text
            size: Frame size (width, height)
            font_size: Font size for text
            
        Returns:
            Frame as numpy array
        """
        # Create transparent image
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Try to use a nice font, fall back to default
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
        
        # Get text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Center text at bottom of frame
        x = (size[0] - text_width) // 2
        y = size[1] - text_height - 50
        
        # Draw black outline (stroke)
        outline_width = 3
        for adj_x in range(-outline_width, outline_width + 1):
            for adj_y in range(-outline_width, outline_width + 1):
                draw.text((x + adj_x, y + adj_y), text, font=font, fill=(0, 0, 0, 255))
        
        # Draw white text
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
        
        # Convert to numpy array
        frame = np.array(img)
        return frame
    
    def add_subtitles_to_video(self, video_path: str, subtitles: List[Dict], 
                               output_path: str) -> str:
        """
        Add subtitles to video.
        
        Args:
            video_path: Path to input video
            subtitles: List of subtitle dicts with 'text', 'start', 'end'
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        video = VideoFileClip(video_path)
        
        # Create subtitle clips
        subtitle_clips = []
        for sub in subtitles:
            txt_clip = TextClip(
                sub['text'],
                fontsize=60,
                color='white',
                stroke_color='black',
                stroke_width=2,
                font='DejaVu-Sans-Bold',
                method='caption',
                size=(video.w, None)
            ).set_position(('center', 'bottom')).set_start(sub['start']).set_duration(sub['end'] - sub['start'])
            
            subtitle_clips.append(txt_clip)
        
        # Composite video with subtitles
        if subtitle_clips:
            final_video = CompositeVideoClip([video] + subtitle_clips)
        else:
            final_video = video
        
        final_video.write_videofile(output_path, codec='libx264', audio_codec='aac', 
                                    fps=self.fps, verbose=False, logger=None)
        
        video.close()
        return output_path
    
    def place_videos_side_by_side(self, video_paths: List[str], 
                                  output_path: str) -> str:
        """
        Place multiple videos side by side.
        
        Args:
            video_paths: List of video file paths
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        if not video_paths:
            return None
        
        if len(video_paths) == 1:
            return video_paths[0]
        
        # Load all videos
        clips = [VideoFileClip(path) for path in video_paths]
        
        # Get max duration
        max_duration = max(clip.duration for clip in clips)
        
        # Resize clips to fit side by side
        target_width = self.output_size[0] // len(clips)
        target_height = self.output_size[1]
        
        resized_clips = []
        for clip in clips:
            # Resize maintaining aspect ratio
            aspect_ratio = clip.w / clip.h
            if target_width / target_height > aspect_ratio:
                new_height = target_height
                new_width = int(target_height * aspect_ratio)
            else:
                new_width = target_width
                new_height = int(target_width / aspect_ratio)
            
            resized = clip.resize((new_width, new_height))
            
            # Loop if shorter than max duration
            if resized.duration < max_duration:
                resized = resized.loop(duration=max_duration)
            else:
                resized = resized.set_duration(max_duration)
            
            resized_clips.append(resized)
        
        # Position clips side by side
        positioned_clips = []
        x_offset = 0
        for clip in resized_clips:
            positioned = clip.set_position((x_offset, (target_height - clip.h) // 2))
            positioned_clips.append(positioned)
            x_offset += target_width
        
        # Composite
        final = CompositeVideoClip(positioned_clips, size=self.output_size)
        final.write_videofile(output_path, codec='libx264', audio_codec='aac',
                            fps=self.fps, verbose=False, logger=None)
        
        # Clean up
        for clip in clips:
            clip.close()
        
        return output_path
    
    def concatenate_video_clips(self, video_paths: List[str], 
                               output_path: str) -> str:
        """
        Concatenate multiple video clips into one.
        
        Args:
            video_paths: List of video file paths
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        if not video_paths:
            return None
        
        clips = [VideoFileClip(path) for path in video_paths]
        final = concatenate_videoclips(clips, method="compose")
        final.write_videofile(output_path, codec='libx264', audio_codec='aac',
                            fps=self.fps, verbose=False, logger=None)
        
        for clip in clips:
            clip.close()
        
        return output_path
    
    def add_audio_to_video(self, video_path: str, audio_path: str, 
                          output_path: str) -> str:
        """
        Replace or add audio track to video.
        
        Args:
            video_path: Path to input video
            audio_path: Path to audio file
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        video = VideoFileClip(video_path)
        audio = AudioFileClip(audio_path)
        
        # Adjust video duration to match audio if needed
        if video.duration < audio.duration:
            video = video.loop(duration=audio.duration)
        elif video.duration > audio.duration:
            video = video.set_duration(audio.duration)
        
        final = video.set_audio(audio)
        final.write_videofile(output_path, codec='libx264', audio_codec='aac',
                            fps=self.fps, verbose=False, logger=None)
        
        video.close()
        audio.close()
        
        return output_path
    
    def create_video_from_image(self, image_path: str, duration: float, 
                               output_path: str) -> str:
        """
        Create a video from a static image.
        
        Args:
            image_path: Path to image file
            duration: Duration in seconds
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        clip = ImageClip(image_path, duration=duration)
        clip.write_videofile(output_path, codec='libx264', fps=self.fps,
                           verbose=False, logger=None)
        clip.close()
        return output_path
    
    def extract_video_segment(self, video_path: str, start_time: float, 
                             end_time: float, output_path: str) -> str:
        """
        Extract a segment from a video.
        
        Args:
            video_path: Path to input video
            start_time: Start time in seconds
            end_time: End time in seconds
            output_path: Path to save output segment
            
        Returns:
            Path to output segment
        """
        video = VideoFileClip(video_path)
        segment = video.subclip(start_time, end_time)
        segment.write_videofile(output_path, codec='libx264', audio_codec='aac',
                              fps=self.fps, verbose=False, logger=None)
        video.close()
        return output_path
    
    def resize_video(self, video_path: str, size: Tuple[int, int], 
                    output_path: str) -> str:
        """
        Resize video to specified dimensions.
        
        Args:
            video_path: Path to input video
            size: Target size (width, height)
            output_path: Path to save output video
            
        Returns:
            Path to output video
        """
        video = VideoFileClip(video_path)
        resized = video.resize(size)
        resized.write_videofile(output_path, codec='libx264', audio_codec='aac',
                              fps=self.fps, verbose=False, logger=None)
        video.close()
        return output_path
    
    def get_video_info(self, video_path: str) -> Dict:
        """
        Get information about a video file.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video information
        """
        video = VideoFileClip(video_path)
        info = {
            'duration': video.duration,
            'fps': video.fps,
            'size': video.size,
            'width': video.w,
            'height': video.h,
            'has_audio': video.audio is not None
        }
        video.close()
        return info
