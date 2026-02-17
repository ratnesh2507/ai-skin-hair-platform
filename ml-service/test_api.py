"""
API Testing Script (Updated for Dual Model Microservice)

Usage:
    1. Start server:
       uvicorn main:app --reload --port 8000

    2. Run:
       python test_api.py
"""

import requests
import json
from pathlib import Path
from PIL import Image
import io
import numpy as np

BASE_URL = "http://localhost:8000"


# ==========================================================
# UTIL
# ==========================================================

def create_test_image():
    img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)

    img_bytes = io.BytesIO()
    img.save(img_bytes, format="JPEG")
    img_bytes.seek(0)

    return img_bytes


# ==========================================================
# BASIC ENDPOINTS
# ==========================================================

def test_root():
    print("\n🔍 Testing Root Endpoint")
    response = requests.get(f"{BASE_URL}/")
    print("Status:", response.status_code)
    print(response.json())
    return response.status_code == 200


def test_health():
    print("\n🔍 Testing Health Endpoint")
    response = requests.get(f"{BASE_URL}/health")
    print("Status:", response.status_code)
    print(response.json())
    return response.status_code == 200


# ==========================================================
# PREDICTION TESTS
# ==========================================================

def test_skin_prediction():
    print("\n🔍 Testing Skin Prediction")

    files = {
        "file": ("test.jpg", create_test_image(), "image/jpeg")
    }

    response = requests.post(f"{BASE_URL}/predict/skin", files=files)
    print("Status:", response.status_code)

    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2))
        return True

    print("Error:", response.text)
    return False


def test_hair_prediction():
    print("\n🔍 Testing Hair Prediction")

    files = {
        "file": ("test.jpg", create_test_image(), "image/jpeg")
    }

    response = requests.post(f"{BASE_URL}/predict/hair", files=files)
    print("Status:", response.status_code)

    if response.status_code == 200:
        data = response.json()
        print(json.dumps(data, indent=2))
        return True

    print("Error:", response.text)
    return False


# ==========================================================
# ERROR HANDLING TESTS
# ==========================================================

def test_invalid_file():
    print("\n🔍 Testing Invalid File Type")

    files = {
        "file": ("test.txt", b"Not an image", "text/plain")
    }

    response = requests.post(f"{BASE_URL}/predict/skin", files=files)
    print("Status:", response.status_code)
    print(response.json())

    return response.status_code == 400


def test_large_file():
    print("\n🔍 Testing Large File Upload")

    large_img = np.random.randint(0, 255, (5000, 5000, 3), dtype=np.uint8)
    img = Image.fromarray(large_img)

    img_bytes = io.BytesIO()
    img.save(img_bytes, format="JPEG", quality=95)
    img_bytes.seek(0)

    files = {
        "file": ("large.jpg", img_bytes, "image/jpeg")
    }

    response = requests.post(f"{BASE_URL}/predict/skin", files=files)
    print("Status:", response.status_code)
    print(response.json())

    return response.status_code == 400


# ==========================================================
# RUNNER
# ==========================================================

def run_tests():
    print("\n" + "=" * 60)
    print("🚀 STARTING API TESTS")
    print("=" * 60)

    try:
        requests.get(BASE_URL, timeout=5)
        print("✅ Server is running\n")
    except:
        print("❌ Server is NOT running")
        print("Start it using: uvicorn main:app --reload --port 8000")
        return

    results = {
        "Root": test_root(),
        "Health": test_health(),
        "Skin Prediction": test_skin_prediction(),
        "Hair Prediction": test_hair_prediction(),
        "Invalid File": test_invalid_file(),
        "Large File": test_large_file(),
    }

    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)

    passed = sum(results.values())
    total = len(results)

    for name, result in results.items():
        print(f"{name:20} {'✅ PASSED' if result else '❌ FAILED'}")

    print("\nTotal:", total)
    print("Passed:", passed)
    print("Failed:", total - passed)
    print(f"Success Rate: {passed/total*100:.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()
