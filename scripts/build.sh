#!/bin/bash
echo "Building Audio Cropper Application..."
echo

# Check if ffmpeg exists
if ! command -v ffmpeg &> /dev/null; then
    echo "Error: ffmpeg not found!"
    echo "Please install ffmpeg using your package manager:"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    echo "  Fedora: sudo dnf install ffmpeg"
    exit 1
fi

# Install required packages
echo "Installing required packages..."
pip install -r requirements.txt

# Build the executable
echo "Building executable..."
pyinstaller --onefile --windowed src/audio_cropper.py

echo
echo "Build complete! The executable is in the 'dist' folder."
echo