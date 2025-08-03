"""
Setup script for Video AI Generator
"""

import os
import sys
import subprocess
from pathlib import Path

def create_env_file():
    """Create .env file from template if it doesn't exist."""
    env_file = Path(".env")
    template_file = Path(".env.template")
    
    if not env_file.exists() and template_file.exists():
        print("📋 Creating .env file from template...")
        content = template_file.read_text()
        env_file.write_text(content)
        print("✅ Created .env file")
        print("⚠️  Please edit .env and add your actual API keys")
        return False
    elif env_file.exists():
        print("✅ .env file already exists")
        return True
    else:
        print("❌ No .env template found")
        return False

def create_directories():
    """Create necessary directories."""
    directories = ["outputs", "temp"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def install_requirements():
    """Install requirements if in virtual environment."""
    if not (hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)):
        print("⚠️  Not in a virtual environment. Please activate your venv first.")
        return False
    
    try:
        print("📦 Installing requirements...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        return False

def main():
    """Main setup function."""
    print("🚀 Setting up Video AI Generator...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create .env file
    env_created = create_env_file()
    
    # Install requirements
    install_requirements()
    
    print("=" * 50)
    print("🎉 Setup complete!")
    
    if not env_created:
        print("\n📋 Next steps:")
        print("1. Edit the .env file and add your API keys")
        print("2. Run: python app.py")
    else:
        print("\n📋 Ready to run:")
        print("python app.py")

if __name__ == "__main__":
    main()