@echo off
echo 🎬 Starting MoodieFlix - Movie Recommendation App
echo ================================================
echo.
echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python first.
    pause
    exit /b 1
)

echo.
echo ✅ Python found!
echo 🚀 Starting Streamlit app...
echo 📱 The app will open in your browser at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the app
echo ================================================
echo.

python -m streamlit run app.py

pause








