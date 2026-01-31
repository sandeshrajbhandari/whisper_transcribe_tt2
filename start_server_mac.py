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

    # Possible virtual environment locations (prefer venv in project root)
    candidates = [
        project_root / "venv",
        project_root / "comfy_venv",
        project_root / "comfy-venv",
        project_root.parent / "comfy_venv",
        project_root.parent / "comfy-venv",
    ]

    venv_path = next((p for p in candidates if p.exists()), None)
    if venv_path is None:
        print("❌ Virtual environment not found. Expected one of:")
        for p in candidates:
            print(f"  - {p}")
        print("Please create a virtual environment first, for example:")
        print(f"python3 -m venv {project_root / 'venv'}")
        print("Or activate an existing one and re-run this script.")
        return 1

    # Get the Python executable from the virtual environment (Mac/Linux path)
    python_exe = venv_path / "bin" / "python3"
    if not python_exe.exists():
        # Try python if python3 doesn't exist
        python_exe = venv_path / "bin" / "python"
        if not python_exe.exists():
            print(f"❌ Python executable not found at {venv_path / 'bin' / 'python3'}")
            print(f"   Also checked: {venv_path / 'bin' / 'python'}")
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