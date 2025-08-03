"""
Test script to verify all components can be imported and basic functionality works.
"""

import sys
import os

def test_imports():
    """Test that all modules can be imported."""
    print("🧪 Testing module imports...")
    
    try:
        from config import Config
        print("✅ Config module imported successfully")
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    try:
        from scene_prompts import ScenePromptGenerator
        print("✅ Scene prompts module imported successfully")
    except Exception as e:
        print(f"❌ Scene prompts import failed: {e}")
        return False
    
    try:
        from video_generator import VideoGenerator
        print("✅ Video generator module imported successfully")
    except Exception as e:
        print(f"❌ Video generator import failed: {e}")
        return False
    
    try:
        from video_merger import VideoMerger
        print("✅ Video merger module imported successfully")
    except Exception as e:
        print(f"❌ Video merger import failed: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality without API calls."""
    print("\\n🔧 Testing basic functionality...")
    
    # Set demo environment variables
    os.environ["OPENAI_API_KEY"] = "demo_key"
    os.environ["VEO3_API_KEY"] = "demo_key"
    os.environ["VEO2_API_KEY"] = "demo_key"
    
    try:
        from config import Config
        Config.create_directories()
        print("✅ Directory creation works")
    except Exception as e:
        print(f"❌ Directory creation failed: {e}")
        return False
    
    try:
        from video_merger import VideoMerger
        merger = VideoMerger()
        print("✅ Video merger initialization works")
    except Exception as e:
        print(f"❌ Video merger initialization failed: {e}")
        return False
    
    return True

def test_gradio_interface():
    """Test that the Gradio interface can be created."""
    print("\\n🖥️  Testing Gradio interface...")
    
    try:
        import gradio as gr
        print("✅ Gradio imported successfully")
        
        # Test a simple interface creation
        with gr.Blocks() as demo:
            gr.Markdown("# Test Interface")
            gr.Textbox(label="Test Input")
        
        print("✅ Gradio interface creation works")
        return True
        
    except Exception as e:
        print(f"❌ Gradio interface test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🎬 Video AI Generator - Component Tests")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Run tests
    if not test_imports():
        all_tests_passed = False
    
    if not test_basic_functionality():
        all_tests_passed = False
    
    if not test_gradio_interface():
        all_tests_passed = False
    
    print("=" * 50)
    if all_tests_passed:
        print("🎉 All tests passed! The application is ready to use.")
        print("\\n📋 Next steps:")
        print("1. Run 'python demo.py' to see the demo interface")
        print("2. Get API keys and create .env file for full functionality")
        print("3. Run 'python app.py' for the full application")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    print("=" * 50)

if __name__ == "__main__":
    main()