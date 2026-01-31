#!/usr/bin/env python3
"""
Startup script for the FastAPI Whisper Transcription Server.

This script activates the virtual environment and starts the FastAPI server.
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    # Get the project root directory
    project_root = Path(__file__).parent

    # Possible virtual environment locations (prefer comfy_venv)
    candidates = [
        project_root / "comfy_venv",
        project_root / "comfy-venv",
        project_root.parent / "comfy_venv",
        project_root.parent / "comfy-venv",
        project_root / "win-venv",
    ]

    venv_path = next((p for p in candidates if p.exists()), None)
    if venv_path is None:
        print("❌ Virtual environment not found. Expected one of:")
        for p in candidates:
            print(f"  - {p}")
        print("Please create a virtual environment first, for example:")
        print(f"python -m venv {project_root / 'comfy_venv'}")
        print("Or activate an existing one and re-run this script.")
        return 1

    # Get the Python executable from the virtual environment
    python_exe = venv_path / "Scripts" / "python.exe"
    if not python_exe.exists():
        print(f"❌ Python executable not found at {python_exe}")
        return 1

    print("🚀 Starting FastAPI Whisper Transcription Server...")
    print(f"📁 Project root: {project_root}")
    print(f"🐍 Using Python: {python_exe}")

    # Start the FastAPI server using uvicorn
    try:
        cmd = [
            str(python_exe),
            "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ]

        print(f"🔄 Running command: {' '.join(cmd)}")
        subprocess.run(cmd, cwd=project_root)

    except KeyboardInterrupt:
        print("\n✅ Server stopped by user")
        return 0
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())