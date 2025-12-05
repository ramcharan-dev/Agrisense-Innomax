#!/usr/bin/env python3
"""
Simple server startup script - run from project root
"""
import os
import sys
import subprocess

def main():
    # Change to backend directory
    backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
    
    if not os.path.exists(backend_dir):
        print("❌ Backend directory not found!")
        return
    
    print(f"📁 Changing to backend directory: {backend_dir}")
    os.chdir(backend_dir)
    
    # Check if run_app.py exists
    if not os.path.exists('run_app.py'):
        print("❌ run_app.py not found in backend directory!")
        return
    
    print("🚀 Starting Fertilizer Advisory System...")
    print("📍 Server will start on: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Run the app
    try:
        subprocess.run([sys.executable, 'run_app.py'], check=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting server: {e}")

if __name__ == "__main__":
    main()
