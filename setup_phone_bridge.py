# setup_phone_bridge.py
"""
Setup script for Tony phone bridge dependencies.
Run this to install required packages for phone microphone/camera connection.
"""

import subprocess
import sys

def install_packages():
    packages = [
        "flask",
        "pyngrok",
        "speechrecognition",
        "pyttsx3",
        "pyside6",
        "requests"
    ]

    print("📦 Installing Tony phone bridge dependencies...")
    print("This will install Flask, pyngrok, and other required packages.")

    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + packages)
        print("✅ All packages installed successfully!")
        print("\n🚀 Now run: python -m app.main --phone")
        print("📱 Then open the displayed URL on your phone")
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        print("Try: pip install flask pyngrok speechrecognition pyttsx3 pyside6 requests")

if __name__ == "__main__":
    install_packages()