# 🎬 Video AI Generator

Transform your creative ideas into professional videos using advanced AI models! This application breaks down complex video prompts into scenes and generates them using state-of-the-art video generation APIs.

## ✨ Features

- 🧠 **Intelligent Scene Breakdown**: Uses OpenAI GPT-4 to analyze your prompt and create optimal scenes
- 🎥 **Advanced Video Generation**: 
  - Veo3 for high-quality first scene generation
  - Veo2 for seamless scene-to-scene continuity using image-to-video
- 🔗 **Professional Merging**: Combines all scenes into a polished final video
- 📊 **Real-time Progress**: Track generation progress with detailed status updates
- 🎭 **Scene Preview**: Preview how your prompt will be broken down before generation
- 🖥️ **User-Friendly Interface**: Clean Gradio web interface - no HTML/CSS/JS needed!

## 🔧 How It Works

```
Large Video Prompt → LLM Analysis → Scene Prompts → Video Generation → Final Merged Video
     (User)         (OpenAI)      (Generated)     (Veo3 + Veo2)      (MoviePy)
```

1. **Scene Planning**: Your video description is analyzed by GPT-4 and broken into logical scenes
2. **First Scene**: Generated using Veo3 for the highest quality opening
3. **Subsequent Scenes**: Generated using Veo2 with the last frame from the previous scene for continuity
4. **Merging**: All scenes are professionally merged with smooth transitions

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Veo3 API access
- Veo2 API access

### Installation

1. **Clone or download this project**
   ```bash
   cd video-ai
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\\Scripts\\activate
   ```

3. **Run setup script**
   ```bash
   python setup.py
   ```

4. **Configure API keys**
   Edit the `.env` file and add your API keys:
   ```
   OPENAI_API_KEY=your_actual_openai_key_here
   VEO3_API_KEY=your_actual_veo3_key_here
   VEO2_API_KEY=your_actual_veo2_key_here
   ```

5. **Launch the application**
   ```bash
   python app.py
   ```

6. **Open your browser**
   Visit `http://localhost:7860` to use the interface

## 🎯 Usage Examples

### Example 1: Mystical Adventure
**Prompt**: "A cinematic journey through a mystical forest where a young explorer discovers ancient ruins, encounters magical creatures, and uncovers a hidden treasure that glows with ethereal light."

**Result**: 5 scenes showing the forest approach, discovery of ruins, creature encounters, treasure hunt, and the glowing reveal.

### Example 2: Cyberpunk Detective
**Prompt**: "A futuristic city at night with flying cars, neon lights reflecting on wet streets, a detective walking through the cyberpunk atmosphere investigating a mysterious case."

**Result**: 4 scenes covering the city overview, street-level detective work, investigation moments, and case resolution.

## 📋 Configuration Options

### Environment Variables (.env)

```bash
# Required API Keys
OPENAI_API_KEY=your_openai_api_key
VEO3_API_KEY=your_veo3_api_key
VEO2_API_KEY=your_veo2_api_key

# API Endpoints (update with actual URLs)
VEO3_API_URL=https://api.veo3.example.com/generate
VEO2_API_URL=https://api.veo2.example.com/generate

# Generation Settings
OPENAI_MODEL=gpt-4
MAX_SCENE_PROMPTS=10
VIDEO_DURATION_PER_SCENE=5

# Output Settings
OUTPUT_DIR=./outputs
TEMP_DIR=./temp
```

### Customizable Parameters

- **Max Scenes**: 1-10 scenes per video
- **Scene Duration**: Adjustable per scene (default 5 seconds)
- **Resolution**: 1280x720 (configurable in code)
- **Frame Rate**: 24 FPS (configurable in code)

## 🏗️ Project Structure

```
video-ai/
├── app.py                 # Main Gradio application
├── config.py             # Configuration management
├── scene_prompts.py      # OpenAI scene generation
├── video_generator.py    # Veo3/Veo2 integration
├── video_merger.py       # Video merging with MoviePy
├── setup.py              # Setup and installation script
├── requirements.txt      # Python dependencies
├── .env.template         # Environment variables template
├── outputs/              # Generated videos
└── temp/                 # Temporary files
```

## 🔍 API Integration

### OpenAI Integration
- Uses GPT-4 for intelligent scene breakdown
- Analyzes video prompts for optimal scene division
- Generates detailed scene descriptions with visual notes

### Video Generation APIs
- **Veo3**: Used for the first scene generation (text-to-video)
- **Veo2**: Used for subsequent scenes (image-to-video for continuity)
- Supports custom resolution, duration, and style parameters

### Fallback System
- Placeholder videos are generated if APIs are unavailable
- Graceful error handling with detailed status reporting
- Partial success handling (merge available scenes)

## 🛠️ Development

### Adding New Video APIs
1. Extend the `VideoGenerator` class
2. Add new API configuration to `config.py`
3. Update the generation sequence in `video_generator.py`

### Customizing Scene Analysis
1. Modify prompts in `scene_prompts.py`
2. Adjust the scene breakdown logic
3. Add custom scene validation rules

### Enhancing Video Merging
1. Add new transition effects in `video_merger.py`
2. Implement custom intro/outro generation
3. Add audio processing capabilities

## 📊 Performance Tips

- **Optimal Scene Count**: 3-7 scenes for best results
- **Prompt Quality**: Be specific about visual elements and progression
- **API Limits**: Monitor API usage and implement rate limiting if needed
- **Storage**: Large videos require significant disk space

## 🐛 Troubleshooting

### Common Issues

1. **API Key Errors**
   - Verify all API keys in `.env` file
   - Check API key permissions and quotas

2. **Video Generation Fails**
   - Check API endpoints and network connectivity
   - Review API documentation for parameter requirements

3. **Merging Issues**
   - Ensure sufficient disk space
   - Check video file formats and codecs

4. **Performance Issues**
   - Reduce scene count for faster generation
   - Monitor system resources (RAM, disk space)

### Logs and Debugging
- Check console output for detailed error messages
- Enable debug mode in `app.py` for verbose logging
- Review temporary files in `temp/` directory

## 🤝 Contributing

We welcome contributions! Areas for improvement:

- Additional video generation API integrations
- Enhanced scene transition effects
- Audio generation and synchronization
- Mobile-responsive interface improvements
- Batch processing capabilities

## 📝 License

This project is open source. Please check individual API providers' terms of service for their usage requirements.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the logs for error details
3. Ensure all dependencies are properly installed
4. Verify API key configurations

---

**Happy Video Creating! 🎬✨**