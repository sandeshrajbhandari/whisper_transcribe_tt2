# Whisper Transcription Troubleshooting Guide

## CUDNN Issues Resolved

### Problem

- `Could not locate cudnn_ops64_9.dll`
- `CUDNN_STATUS_EXECUTION_FAILED` runtime errors

### Solution Implemented

1. **Automatic CUDNN Path Detection**: The script now automatically adds the CUDNN path to the DLL search directory
2. **Intelligent Device Selection**: Automatically detects the best device configuration (CUDA vs CPU)
3. **Graceful Fallback**: Falls back to CPU if CUDA/CUDNN issues occur

### Current Configuration

- **CUDNN Path**: `D:\Program Files\NVIDIA\CUDNN\bin\12.9`
- **Device Selection**: Auto-detection with CPU fallback
- **Compute Type**:
  - CUDA: float16 (if supported) or float32
  - CPU: int8 (optimized for speed)

## Usage Options

### Basic Usage

```powershell
# Run with default settings (auto device detection)
.\run_transcription.ps1
```

### Advanced Usage

```powershell
# Force CPU usage (recommended for stability)
& $venvPython transcribe_video.py --mode word --input "inputs\p1.wav" --device cpu

# Force CUDA usage (if you want to troubleshoot GPU)
& $venvPython transcribe_video.py --mode word --input "inputs\p1.wav" --device cuda

# Sentence-level transcription (faster)
& $venvPython transcribe_video.py --mode sentence --input "inputs\p1.wav" --device cpu
```

## Performance Notes

### CPU Mode (Current Working Setup)

- ✅ **Stable**: No CUDNN compatibility issues
- ✅ **Reliable**: Works on any system
- ⚠️ **Slower**: ~2-5x slower than GPU
- 💾 **Memory**: Lower memory usage

### GPU Mode (When Working)

- 🚀 **Fast**: 2-5x faster than CPU
- ⚠️ **Compatibility**: Requires matching CUDA/CUDNN versions
- 💾 **Memory**: Higher GPU memory usage

## Fixing GPU Issues (Optional)

If you want GPU acceleration to work, consider:

1. **Update CTranslate2**: Install a version compatible with CUDA 12.1

   ```powershell
   .\win-venv\Scripts\pip install ctranslate2==4.5.0  # Try older version
   ```

2. **Downgrade CUDNN**: Use CUDNN 12.1 to match your CUDA version

3. **Use Different Compute Type**: Try `float32` instead of `float16`

## Files Modified

- `transcribe_video.py`: Added intelligent device detection and CUDNN path setup
- `run_transcription.ps1`: Added device selection options
- Created this troubleshooting guide

## Current Status

✅ **Working**: CPU transcription with word-level timestamps
✅ **Stable**: No more CUDNN errors
✅ **Flexible**: Easy to switch between CPU/GPU modes
