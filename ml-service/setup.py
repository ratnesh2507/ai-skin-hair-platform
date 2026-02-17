"""
Setup Script for AI Skin & Hair ML Service

This script sets up the project structure and prepares the environment.

Usage:
    python setup.py
"""

import os
from pathlib import Path
import subprocess
import sys

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directory Structure")
    
    directories = [
        "data/train/acne",
        "data/train/dry_skin",
        "data/train/oily_skin",
        "data/train/dandruff",
        "data/validation/acne",
        "data/validation/dry_skin",
        "data/validation/oily_skin",
        "data/validation/dandruff",
        "models",
        "plots",
        "test_images"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}/")
    
    print("\n✅ All directories created successfully!")

def check_python_version():
    """Check if Python version is compatible"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python 3.9 or higher is required!")
        print("Please upgrade your Python installation.")
        return False
    
    print("✅ Python version is compatible!")
    return True

def check_virtual_environment():
    """Check if running in virtual environment"""
    print_header("Checking Virtual Environment")
    
    if sys.prefix == sys.base_prefix:
        print("⚠️ Not running in a virtual environment!")
        print("\nRecommended: Create and activate a virtual environment:")
        print("  python -m venv venv")
        print("  # Windows: venv\\Scripts\\activate")
        print("  # Mac/Linux: source venv/bin/activate")
        
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Setup cancelled.")
            return False
    else:
        print("✅ Running in virtual environment")
    
    return True

def install_dependencies():
    """Install required packages"""
    print_header("Installing Dependencies")
    
    print("This will install all required packages from requirements.txt")
    response = input("Continue? (y/n): ")
    
    if response.lower() != 'y':
        print("Skipping dependency installation...")
        return True
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ])
        print("✅ pip upgraded")
        
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def test_imports():
    """Test if all required packages can be imported"""
    print_header("Testing Package Imports")
    
    packages = [
        ("fastapi", "FastAPI"),
        ("tensorflow", "TensorFlow"),
        ("PIL", "Pillow"),
        ("numpy", "NumPy"),
        ("uvicorn", "Uvicorn")
    ]
    
    all_imported = True
    
    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name} imported successfully")
        except ImportError as e:
            print(f"❌ Failed to import {name}: {e}")
            all_imported = False
    
    if all_imported:
        print("\n✅ All packages imported successfully!")
    else:
        print("\n❌ Some packages failed to import. Please check installation.")
    
    return all_imported

def create_readme_files():
    """Create helpful README files in data directories"""
    print_header("Creating README Files")
    
    readme_content = """# Dataset Directory

Place your images in this folder.

## Image Requirements:
- Format: JPEG, PNG
- Min size: 224x224 pixels
- Clear, well-lit images
- Focused on the condition

## Recommended:
- 100+ images (minimum)
- 500+ images (good)
- 1000+ images (excellent)

See ../dataset_preparation.md for detailed instructions.
"""
    
    readme_paths = [
        "data/train/README.md",
        "data/validation/README.md"
    ]
    
    for path in readme_paths:
        with open(path, 'w') as f:
            f.write(readme_content)
        print(f"✅ Created: {path}")
    
    print("\n✅ README files created!")

def print_next_steps():
    """Print next steps for the user"""
    print_header("Setup Complete! 🎉")
    
    print("""
Next Steps:

1. 📁 Prepare Your Dataset:
   - Add images to data/train/{condition}/ folders
   - Add images to data/validation/{condition}/ folders
   - See dataset_preparation.md for guidance

2. 🏋️ Train the Model:
   python train_model.py

3. 🚀 Start the API Server:
   uvicorn main:app --reload --port 8000

4. 🧪 Test the API:
   python test_api.py

5. 📊 Evaluate the Model (after training):
   python evaluate_model.py

For detailed instructions, see README.md

Happy coding! 🎯
""")

def main():
    """Main setup function"""
    print("\n" + "🚀" * 30)
    print("AI SKIN & HAIR ML SERVICE - SETUP")
    print("🚀" * 30)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Check virtual environment
    if not check_virtual_environment():
        return
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("\n⚠️ Setup completed with warnings. Please install dependencies manually.")
        return
    
    # Test imports
    if not test_imports():
        print("\n⚠️ Setup completed with warnings. Some packages may need troubleshooting.")
    
    # Create README files
    create_readme_files()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()