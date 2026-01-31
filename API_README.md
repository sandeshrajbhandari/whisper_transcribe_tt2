# FastAPI Whisper Transcription Server

A FastAPI-based web service for transcribing audio and video files using OpenAI's Whisper model via the `faster-whisper` library.

## Features

- 🎵 **Multi-format support**: MP4, MP3, WAV, M4A, AAC, OGG, FLAC, WebM, AVI, MOV, MKV
- ⚡ **GPU acceleration**: Automatic CUDA detection with CPU fallback
- 📝 **Flexible output**: Word-level, sentence-level, or sentence-from-words timestamps
- 🔄 **Multiple modes**: Native sentence detection or punctuation-based sentence parsing
- 🔄 **Batch processing**: Transcribe multiple files at once
- 📊 **Full transcripts**: Optional concatenated text output
- 🚀 **Fast API**: Interactive documentation with Swagger UI

## Quick Start

### 1. Install Dependencies

First, activate your virtual environment and install requirements:

```powershell
# Using the built-in task (recommended)
# This will activate venv and install all requirements
```

Or manually:

```powershell
# Activate virtual environment
.\win-venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the Server

**Option A: Using PowerShell script (recommended)**

```powershell
.\start_server.ps1
```

**Option B: Using Python script**

```powershell
python start_server.py
```

**Option C: Direct uvicorn command**

```powershell
.\win-venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Access the API

- **Server**: http://localhost:8000
- **Interactive API docs**: http://localhost:8000/docs
- **Alternative docs**: http://localhost:8000/redoc

## API Endpoints

### `POST /transcribe`

Transcribe a single audio or video file.

**Parameters:**

- `file` (required): Audio/video file to transcribe
- `mode` (optional): "word", "sentence", "sentence_from_words", or "both" (default: "sentence")
- `return_full_text` (optional): Include concatenated transcript (default: true)

**Mode Options:**

- `"word"`: Word-level timestamps with automatic sentence-level generation
- `"sentence"`: Native Whisper sentence-level segmentation
- `"sentence_from_words"`: Sentence-level timestamps generated from word data using punctuation
- `"both"`: All three formats in a single response

**Example using curl:**

```bash
# Basic sentence-level transcription
curl -X POST "http://localhost:8000/transcribe" \
     -F "file=@your_video.mp4" \
     -F "mode=sentence" \
     -F "return_full_text=true"

# Get sentences from word-level data
curl -X POST "http://localhost:8000/transcribe" \
     -F "file=@your_video.mp4" \
     -F "mode=sentence_from_words" \
     -F "return_full_text=true"

# Get all formats in one request
curl -X POST "http://localhost:8000/transcribe" \
     -F "file=@your_video.mp4" \
     -F "mode=both" \
     -F "return_full_text=true"
```

**Response:**

```json
{
  "transcription": [
    {
      "text": "Hello, this is a test.",
      "start": 0.0,
      "end": 2.5
    }
  ],
  "full_text": "Hello, this is a test.",
  "metadata": {
    "filename": "your_video.mp4",
    "mode": "sentence",
    "total_segments": 1,
    "duration_seconds": 2.5,
    "device_used": "cuda",
    "compute_type": "float16"
  }
}
```

### `POST /transcribe/batch`

Transcribe multiple files at once (max 10 files).

**Parameters:**

- `files` (required): Array of audio/video files
- `mode` (optional): "word", "sentence", "sentence_from_words", or "both" (default: "sentence")
- `return_full_text` (optional): Include concatenated transcript for each (default: true)

### `GET /health`

Health check endpoint.

### `GET /`

API information and available endpoints.

## Response Formats

### Word-level Mode (`mode=word`)

Returns both word-level and sentence-level data:

```json
{
  "transcription": [
    {
      "word": "Hello",
      "start": 0.0,
      "end": 0.5
    },
    {
      "word": "world.",
      "start": 0.6,
      "end": 1.0
    }
  ],
  "full_text": "Hello world."
}
```

Note: Word mode automatically generates a separate sentence-level file.

### Sentence-level Mode (`mode=sentence`)

Native Whisper sentence segmentation:

```json
{
  "transcription": [
    {
      "text": "Hello world, this is a test.",
      "start": 0.0,
      "end": 2.5
    }
  ]
}
```

### Sentence-from-Words Mode (`mode=sentence_from_words`)

Sentences generated from word data using punctuation:

```json
{
  "transcription": [
    {
      "sentence": "Hello world.",
      "start_time": 0.0,
      "end_time": 1.0,
      "duration": 1.0
    },
    {
      "sentence": "This is a test!",
      "start_time": 1.5,
      "end_time": 3.0,
      "duration": 1.5
    }
  ]
}
```

### Both Mode (`mode=both`)

Returns all three formats:

```json
{
  "word_level": [...],
  "sentence_native": [...],
  "sentence_from_words": [...],
  "full_text": {
    "word_level": "Hello world.",
    "sentence_native": "Hello world.",
    "sentence_from_words": "Hello world."
  }
}
```

## Supported File Formats

- **Video**: MP4, WebM, AVI, MOV, MKV
- **Audio**: MP3, WAV, M4A, AAC, OGG, FLAC

## Performance Notes

- **GPU**: If NVIDIA GPU with CUDA is available, it will be used automatically
- **CPU**: Falls back to CPU processing if GPU is not available
- **Model**: Uses Whisper "base" model by default (good balance of speed/accuracy)
- **Memory**: Temporary files are automatically cleaned up after processing

## Error Handling

The API provides detailed error messages for:

- Unsupported file formats
- File processing errors
- Model loading issues
- Transcription failures

## Development

### Project Structure

```
video-automation-test/
├── main.py                 # FastAPI server
├── start_server.py         # Python startup script
├── start_server.ps1        # PowerShell startup script
├── requirements.txt        # Dependencies
├── whisper_transcription/  # Original transcription module
│   └── transcribe_video.py
└── win-venv/              # Virtual environment
```

### Adding New Features

To extend the API:

1. Add new endpoints in `main.py`
2. Update requirements if needed
3. Test with the interactive docs at `/docs`

## Troubleshooting

### Common Issues

1. **CUDA not working**: Check CUDA installation and paths
2. **Model not found**: The first run will download the Whisper model
3. **Port in use**: Change the port in startup scripts if 8000 is busy
4. **File upload fails**: Check file format and size limits

### Logs

The server provides detailed logging for debugging:

- Model loading status
- Device selection (GPU/CPU)
- Processing progress
- Error details

## License

This project uses the faster-whisper library and follows the same licensing terms.
