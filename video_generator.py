"""
Video Generation Module
Handles video generation using Veo3 and Veo2 APIs.
"""

import asyncio
import httpx
import cv2
import numpy as np
from typing import Optional, Dict, Any, List
import json
import os
import logging
from pathlib import Path
import time
from tenacity import retry, stop_after_attempt, wait_exponential
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoGenerator:
    def __init__(self):
        """Initialize the Video Generator with API configurations."""
        self.veo3_api_key = Config.VEO3_API_KEY
        self.veo3_api_url = Config.VEO3_API_URL
        self.veo2_api_key = Config.VEO2_API_KEY
        self.veo2_api_url = Config.VEO2_API_URL
        
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_first_scene(self, scene_prompt: str, output_path: str) -> Dict[str, Any]:
        """
        Generate the first scene using Veo3 API.
        
        Args:
            scene_prompt (str): The prompt for the first scene
            output_path (str): Path where the generated video will be saved
            
        Returns:
            Dict[str, Any]: Generation result with video path and metadata
        """
        logger.info(f"Generating first scene with Veo3: {scene_prompt[:50]}...")
        
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                # Prepare the request payload for Veo3
                payload = {
                    "prompt": scene_prompt,
                    "duration": Config.VIDEO_DURATION_PER_SCENE,
                    "resolution": "1280x720",
                    "fps": 24,
                    "style": "cinematic"
                }
                
                headers = {
                    "Authorization": f"Bearer {self.veo3_api_key}",
                    "Content-Type": "application/json"
                }
                
                # Make the API request
                response = await client.post(
                    self.veo3_api_url,
                    json=payload,
                    headers=headers
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # For demo purposes, create a placeholder video
                    # In real implementation, you would download the generated video
                    await self._create_placeholder_video(output_path, scene_prompt, "VEO3")
                    
                    # Extract the last frame for continuity
                    last_frame_path = await self._extract_last_frame(output_path)
                    
                    return {
                        "success": True,
                        "video_path": output_path,
                        "last_frame_path": last_frame_path,
                        "duration": Config.VIDEO_DURATION_PER_SCENE,
                        "api_used": "VEO3",
                        "metadata": result.get("metadata", {})
                    }
                else:
                    logger.error(f"Veo3 API error: {response.status_code} - {response.text}")
                    # Create fallback video
                    await self._create_placeholder_video(output_path, scene_prompt, "VEO3_FALLBACK")
                    return {
                        "success": False,
                        "video_path": output_path,
                        "error": f"API Error: {response.status_code}",
                        "api_used": "VEO3"
                    }
                    
        except Exception as e:
            logger.error(f"Error generating first scene: {str(e)}")
            # Create fallback video
            await self._create_placeholder_video(output_path, scene_prompt, "VEO3_ERROR")
            return {
                "success": False,
                "video_path": output_path,
                "error": str(e),
                "api_used": "VEO3"
            }
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_subsequent_scene(self, scene_prompt: str, previous_frame_path: str, output_path: str) -> Dict[str, Any]:
        """
        Generate subsequent scenes using Veo2 API with image-to-video.
        
        Args:
            scene_prompt (str): The prompt for the scene
            previous_frame_path (str): Path to the last frame of the previous scene
            output_path (str): Path where the generated video will be saved
            
        Returns:
            Dict[str, Any]: Generation result with video path and metadata
        """
        logger.info(f"Generating subsequent scene with Veo2: {scene_prompt[:50]}...")
        
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                # Read the previous frame
                with open(previous_frame_path, 'rb') as f:
                    image_data = f.read()
                
                # Prepare the request for Veo2 (image-to-video)
                files = {
                    'image': ('previous_frame.jpg', image_data, 'image/jpeg')
                }
                
                data = {
                    'prompt': scene_prompt,
                    'duration': Config.VIDEO_DURATION_PER_SCENE,
                    'resolution': '1280x720',
                    'fps': 24,
                    'style': 'cinematic'
                }
                
                headers = {
                    "Authorization": f"Bearer {self.veo2_api_key}"
                }
                
                # Make the API request
                response = await client.post(
                    self.veo2_api_url,
                    files=files,
                    data=data,
                    headers=headers
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # For demo purposes, create a placeholder video
                    # In real implementation, you would download the generated video
                    await self._create_placeholder_video(output_path, scene_prompt, "VEO2")
                    
                    # Extract the last frame for the next scene
                    last_frame_path = await self._extract_last_frame(output_path)
                    
                    return {
                        "success": True,
                        "video_path": output_path,
                        "last_frame_path": last_frame_path,
                        "duration": Config.VIDEO_DURATION_PER_SCENE,
                        "api_used": "VEO2",
                        "metadata": result.get("metadata", {})
                    }
                else:
                    logger.error(f"Veo2 API error: {response.status_code} - {response.text}")
                    # Create fallback video
                    await self._create_placeholder_video(output_path, scene_prompt, "VEO2_FALLBACK")
                    return {
                        "success": False,
                        "video_path": output_path,
                        "error": f"API Error: {response.status_code}",
                        "api_used": "VEO2"
                    }
                    
        except Exception as e:
            logger.error(f"Error generating subsequent scene: {str(e)}")
            # Create fallback video
            await self._create_placeholder_video(output_path, scene_prompt, "VEO2_ERROR")
            return {
                "success": False,
                "video_path": output_path,
                "error": str(e),
                "api_used": "VEO2"
            }
    
    async def _create_placeholder_video(self, output_path: str, prompt: str, api_type: str):
        """
        Create a placeholder video for demonstration purposes.
        
        Args:
            output_path (str): Path where the video will be saved
            prompt (str): The scene prompt
            api_type (str): The API type used
        """
        try:
            # Create a simple video with text overlay
            width, height = 1280, 720
            fps = 24
            duration = Config.VIDEO_DURATION_PER_SCENE
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            # Generate frames
            total_frames = fps * duration
            
            for frame_num in range(total_frames):
                # Create a gradient background
                frame = np.zeros((height, width, 3), dtype=np.uint8)
                
                # Create gradient effect
                gradient = np.linspace(0, 255, width, dtype=np.uint8)
                for i in range(height):
                    intensity = int(128 + 127 * np.sin(2 * np.pi * frame_num / total_frames + i * 0.01))
                    frame[i, :, 0] = gradient * intensity // 255  # Blue channel
                    frame[i, :, 1] = gradient * (255 - intensity) // 255  # Green channel
                    frame[i, :, 2] = 128  # Red channel
                
                # Add text overlay
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 1.0
                color = (255, 255, 255)
                thickness = 2
                
                # API type text
                cv2.putText(frame, f"Generated with {api_type}", (50, 50), font, font_scale, color, thickness)
                
                # Prompt text (truncated)
                prompt_text = prompt[:60] + "..." if len(prompt) > 60 else prompt
                y_offset = 100
                for i, line in enumerate(prompt_text.split('\n')[:3]):  # Max 3 lines
                    cv2.putText(frame, line, (50, y_offset + i * 40), font, 0.7, color, thickness)
                
                # Frame counter
                cv2.putText(frame, f"Frame: {frame_num + 1}/{total_frames}", (50, height - 50), font, 0.7, color, thickness)
                
                out.write(frame)
            
            out.release()
            logger.info(f"Created placeholder video: {output_path}")
            
        except Exception as e:
            logger.error(f"Error creating placeholder video: {str(e)}")
    
    async def _extract_last_frame(self, video_path: str) -> str:
        """
        Extract the last frame from a video file.
        
        Args:
            video_path (str): Path to the video file
            
        Returns:
            str: Path to the extracted last frame image
        """
        try:
            # Create output path for the frame
            video_name = Path(video_path).stem
            frame_path = os.path.join(Config.TEMP_DIR, f"{video_name}_last_frame.jpg")
            
            # Open video file
            cap = cv2.VideoCapture(video_path)
            
            # Get total frame count
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Go to the last frame
            cap.set(cv2.CAP_PROP_POS_FRAMES, total_frames - 1)
            
            # Read the last frame
            ret, frame = cap.read()
            
            if ret:
                # Save the frame
                cv2.imwrite(frame_path, frame)
                logger.info(f"Extracted last frame: {frame_path}")
            else:
                logger.error("Failed to extract last frame")
                # Create a placeholder frame
                placeholder_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
                cv2.imwrite(frame_path, placeholder_frame)
            
            cap.release()
            return frame_path
            
        except Exception as e:
            logger.error(f"Error extracting last frame: {str(e)}")
            # Create a placeholder frame
            frame_path = os.path.join(Config.TEMP_DIR, f"placeholder_last_frame.jpg")
            placeholder_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
            cv2.imwrite(frame_path, placeholder_frame)
            return frame_path
    
    async def generate_video_sequence(self, scene_prompts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate a sequence of videos from scene prompts.
        
        Args:
            scene_prompts (List[Dict[str, Any]]): List of scene prompts
            
        Returns:
            List[Dict[str, Any]]: List of generation results
        """
        results = []
        previous_frame_path = None
        
        for i, scene in enumerate(scene_prompts):
            scene_num = scene.get('scene_number', i + 1)
            prompt = scene['prompt']
            
            # Create output path for this scene
            output_path = os.path.join(Config.TEMP_DIR, f"scene_{scene_num:03d}.mp4")
            
            if i == 0:
                # First scene uses Veo3
                result = await self.generate_first_scene(prompt, output_path)
            else:
                # Subsequent scenes use Veo2 with previous frame
                result = await self.generate_subsequent_scene(prompt, previous_frame_path, output_path)
            
            # Update previous frame path for next iteration
            if result.get('success') and 'last_frame_path' in result:
                previous_frame_path = result['last_frame_path']
            
            result['scene_number'] = scene_num
            result['scene_prompt'] = prompt
            results.append(result)
            
            logger.info(f"Completed scene {scene_num}/{len(scene_prompts)}")
        
        return results