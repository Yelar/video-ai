"""
Video AI Application
Main Gradio interface for generating videos from large prompts using scene breakdown.
"""

import gradio as gr
import asyncio
import logging
import os
import time
from typing import List, Dict, Any, Optional, Tuple
import json

# Import our custom modules
from config import Config
from scene_prompts import ScenePromptGenerator
from video_generator import VideoGenerator
from video_merger import VideoMerger

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoAIApp:
    def __init__(self):
        """Initialize the Video AI Application."""
        try:
            # Create necessary directories
            Config.create_directories()
            
            # Validate configuration
            Config.validate_config()
            
            # Initialize components
            self.scene_generator = ScenePromptGenerator()
            self.video_generator = VideoGenerator()
            self.video_merger = VideoMerger()
            
            logger.info("Video AI Application initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize application: {str(e)}")
            # Continue with limited functionality
            self.scene_generator = None
            self.video_generator = None
            self.video_merger = None
    
    async def generate_complete_video(
        self,
        large_prompt: str,
        max_scenes: int = 5,
        progress_callback=None
    ) -> Tuple[Optional[str], str, List[Dict[str, Any]]]:
        """
        Generate a complete video from a large prompt.
        
        Args:
            large_prompt (str): The main video description
            max_scenes (int): Maximum number of scenes to generate
            progress_callback: Callback function for progress updates
            
        Returns:
            Tuple[Optional[str], str, List[Dict[str, Any]]]: (video_path, status_message, scene_details)
        """
        if not all([self.scene_generator, self.video_generator, self.video_merger]):
            return None, "❌ Application not properly initialized. Please check your API keys.", []
        
        try:
            status_log = []
            
            # Step 1: Generate scene prompts
            if progress_callback:
                progress_callback(0.1, "🎬 Generating scene prompts...")
            
            status_log.append("🎬 Generating scene prompts using OpenAI...")
            scene_prompts = self.scene_generator.generate_scene_prompts(large_prompt, max_scenes)
            
            if not scene_prompts:
                return None, "❌ Failed to generate scene prompts", []
            
            status_log.append(f"✅ Generated {len(scene_prompts)} scene prompts")
            
            # Step 2: Generate videos for each scene
            if progress_callback:
                progress_callback(0.2, "🎥 Generating video segments...")
            
            status_log.append("🎥 Starting video generation...")
            video_results = await self.video_generator.generate_video_sequence(scene_prompts)
            
            successful_videos = [r for r in video_results if r.get('success', False)]
            status_log.append(f"✅ Generated {len(successful_videos)}/{len(scene_prompts)} video segments")
            
            if not successful_videos:
                return None, "❌ Failed to generate any video segments", scene_prompts
            
            # Step 3: Merge video segments
            if progress_callback:
                progress_callback(0.8, "🔗 Merging video segments...")
            
            status_log.append("🔗 Merging video segments...")
            merge_result = self.video_merger.merge_video_segments(video_results)
            
            if not merge_result.get('success', False):
                return None, f"❌ Failed to merge videos: {merge_result.get('error', 'Unknown error')}", scene_prompts
            
            status_log.append(f"✅ Successfully merged {merge_result['segments_merged']} segments")
            status_log.append(f"🎉 Final video: {merge_result['duration']:.1f}s, {merge_result['file_size']/(1024*1024):.1f}MB")
            
            # Clean up temporary files
            self.video_merger.cleanup_temp_files(video_results)
            
            # Prepare scene details for display
            scene_details = []
            for i, (prompt, result) in enumerate(zip(scene_prompts, video_results)):
                scene_details.append({
                    "scene_number": i + 1,
                    "prompt": prompt.get('prompt', 'N/A'),
                    "status": "✅ Success" if result.get('success') else f"❌ Failed: {result.get('error', 'Unknown')}",
                    "api_used": result.get('api_used', 'N/A'),
                    "duration": result.get('duration', 0)
                })
            
            if progress_callback:
                progress_callback(1.0, "🎉 Video generation complete!")
            
            return merge_result['output_path'], "\\n".join(status_log), scene_details
            
        except Exception as e:
            logger.error(f"Error in complete video generation: {str(e)}")
            return None, f"❌ Error: {str(e)}", []
    
    def generate_scene_prompts_only(self, large_prompt: str, max_scenes: int = 5) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Generate only scene prompts without video generation.
        
        Args:
            large_prompt (str): The main video description
            max_scenes (int): Maximum number of scenes
            
        Returns:
            Tuple[str, List[Dict[str, Any]]]: (status_message, scene_prompts)
        """
        if not self.scene_generator:
            return "❌ Scene generator not initialized", []
        
        try:
            scene_prompts = self.scene_generator.generate_scene_prompts(large_prompt, max_scenes)
            
            if scene_prompts:
                return f"✅ Generated {len(scene_prompts)} scene prompts", scene_prompts
            else:
                return "❌ Failed to generate scene prompts", []
                
        except Exception as e:
            logger.error(f"Error generating scene prompts: {str(e)}")
            return f"❌ Error: {str(e)}", []

def create_gradio_interface():
    """Create and configure the Gradio interface."""
    
    # Initialize the application
    app = VideoAIApp()
    
    # Define the main video generation function for Gradio
    def generate_video_gradio(large_prompt: str, max_scenes: int, progress=gr.Progress()) -> Tuple[Optional[str], str, str]:
        """Wrapper function for Gradio interface."""
        if not large_prompt.strip():
            return None, "❌ Please enter a video prompt", ""
        
        def progress_callback(progress_val, message):
            progress(progress_val, desc=message)
        
        # Run the async function
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            video_path, status, scene_details = loop.run_until_complete(
                app.generate_complete_video(large_prompt, max_scenes, progress_callback)
            )
            
            # Format scene details for display
            scene_details_text = ""
            if scene_details:
                scene_details_text = "\\n\\n📋 **Scene Breakdown:**\\n"
                for detail in scene_details:
                    scene_details_text += f"\\n**Scene {detail['scene_number']}** ({detail['api_used']})\\n"
                    scene_details_text += f"Status: {detail['status']}\\n"
                    scene_details_text += f"Prompt: {detail['prompt'][:100]}...\\n"
            
            return video_path, status, scene_details_text
            
        finally:
            loop.close()
    
    def generate_prompts_only_gradio(large_prompt: str, max_scenes: int) -> Tuple[str, str]:
        """Generate scene prompts only for preview."""
        if not large_prompt.strip():
            return "❌ Please enter a video prompt", ""
        
        status, scene_prompts = app.generate_scene_prompts_only(large_prompt, max_scenes)
        
        # Format scene prompts for display
        prompts_text = ""
        if scene_prompts:
            prompts_text = "\\n\\n📋 **Generated Scene Prompts:**\\n"
            for i, prompt in enumerate(scene_prompts, 1):
                prompts_text += f"\\n**Scene {i}:**\\n"
                prompts_text += f"📝 {prompt.get('prompt', 'N/A')}\\n"
                prompts_text += f"⏱️ Duration: {prompt.get('duration', 5)}s\\n"
                if 'visual_notes' in prompt:
                    prompts_text += f"🎨 Notes: {prompt['visual_notes']}\\n"
        
        return status, prompts_text
    
    # Create the Gradio interface
    with gr.Blocks(title="Video AI Generator", theme=gr.themes.Soft()) as demo:
        gr.Markdown("""
        # 🎬 Video AI Generator
        
        Transform your ideas into videos using AI! Enter a detailed description and watch as it's broken down into scenes and generated using advanced video AI models.
        
        **How it works:**
        1. 🧠 **AI Scene Planning**: Your prompt is analyzed and broken into optimal scenes
        2. 🎥 **Video Generation**: Each scene is generated using Veo3 (first scene) and Veo2 (subsequent scenes)
        3. 🔗 **Smart Merging**: All scenes are seamlessly combined into your final video
        """)
        
        with gr.Tab("🎬 Full Video Generation"):
            with gr.Row():
                with gr.Column(scale=2):
                    large_prompt_input = gr.Textbox(
                        label="📝 Video Description",
                        placeholder="Describe your video in detail. For example: 'A cinematic journey through a mystical forest where a young explorer discovers ancient ruins, encounters magical creatures, and uncovers a hidden treasure that glows with ethereal light.'",
                        lines=5,
                        max_lines=10
                    )
                    
                    with gr.Row():
                        max_scenes_input = gr.Slider(
                            minimum=1,
                            maximum=10,
                            value=5,
                            step=1,
                            label="🎭 Maximum Scenes",
                            info="Number of scenes to break your video into"
                        )
                        
                        generate_btn = gr.Button("🚀 Generate Video", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    gr.Markdown("""
                    ### 💡 Tips for Better Results:
                    - Be descriptive and specific
                    - Include visual details (lighting, camera angles, mood)
                    - Mention the story progression
                    - Specify the overall tone/genre
                    
                    ### ⚡ Current Status:
                    - Using OpenAI for scene breakdown
                    - Veo3 for first scene generation
                    - Veo2 for scene continuity
                    """)
            
            with gr.Row():
                status_output = gr.Textbox(
                    label="📊 Generation Status",
                    lines=8,
                    max_lines=15,
                    interactive=False
                )
                
                scene_details_output = gr.Textbox(
                    label="🎬 Scene Details",
                    lines=8,
                    max_lines=15,
                    interactive=False
                )
            
            video_output = gr.Video(
                label="🎥 Generated Video",
                height=400
            )
        
        with gr.Tab("📋 Scene Preview"):
            gr.Markdown("""
            ## Preview Scene Breakdown
            Test how your prompt will be broken down into scenes before generating the full video.
            """)
            
            with gr.Row():
                with gr.Column():
                    preview_prompt_input = gr.Textbox(
                        label="📝 Video Description",
                        placeholder="Enter your video description to see how it will be broken into scenes...",
                        lines=4
                    )
                    
                    with gr.Row():
                        preview_max_scenes = gr.Slider(
                            minimum=1,
                            maximum=10,
                            value=5,
                            step=1,
                            label="🎭 Maximum Scenes"
                        )
                        
                        preview_btn = gr.Button("🔍 Preview Scenes", variant="secondary")
            
            with gr.Row():
                preview_status = gr.Textbox(
                    label="📊 Status",
                    lines=2,
                    interactive=False
                )
                
                scene_prompts_output = gr.Textbox(
                    label="🎬 Scene Prompts",
                    lines=15,
                    max_lines=20,
                    interactive=False
                )
        
        with gr.Tab("ℹ️ About"):
            gr.Markdown("""
            ## 🎬 About Video AI Generator
            
            This application uses advanced AI models to transform your creative ideas into professional-quality videos.
            
            ### 🔧 Technology Stack:
            - **Scene Planning**: OpenAI GPT-4 for intelligent scene breakdown
            - **Video Generation**: 
              - Veo3 for initial scene creation
              - Veo2 for scene-to-scene continuity
            - **Video Processing**: MoviePy for professional merging and effects
            
            ### 🚀 Features:
            - ✅ Intelligent scene breakdown from complex prompts
            - ✅ Seamless scene transitions using image-to-video
            - ✅ Professional video merging with smooth transitions
            - ✅ Real-time generation progress tracking
            - ✅ Detailed scene-by-scene reporting
            
            ### 📋 Requirements:
            - OpenAI API key for scene generation
            - Veo3 API access for first scene
            - Veo2 API access for subsequent scenes
            
            ### 🎯 Perfect For:
            - Content creators and marketers
            - Filmmakers and storytellers  
            - Educational content production
            - Social media video creation
            - Prototype and concept visualization
            """)
        
        # Event handlers
        generate_btn.click(
            fn=generate_video_gradio,
            inputs=[large_prompt_input, max_scenes_input],
            outputs=[video_output, status_output, scene_details_output]
        )
        
        preview_btn.click(
            fn=generate_prompts_only_gradio,
            inputs=[preview_prompt_input, preview_max_scenes],
            outputs=[preview_status, scene_prompts_output]
        )
        
        # Example inputs
        gr.Examples(
            examples=[
                ["A cinematic journey through a mystical forest where a young explorer discovers ancient ruins, encounters magical creatures, and uncovers a hidden treasure that glows with ethereal light.", 5],
                ["A futuristic city at night with flying cars, neon lights reflecting on wet streets, a detective walking through the cyberpunk atmosphere investigating a mysterious case.", 4],
                ["A peaceful morning in a small village, with farmers tending to their fields, children playing in the streets, and the golden sunrise illuminating traditional houses.", 3],
                ["An underwater adventure featuring a marine biologist exploring a coral reef, encountering colorful fish, and discovering a hidden underwater cave system.", 6],
                ["A space station orbiting Earth, with astronauts conducting experiments, the beauty of Earth visible through large windows, and a dramatic solar eclipse occurring.", 4]
            ],
            inputs=[large_prompt_input, max_scenes_input],
            cache_examples=False
        )
    
    return demo

def main():
    """Main function to run the application."""
    try:
        # Create the Gradio interface
        demo = create_gradio_interface()
        
        # Launch the application
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            debug=False,
            show_error=True
        )
        
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        print(f"❌ Error starting Video AI Generator: {str(e)}")
        print("📋 Please check:")
        print("1. Your .env file is properly configured")
        print("2. All required API keys are provided")
        print("3. All dependencies are installed")

if __name__ == "__main__":
    main()