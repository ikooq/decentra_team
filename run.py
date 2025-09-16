#!/usr/bin/env python3
"""
Development server runner for Decentrathon 4.0
"""
import os
import sys
import subprocess
from pathlib import Path

def main():
    """Run the development server"""
    
    # Change to backend directory
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(backend_dir)
    
    # Check if .env exists
    env_file = backend_dir / ".env"
    if not env_file.exists():
        print("⚠️  .env file not found. Creating from template...")
        env_example = backend_dir / "env.example"
        if env_example.exists():
            subprocess.run(["cp", str(env_example), str(env_file)])
            print("✅ Created .env file from template")
        else:
            print("❌ env.example not found. Please create .env manually")
            return 1
    
    # Install dependencies if needed
    print("🔧 Checking dependencies...")
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
    except ImportError:
        print("📦 Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # Run the server
    print("🚀 Starting Decentrathon 4.0 server...")
    print("📍 Backend API: http://127.0.0.1:8000")
    print("📚 API Docs: http://127.0.0.1:8000/docs")
    print("🌐 Frontend: Open frontend/index.html in your browser")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--reload", 
            "--host", "127.0.0.1", 
            "--port", "8000"
        ])
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        return 0
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())

