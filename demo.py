"""
Demo script for Video AI Generator
This runs the application in demo mode without requiring real API keys.
"""

import os
import sys
import gradio as gr
from typing import Tuple, List, Dict, Any

# Set demo environment variables
os.environ["OPENAI_API_KEY"] = "demo_key"
os.environ["VEO3_API_KEY"] = "demo_key"
os.environ["VEO2_API_KEY"] = "demo_key"
os.environ["VEO3_API_URL"] = "https://demo.example.com/veo3"
os.environ["VEO2_API_URL"] = "https://demo.example.com/veo2"

def create_demo_interface():
    """Create a demo version of the Gradio interface."""
    
    def demo_generate_video(large_prompt: str, max_scenes: int, progress=gr.Progress()) -> Tuple[None, str, str]:
        """Demo video generation function."""
        if not large_prompt.strip():
            return None, "❌ Please enter a video prompt", ""
        
        # Simulate progress
        progress(0.1, "🎬 Analyzing your prompt...")
        
        # Demo scene breakdown
        demo_scenes = []
        for i in range(min(max_scenes, 5)):
            demo_scenes.append({
                "scene_number": i + 1,
                "prompt": f"Scene {i + 1}: Generated from your prompt - {large_prompt[:50]}...",
                "duration": 5,
                "visual_notes": "Cinematic shot with smooth transitions",
                "api_used": "VEO3" if i == 0 else "VEO2",
                "status": "✅ Success (Demo Mode)"
            })
        
        progress(0.5, "🎥 Generating video segments (Demo)...")
        progress(0.8, "🔗 Merging segments (Demo)...")
        progress(1.0, "🎉 Demo complete!")
        
        # Create status message
        status_log = [
            "🎬 Generated scene prompts using OpenAI (Demo Mode)",
            f"✅ Generated {len(demo_scenes)} scene prompts",
            "🎥 Starting video generation (Demo Mode)...",
            f"✅ Generated {len(demo_scenes)}/{len(demo_scenes)} video segments",
            "🔗 Merging video segments (Demo Mode)...",
            f"✅ Successfully merged {len(demo_scenes)} segments",
            "🎉 Final video: 25.0s, 125.5MB (Demo - No actual video generated)",
            "",
            "⚠️  DEMO MODE: No actual videos are generated.",
            "📋 To generate real videos:",
            "1. Get API keys for OpenAI, Veo3, and Veo2",
            "2. Create a .env file with your API keys",
            "3. Run: python app.py"
        ]
        
        # Create scene details
        scene_details_text = "\\n\\n📋 **Scene Breakdown (Demo):**\\n"
        for scene in demo_scenes:
            scene_details_text += f"\\n**Scene {scene['scene_number']}** ({scene['api_used']})\\n"
            scene_details_text += f"Status: {scene['status']}\\n"
            scene_details_text += f"Prompt: {scene['prompt']}\\n"
        
        return None, "\\n".join(status_log), scene_details_text
    
    def demo_generate_prompts(large_prompt: str, max_scenes: int) -> Tuple[str, str]:
        """Demo scene prompt generation."""
        if not large_prompt.strip():
            return "❌ Please enter a video prompt", ""
        
        # Generate demo scene prompts
        demo_prompts = []
        prompt_parts = large_prompt.split('. ')
        
        for i in range(min(max_scenes, len(prompt_parts), 5)):
            base_prompt = prompt_parts[i] if i < len(prompt_parts) else f"Continuation of {large_prompt[:30]}..."
            demo_prompts.append({
                "scene_number": i + 1,
                "prompt": f"Scene {i + 1}: {base_prompt}. Professional cinematic shot with smooth camera movement and dramatic lighting.",
                "duration": 5,
                "visual_notes": f"Camera: {'Establishing wide shot' if i == 0 else 'Medium shot with focus pull'}",
                "transition_hint": "Smooth fade transition to next scene" if i < max_scenes - 1 else "Fade to end"
            })
        
        status = f"✅ Generated {len(demo_prompts)} scene prompts (Demo Mode)"
        
        # Format prompts for display
        prompts_text = "\\n\\n📋 **Generated Scene Prompts (Demo):**\\n"
        for prompt in demo_prompts:
            prompts_text += f"\\n**Scene {prompt['scene_number']}:**\\n"
            prompts_text += f"📝 {prompt['prompt']}\\n"
            prompts_text += f"⏱️ Duration: {prompt['duration']}s\\n"
            prompts_text += f"🎨 Notes: {prompt['visual_notes']}\\n"
            prompts_text += f"🔄 Transition: {prompt['transition_hint']}\\n"
        
        prompts_text += "\\n⚠️  **DEMO MODE**: These are example prompts. Real API integration will provide more sophisticated scene analysis."
        
        return status, prompts_text
    
    # Create the Gradio interface
    with gr.Blocks(title="Video AI Generator - Demo", theme=gr.themes.Soft()) as demo:
        gr.Markdown("""
        # 🎬 Video AI Generator - Demo Mode
        
        **Welcome to the Video AI Generator Demo!** 
        
        This demo shows you the interface and workflow without requiring real API keys. Try entering a video description to see how it would be broken down into scenes.
        
        ⚠️  **Note**: This is a demonstration only. No actual videos are generated in demo mode.
        
        **To use the full version:**
        1. Get API keys for OpenAI, Veo3, and Veo2
        2. Create a `.env` file with your API keys (see README.md)
        3. Run `python app.py` instead of this demo
        """)
        
        with gr.Tab("🎬 Demo Video Generation"):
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
                            label="🎭 Maximum Scenes"
                        )
                        
                        generate_btn = gr.Button("🚀 Demo Generate", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    gr.Markdown("""
                    ### 🎭 Demo Features:
                    - Scene breakdown simulation
                    - Progress tracking display
                    - Status reporting
                    - Scene detail analysis
                    
                    ### 🎯 Try These Examples:
                    - Mystical forest adventure
                    - Cyberpunk city detective story
                    - Underwater exploration
                    - Space station drama
                    - Village morning scenes
                    """)
            
            with gr.Row():
                status_output = gr.Textbox(
                    label="📊 Demo Status",
                    lines=12,
                    max_lines=15,
                    interactive=False
                )
                
                scene_details_output = gr.Textbox(
                    label="🎬 Scene Details",
                    lines=12,
                    max_lines=15,
                    interactive=False
                )
            
            gr.Markdown("**⚠️  Demo Mode**: No actual video will be generated. This shows the interface workflow only.")
        
        with gr.Tab("📋 Demo Scene Preview"):
            gr.Markdown("""
            ## Preview Scene Breakdown (Demo)
            See how your prompt would be analyzed and broken into scenes.
            """)
            
            with gr.Row():
                with gr.Column():
                    preview_prompt_input = gr.Textbox(
                        label="📝 Video Description",
                        placeholder="Enter your video description to see demo scene breakdown...",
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
                        
                        preview_btn = gr.Button("🔍 Demo Preview", variant="secondary")
            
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
        
        with gr.Tab("🚀 Getting Started"):
            gr.Markdown("""
            ## 🚀 How to Set Up the Full Version
            
            This demo shows the interface without API connections. To generate real videos:
            
            ### 1. 🔑 Get API Keys
            - **OpenAI API Key**: For scene prompt generation
            - **Veo3 API Key**: For first scene generation  
            - **Veo2 API Key**: For subsequent scene generation
            
            ### 2. 📝 Create Configuration File
            Create a `.env` file in the project directory:
            ```
            OPENAI_API_KEY=your_actual_openai_key
            VEO3_API_KEY=your_actual_veo3_key
            VEO2_API_KEY=your_actual_veo2_key
            VEO3_API_URL=https://api.veo3.actual-url.com/generate
            VEO2_API_URL=https://api.veo2.actual-url.com/generate
            ```
            
            ### 3. 🎬 Run Full Application
            ```bash
            source venv/bin/activate
            python app.py
            ```
            
            ### 📋 Project Structure
            ```
            video-ai/
            ├── app.py              # Full application
            ├── demo.py             # This demo script
            ├── config.py           # Configuration
            ├── scene_prompts.py    # AI scene generation
            ├── video_generator.py  # Video APIs
            ├── video_merger.py     # Video merging
            └── requirements.txt    # Dependencies
            ```
            
            ### 🎯 Features in Full Version
            - ✅ Real AI scene analysis with OpenAI GPT-4
            - ✅ Professional video generation with Veo3/Veo2
            - ✅ Seamless video merging and transitions
            - ✅ Progress tracking and error handling
            - ✅ Batch processing and customization
            """)
        
        # Event handlers
        generate_btn.click(
            fn=demo_generate_video,
            inputs=[large_prompt_input, max_scenes_input],
            outputs=[gr.Video(label="🎥 Generated Video (Demo - None)", visible=False), status_output, scene_details_output]
        )
        
        preview_btn.click(
            fn=demo_generate_prompts,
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
    """Run the demo application."""
    print("🎬 Starting Video AI Generator Demo...")
    print("=" * 50)
    print("⚠️  DEMO MODE: No actual videos will be generated")
    print("📋 This demo shows the interface and workflow")
    print("🔑 To generate real videos, set up API keys and run app.py")
    print("=" * 50)
    
    try:
        demo = create_demo_interface()
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            debug=False,
            show_error=True
        )
    except Exception as e:
        print(f"❌ Error starting demo: {str(e)}")

if __name__ == "__main__":
    main()