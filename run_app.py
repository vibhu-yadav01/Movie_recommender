#!/usr/bin/env python3
"""
Simple script to run the Movie Recommendation App
Run this file in PyCharm or from command line
"""

import subprocess
import sys
import os

def main():
    print("🎬 Starting MoodieFlix - Movie Recommendation App")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("app.py"):
        print("❌ Error: app.py not found. Please run this script from the movies-recommender-system directory.")
        return
    
    # Check if required files exist
    required_files = [
        "movies.pkl",
        "similarity.pkl", 
        "movie_carousel_component/template/movie_carousel/frontend/build/index.html"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return
    
    print("✅ All required files found!")
    print("🚀 Starting Streamlit app...")
    print("📱 Open your browser to: http://localhost:8501")
    print("=" * 50)
    
    try:
        # Run streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running Streamlit: {e}")
    except KeyboardInterrupt:
        print("\n👋 App stopped by user")

if __name__ == "__main__":
    main()








