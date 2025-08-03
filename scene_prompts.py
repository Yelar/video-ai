"""
Scene Prompt Generation Module
Uses OpenAI's API to break down large video prompts into individual scene prompts.
"""

import openai
from typing import List, Dict
import json
import logging
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScenePromptGenerator:
    def __init__(self):
        """Initialize the Scene Prompt Generator with OpenAI client."""
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL
        
    def generate_scene_prompts(self, large_video_prompt: str, max_scenes: int = None) -> List[Dict[str, str]]:
        """
        Generate individual scene prompts from a large video prompt.
        
        Args:
            large_video_prompt (str): The main video description/prompt
            max_scenes (int): Maximum number of scenes to generate
            
        Returns:
            List[Dict[str, str]]: List of scene prompts with metadata
        """
        if max_scenes is None:
            max_scenes = Config.MAX_SCENE_PROMPTS
            
        system_prompt = f"""
        You are a professional video director and scriptwriter. Your task is to break down a large video concept into individual scene prompts that can be used for video generation.
        
        Guidelines:
        1. Break the concept into {max_scenes} or fewer distinct scenes
        2. Each scene should be 5-10 seconds long when generated
        3. Ensure visual continuity between scenes
        4. Each scene prompt should be detailed and specific for video generation
        5. Include camera angles, lighting, and visual style when relevant
        6. Make sure scenes flow logically from one to the next
        7. Keep the overall theme and mood consistent
        
        Return your response as a JSON array with this structure:
        [
            {{
                "scene_number": 1,
                "duration": 5,
                "prompt": "Detailed scene description for video generation",
                "visual_notes": "Camera angle, lighting, style notes",
                "transition_hint": "How this scene connects to the next"
            }}
        ]
        """
        
        user_prompt = f"Break down this video concept into individual scenes: {large_video_prompt}"
        
        try:
            logger.info(f"Generating scene prompts for: {large_video_prompt[:100]}...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse JSON response
            try:
                scene_prompts = json.loads(content)
                logger.info(f"Generated {len(scene_prompts)} scene prompts")
                return scene_prompts
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract JSON from the response
                logger.warning("Failed to parse JSON directly, attempting to extract...")
                return self._extract_json_from_response(content)
                
        except Exception as e:
            logger.error(f"Error generating scene prompts: {str(e)}")
            # Return a fallback single scene
            return [{
                "scene_number": 1,
                "duration": Config.VIDEO_DURATION_PER_SCENE,
                "prompt": large_video_prompt,
                "visual_notes": "Standard cinematic shot",
                "transition_hint": "End scene"
            }]
    
    def _extract_json_from_response(self, content: str) -> List[Dict[str, str]]:
        """
        Extract JSON array from response content if direct parsing fails.
        
        Args:
            content (str): Response content that might contain JSON
            
        Returns:
            List[Dict[str, str]]: Extracted scene prompts
        """
        try:
            # Look for JSON array in the content
            start_idx = content.find('[')
            end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx:end_idx]
                return json.loads(json_str)
            else:
                raise ValueError("No JSON array found in response")
                
        except Exception as e:
            logger.error(f"Failed to extract JSON: {str(e)}")
            # Return fallback
            return [{
                "scene_number": 1,
                "duration": Config.VIDEO_DURATION_PER_SCENE,
                "prompt": "Video generation prompt",
                "visual_notes": "Standard shot",
                "transition_hint": "End"
            }]
    
    def refine_scene_prompt(self, scene_prompt: str, previous_scene_context: str = None) -> str:
        """
        Refine a scene prompt for better video generation results.
        
        Args:
            scene_prompt (str): Original scene prompt
            previous_scene_context (str): Context from previous scene for continuity
            
        Returns:
            str: Refined scene prompt
        """
        system_prompt = """
        You are a video generation expert. Refine the given scene prompt to be more effective for AI video generation.
        
        Guidelines:
        - Be specific about visual elements
        - Include camera movement and angles
        - Specify lighting and mood
        - Keep prompts under 200 words
        - Ensure the prompt is clear and actionable
        """
        
        user_prompt = f"Refine this scene prompt for video generation: {scene_prompt}"
        if previous_scene_context:
            user_prompt += f"\n\nPrevious scene context for continuity: {previous_scene_context}"
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.5,
                max_tokens=300
            )
            
            refined_prompt = response.choices[0].message.content.strip()
            logger.info("Scene prompt refined successfully")
            return refined_prompt
            
        except Exception as e:
            logger.error(f"Error refining scene prompt: {str(e)}")
            return scene_prompt  # Return original if refinement fails