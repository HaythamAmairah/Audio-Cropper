@echo off
echo Building Audio Cropper Application...
echo.

REM Check if ffmpeg.exe exists
if not exist ffmpeg.exe (
    echo Error: ffmpeg.exe not found in current directory!
    echo Please download ffmpeg from https://www.gyan.dev/ffmpeg/builds/
    echo and place ffmpeg.exe in this directory.
    pause
    exit /b 1
)

REM Install required packages
echo Installing required packages...
pip install -r requirements.txt

REM Build the executable
echo Building executable...
pyinstaller --onefile --windowed --add-binary "ffmpeg.exe;." src/audio_cropper.py

echo.
echo Build complete! The executable is in the 'dist' folder.
echo.
pause