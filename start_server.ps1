# PowerShell script to start the FastAPI Whisper Transcription Server

$ErrorActionPreference = "Stop"

# Get the directory where this script is located
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = $ScriptDir

Write-Host "🚀 Starting FastAPI Whisper Transcription Server..." -ForegroundColor Green
Write-Host "📁 Project root: $ProjectRoot" -ForegroundColor Cyan

# Check if virtual environment exists
$VenvPath = Join-Path $ProjectRoot "win-venv"
if (-not (Test-Path $VenvPath)) {
    Write-Host "❌ Virtual environment not found at 'win-venv'" -ForegroundColor Red
    Write-Host "Please create a virtual environment first:" -ForegroundColor Yellow
    Write-Host "python -m venv win-venv" -ForegroundColor Yellow
    Write-Host "Then run the installation task." -ForegroundColor Yellow
    exit 1
}

# Get the Python executable from the virtual environment
$PythonExe = Join-Path $VenvPath "Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    Write-Host "❌ Python executable not found at $PythonExe" -ForegroundColor Red
    exit 1
}

Write-Host "🐍 Using Python: $PythonExe" -ForegroundColor Cyan

# Change to project directory
Set-Location $ProjectRoot

try {
    Write-Host "🔄 Starting server with uvicorn..." -ForegroundColor Yellow
    Write-Host "📡 Server will be available at: http://localhost:8000" -ForegroundColor Green
    Write-Host "📚 API documentation at: http://localhost:8000/docs" -ForegroundColor Green
    Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
    Write-Host ""
    
    # Start the FastAPI server
    & $PythonExe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
}
catch {
    Write-Host "❌ Error starting server: $_" -ForegroundColor Red
    exit 1
}
finally {
    Write-Host ""
    Write-Host "✅ Server stopped" -ForegroundColor Green
}