"""
Setup Script for AI Skin & Hair ML Service (Split Models)

This script sets up the project structure for:
1. Skin Classification Model
2. Hair Classification Model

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
    print_header("Creating Directory Structure (Skin + Hair Models)")

    directories = [

        # SKIN DATASET
        "data/skin/train/acne",
        "data/skin/train/dry_skin",
        "data/skin/train/oily_skin",
        "data/skin/train/normal_skin",

        "data/skin/validation/acne",
        "data/skin/validation/dry_skin",
        "data/skin/validation/oily_skin",
        "data/skin/validation/normal_skin",

        # HAIR DATASET
        "data/hair/train/dandruff",
        "data/hair/train/dry_hair",
        "data/hair/train/oily_hair",
        "data/hair/train/normal_hair",

        "data/hair/validation/dandruff",
        "data/hair/validation/dry_hair",
        "data/hair/validation/oily_hair",
        "data/hair/validation/normal_hair",

        # Model storage
        "models/skin",
        "models/hair",

        # Other utilities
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
        print("Recommended:")
        print("  python -m venv venv")
        print("  venv\\Scripts\\activate (Windows)")
        print("  source venv/bin/activate (Mac/Linux)")

        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != "y":
            print("Setup cancelled.")
            return False
    else:
        print("✅ Running inside virtual environment")

    return True


def install_dependencies():
    """Install required packages"""
    print_header("Installing Dependencies")

    response = input("Install requirements.txt? (y/n): ")
    if response.lower() != "y":
        print("Skipping installation...")
        return True

    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        print("✅ pip upgraded")

        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")

        return True

    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        return False


def test_imports():
    print_header("Testing Required Imports")

    packages = [
        ("fastapi", "FastAPI"),
        ("tensorflow", "TensorFlow"),
        ("PIL", "Pillow"),
        ("numpy", "NumPy"),
        ("uvicorn", "Uvicorn"),
    ]

    all_ok = True

    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name} imported successfully")
        except ImportError as e:
            print(f"❌ Failed to import {name}: {e}")
            all_ok = False

    return all_ok


def print_next_steps():
    print_header("Setup Complete 🎉")

    print("""
Next Steps:

📁 1. Prepare Skin Dataset:
    data/skin/train/{class}/
    data/skin/validation/{class}/

📁 2. Prepare Hair Dataset:
    data/hair/train/{class}/
    data/hair/validation/{class}/

🏋️ 3. Train Skin Model:
    python train_skin_model.py

🏋️ 4. Train Hair Model:
    python train_hair_model.py

🚀 5. Start API Server:
    uvicorn main:app --reload --port 8000

🧪 6. Test API:
    python test_api.py

You now have a professional dual-model architecture.
""")


def main():
    print("\n" + "🚀" * 25)
    print("AI SKIN & HAIR ML SERVICE - DUAL MODEL SETUP")
    print("🚀" * 25)

    if not check_python_version():
        return

    if not check_virtual_environment():
        return

    create_directories()

    if not install_dependencies():
        print("⚠️ Setup finished with warnings.")
        return

    test_imports()
    print_next_steps()


if __name__ == "__main__":
    main()
