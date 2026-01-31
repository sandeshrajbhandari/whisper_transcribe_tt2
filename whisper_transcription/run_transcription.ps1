# PowerShell script to run transcription with proper CUDNN environment
$env:PATH += ";D:\Program FIles\NVIDIA\CUDNN\bin\12.9"
$env:CUDA_PATH = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.1"

# Verify the DLL is accessible
if (Test-Path "D:\Program FIles\NVIDIA\CUDNN\bin\12.9\cudnn_ops64_9.dll") {
    Write-Host "CUDNN DLL found at: D:\Program FIles\NVIDIA\CUDNN\bin\12.9\cudnn_ops64_9.dll"
} else {
    Write-Host "CUDNN DLL NOT found!"
    exit 1
}

# Run the transcription
$venvPython = "K:\code-wd\video-automation-test\win-venv\Scripts\python.exe"

# You can modify this line to change transcription options:
# --mode: word or sentence
# --device: auto, cpu, or cuda
# --input: path to your audio/video file
& $venvPython transcribe_video.py --mode word --input "inputs\p1.wav" --device auto