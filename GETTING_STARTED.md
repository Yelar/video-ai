# 🚀 Getting Started with Video AI Generator

## 🎯 Quick Start Guide

### 1. Demo Mode (No API Keys Required)
Try the application immediately without any setup:

```bash
# Activate virtual environment
source venv/bin/activate

# Run demo
python demo.py
```

Then open http://localhost:7860 in your browser to explore the interface!

### 2. Full Production Mode
For actual video generation, you'll need API keys:

#### Step 1: Get API Keys
- **OpenAI API Key**: https://openai.com/api/
- **Veo3 API Key**: Contact Veo3 provider
- **Veo2 API Key**: Contact Veo2 provider

#### Step 2: Create Configuration
Create a `.env` file in the project root:

```bash
# Required API Keys
OPENAI_API_KEY=your_actual_openai_key_here
VEO3_API_KEY=your_actual_veo3_key_here
VEO2_API_KEY=your_actual_veo2_key_here

# API Endpoints (update with real URLs)
VEO3_API_URL=https://api.veo3.actual-url.com/generate
VEO2_API_URL=https://api.veo2.actual-url.com/generate

# Optional Settings
OPENAI_MODEL=gpt-4
MAX_SCENE_PROMPTS=10
VIDEO_DURATION_PER_SCENE=5
OUTPUT_DIR=./outputs
TEMP_DIR=./temp
```

#### Step 3: Run Full Application
```bash
# Activate virtual environment
source venv/bin/activate

# Run full application
python app.py
```

## 🎬 How It Works

### Workflow Overview
```
User Prompt → AI Scene Analysis → Video Generation → Final Merge
     ↓              ↓                    ↓              ↓
Large Video    Scene Prompts     Individual Videos   Merged Video
Description    (OpenAI GPT-4)    (Veo3 + Veo2)     (MoviePy)
```

### Detailed Process
1. **Scene Analysis**: Your video description is analyzed by GPT-4 and broken into logical scenes
2. **First Scene**: Generated using Veo3 for highest quality
3. **Subsequent Scenes**: Generated using Veo2 with previous scene's last frame for continuity
4. **Merging**: All scenes combined with smooth transitions

## 📋 Example Usage

### Input
```
"A cinematic journey through a mystical forest where a young explorer 
discovers ancient ruins, encounters magical creatures, and uncovers 
a hidden treasure that glows with ethereal light."
```

### AI Scene Breakdown
1. **Scene 1** (Veo3): Wide establishing shot of mystical forest entrance
2. **Scene 2** (Veo2): Explorer walking deeper into forest
3. **Scene 3** (Veo2): Discovery of ancient ruins
4. **Scene 4** (Veo2): Encounter with magical creatures
5. **Scene 5** (Veo2): Treasure discovery with glowing effect

### Output
Professional 25-second video with seamless scene transitions

## 🔧 Technical Architecture

### Core Components
- **`app.py`**: Main Gradio interface
- **`scene_prompts.py`**: OpenAI integration for scene analysis
- **`video_generator.py`**: Veo3/Veo2 API integration
- **`video_merger.py`**: Video merging with MoviePy
- **`config.py`**: Configuration management

### Key Features
- ✅ Intelligent scene breakdown using GPT-4
- ✅ High-quality video generation (Veo3 + Veo2)
- ✅ Seamless video merging with transitions
- ✅ Real-time progress tracking
- ✅ Error handling and fallbacks
- ✅ Clean Python-only interface (Gradio)

## 🎯 Best Practices

### Writing Effective Prompts
- **Be Specific**: Include visual details, camera angles, lighting
- **Tell a Story**: Describe progression and narrative flow
- **Set the Mood**: Specify tone, genre, and atmosphere
- **Optimal Length**: 3-7 scenes work best for coherent videos

### Example Good Prompts
```
✅ "A serene morning in a Japanese garden with cherry blossoms falling, 
   a stone bridge over a koi pond, soft sunlight filtering through trees, 
   and a meditation scene transitioning to vibrant spring colors."

✅ "Cyberpunk detective story: rain-soaked neon streets at night, 
   detective in trench coat walking past holographic advertisements, 
   entering a dimly lit bar, investigating clues on futuristic devices."
```

### Example Poor Prompts
```
❌ "Make a video"
❌ "Cool stuff happening"
❌ "Random scenes with action"
```

## 🛠️ Customization Options

### Configuration Parameters
- **Scene Count**: 1-10 scenes per video
- **Scene Duration**: Customizable (default 5 seconds)
- **Video Quality**: 1280x720, 24fps (configurable)
- **AI Model**: GPT-4 or other OpenAI models

### API Integration
The system is designed to be modular. You can:
- Replace OpenAI with other LLMs
- Add new video generation APIs
- Customize merging effects
- Add audio generation

## 🐛 Troubleshooting

### Common Issues

**"Missing API Keys"**
- Check your `.env` file exists and contains valid keys
- Verify API key permissions and quotas

**"Video Generation Fails"**
- Check API endpoints are correct
- Monitor network connectivity
- Review API provider documentation

**"Import Errors"**
- Ensure virtual environment is activated: `source venv/bin/activate`
- Reinstall requirements: `pip install -r requirements.txt`

**"Demo vs Full App Confusion"**
- `demo.py` = Interface preview (no real video generation)
- `app.py` = Full application (requires API keys)

## 📊 Performance Tips

### Optimization
- **Scene Count**: 3-7 scenes for optimal balance
- **Prompt Quality**: Detailed prompts = better results
- **System Resources**: Ensure sufficient RAM and disk space
- **API Limits**: Monitor usage to avoid rate limiting

### Expected Processing Times
- Scene Analysis: 10-30 seconds
- Video Generation: 2-5 minutes per scene
- Merging: 30-60 seconds
- **Total**: 5-20 minutes for typical 5-scene video

## 🎉 Success Tips

1. **Start with Demo**: Always test prompts in demo mode first
2. **Iterate Prompts**: Refine descriptions based on scene breakdown
3. **Monitor Progress**: Use the real-time status updates
4. **Save Outputs**: Videos are saved in `./outputs/` directory
5. **Experiment**: Try different scene counts and styles

## 🆘 Support

For help:
1. Check this guide and README.md
2. Run `python test_components.py` to verify installation
3. Review console logs for detailed error messages
4. Ensure all dependencies are properly installed

---

**Ready to create amazing videos? Start with `python demo.py`! 🎬✨**