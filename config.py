import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")
    
    # Video Generation APIs
    VEO3_API_KEY = os.getenv("VEO3_API_KEY")
    VEO3_API_URL = os.getenv("VEO3_API_URL", "https://api.veo3.example.com/generate")
    
    VEO2_API_KEY = os.getenv("VEO2_API_KEY")
    VEO2_API_URL = os.getenv("VEO2_API_URL", "https://api.veo2.example.com/generate")
    
    # Generation Settings
    MAX_SCENE_PROMPTS = int(os.getenv("MAX_SCENE_PROMPTS", "10"))
    VIDEO_DURATION_PER_SCENE = int(os.getenv("VIDEO_DURATION_PER_SCENE", "5"))
    
    # Directory Settings
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./outputs")
    TEMP_DIR = os.getenv("TEMP_DIR", "./temp")
    
    @staticmethod
    def create_directories():
        """Create necessary directories if they don't exist."""
        os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
        os.makedirs(Config.TEMP_DIR, exist_ok=True)
    
    @staticmethod
    def validate_config():
        """Validate required configuration."""
        missing = []
        
        if not Config.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY")
        if not Config.VEO3_API_KEY:
            missing.append("VEO3_API_KEY")
        if not Config.VEO2_API_KEY:
            missing.append("VEO2_API_KEY")
            
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
        
        return True