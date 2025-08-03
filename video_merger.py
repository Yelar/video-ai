"""
Video Merger Module
Handles merging multiple video segments into a single final video.
"""

import os
import logging
from typing import List, Dict, Any, Optional
try:
    from moviepy.editor import VideoFileClip, concatenate_videoclips, CompositeVideoClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    VideoFileClip = None
    concatenate_videoclips = None
    CompositeVideoClip = None
from pathlib import Path
import asyncio
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoMerger:
    def __init__(self):
        """Initialize the Video Merger."""
        self.temp_dir = Config.TEMP_DIR
        self.output_dir = Config.OUTPUT_DIR
        
        if not MOVIEPY_AVAILABLE:
            logger.warning("MoviePy not available. Video merging functionality will be limited.")
        
    def merge_video_segments(self, video_results: List[Dict[str, Any]], output_filename: str = None) -> Dict[str, Any]:
        """
        Merge multiple video segments into a single final video.
        
        Args:
            video_results (List[Dict[str, Any]]): List of video generation results
            output_filename (str): Optional custom filename for output
            
        Returns:
            Dict[str, Any]: Merge result with final video path and metadata
        """
        if not MOVIEPY_AVAILABLE:
            return {
                "success": False,
                "error": "MoviePy not available. Please install moviepy to enable video merging."
            }
        
        try:
            # Filter successful video generations
            successful_videos = [result for result in video_results if result.get('success', False)]
            
            if not successful_videos:
                logger.error("No successful video segments to merge")
                return {
                    "success": False,
                    "error": "No successful video segments available for merging"
                }
            
            logger.info(f"Merging {len(successful_videos)} video segments...")
            
            # Load video clips
            clips = []
            total_duration = 0
            
            for i, result in enumerate(successful_videos):
                video_path = result['video_path']
                
                if os.path.exists(video_path):
                    try:
                        clip = VideoFileClip(video_path)
                        clips.append(clip)
                        total_duration += clip.duration
                        logger.info(f"Loaded segment {i+1}: {video_path} (duration: {clip.duration:.2f}s)")
                    except Exception as e:
                        logger.warning(f"Failed to load video segment {video_path}: {str(e)}")
                else:
                    logger.warning(f"Video file not found: {video_path}")
            
            if not clips:
                logger.error("No valid video clips to merge")
                return {
                    "success": False,
                    "error": "No valid video clips found for merging"
                }
            
            # Create output filename
            if not output_filename:
                timestamp = int(asyncio.get_event_loop().time())
                output_filename = f"merged_video_{timestamp}.mp4"
            
            output_path = os.path.join(self.output_dir, output_filename)
            
            # Merge videos
            logger.info("Concatenating video clips...")
            final_video = concatenate_videoclips(clips, method="compose")
            
            # Add transitions (optional)
            # final_video = self._add_transitions(clips)
            
            # Write the final video
            logger.info(f"Writing final video to: {output_path}")
            final_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                fps=24
            )
            
            # Clean up clips
            for clip in clips:
                clip.close()
            final_video.close()
            
            # Get final video info
            final_clip = VideoFileClip(output_path)
            final_duration = final_clip.duration
            final_size = os.path.getsize(output_path)
            final_clip.close()
            
            logger.info(f"Successfully merged video: {output_path}")
            logger.info(f"Final duration: {final_duration:.2f}s, Size: {final_size / (1024*1024):.2f}MB")
            
            return {
                "success": True,
                "output_path": output_path,
                "duration": final_duration,
                "file_size": final_size,
                "segments_merged": len(successful_videos),
                "total_segments": len(video_results)
            }
            
        except Exception as e:
            logger.error(f"Error merging video segments: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _add_transitions(self, clips: List[VideoFileClip], transition_duration: float = 0.5) -> CompositeVideoClip:
        """
        Add smooth transitions between video segments.
        
        Args:
            clips (List[VideoFileClip]): List of video clips
            transition_duration (float): Duration of transition effect in seconds
            
        Returns:
            CompositeVideoClip: Video with transitions
        """
        try:
            if len(clips) <= 1:
                return concatenate_videoclips(clips)
            
            # Create transitions
            final_clips = []
            
            for i, clip in enumerate(clips):
                if i == 0:
                    # First clip - no fade in
                    if len(clips) > 1:
                        # Fade out at the end
                        clip = clip.fadeout(transition_duration)
                    final_clips.append(clip)
                elif i == len(clips) - 1:
                    # Last clip - fade in at the beginning
                    clip = clip.fadein(transition_duration)
                    final_clips.append(clip)
                else:
                    # Middle clips - fade in and out
                    clip = clip.fadein(transition_duration).fadeout(transition_duration)
                    final_clips.append(clip)
            
            # Concatenate with cross-fade effect
            return concatenate_videoclips(final_clips, method="compose")
            
        except Exception as e:
            logger.warning(f"Failed to add transitions: {str(e)}, using simple concatenation")
            return concatenate_videoclips(clips)
    
    def add_intro_outro(self, video_path: str, intro_text: str = None, outro_text: str = None) -> str:
        """
        Add intro and outro text clips to the video.
        
        Args:
            video_path (str): Path to the main video
            intro_text (str): Text for intro clip
            outro_text (str): Text for outro clip
            
        Returns:
            str: Path to the video with intro/outro
        """
        try:
            main_clip = VideoFileClip(video_path)
            clips = []
            
            # Add intro
            if intro_text:
                from moviepy.editor import TextClip
                intro_clip = TextClip(intro_text, fontsize=50, color='white', font='Arial-Bold')
                intro_clip = intro_clip.set_duration(3).set_position('center')
                intro_clip = intro_clip.set_background_color('black')
                clips.append(intro_clip)
            
            # Add main video
            clips.append(main_clip)
            
            # Add outro
            if outro_text:
                from moviepy.editor import TextClip
                outro_clip = TextClip(outro_text, fontsize=50, color='white', font='Arial-Bold')
                outro_clip = outro_clip.set_duration(3).set_position('center')
                outro_clip = outro_clip.set_background_color('black')
                clips.append(outro_clip)
            
            # Concatenate all clips
            final_video = concatenate_videoclips(clips)
            
            # Create output path
            video_name = Path(video_path).stem
            output_path = os.path.join(self.output_dir, f"{video_name}_with_intro_outro.mp4")
            
            # Write the final video
            final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
            
            # Clean up
            for clip in clips:
                clip.close()
            final_video.close()
            
            logger.info(f"Added intro/outro to video: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error adding intro/outro: {str(e)}")
            return video_path
    
    def cleanup_temp_files(self, video_results: List[Dict[str, Any]]):
        """
        Clean up temporary video files after merging.
        
        Args:
            video_results (List[Dict[str, Any]]): List of video generation results
        """
        try:
            logger.info("Cleaning up temporary files...")
            
            for result in video_results:
                # Remove temporary video files
                if 'video_path' in result and os.path.exists(result['video_path']):
                    os.remove(result['video_path'])
                    logger.debug(f"Removed: {result['video_path']}")
                
                # Remove temporary frame files
                if 'last_frame_path' in result and os.path.exists(result['last_frame_path']):
                    os.remove(result['last_frame_path'])
                    logger.debug(f"Removed: {result['last_frame_path']}")
            
            logger.info("Temporary files cleaned up successfully")
            
        except Exception as e:
            logger.warning(f"Error during cleanup: {str(e)}")
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """
        Get information about a video file.
        
        Args:
            video_path (str): Path to the video file
            
        Returns:
            Dict[str, Any]: Video information
        """
        try:
            if not os.path.exists(video_path):
                return {"error": "Video file not found"}
            
            clip = VideoFileClip(video_path)
            
            info = {
                "duration": clip.duration,
                "fps": clip.fps,
                "size": clip.size,
                "file_size": os.path.getsize(video_path),
                "has_audio": clip.audio is not None
            }
            
            clip.close()
            return info
            
        except Exception as e:
            logger.error(f"Error getting video info: {str(e)}")
            return {"error": str(e)}