"""
FastAPI server for video/audio transcription using Whisper.

This server provides endpoints for transcribing video and audio files
with word-level or sentence-level timestamps.
"""

import os
import json
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Literal
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
import aiofiles

# Import transcription functions from whisper_transcription module
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'whisper_transcription'))

from transcribe_video import (
    transcribe_with_word_timestamps,
    transcribe_to_sentences,
    convert_words_to_sentences,
    WhisperModel,
    get_optimal_device_config,
    MODEL_DIR
)

app = FastAPI(
    title="Whisper Transcription API",
    description="API for transcribing video and audio files using OpenAI Whisper",
    version="1.0.0"
)

# Initialize the Whisper model once at startup
print("Initializing Whisper model...")
device, compute_type = get_optimal_device_config()
model = WhisperModel(MODEL_DIR, device=device, compute_type=compute_type)
print(f"Model loaded with device='{device}', compute_type='{compute_type}'")

# Update the global model in transcribe_video module
import transcribe_video
transcribe_video.model = model

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Whisper Transcription API",
        "version": "1.0.0",
        "endpoints": {
            "/transcribe": "POST - Upload audio/video file for transcription",
            "/health": "GET - Health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/transcribe")
async def transcribe_file(
    file: UploadFile = File(..., description="Audio or video file to transcribe"),
    mode: Literal["word", "sentence", "both", "sentence_from_words"] = Form(default="sentence", description="Transcription mode: word, sentence, both, or sentence_from_words"),
    return_full_text: bool = Form(default=True, description="Whether to return concatenated full transcript")
):
    """
    Transcribe an uploaded audio or video file.
    
    Parameters:
    - file: Audio or video file (supports various formats: mp4, mp3, wav, m4a, etc.)
    - mode: "word" for word-level, "sentence" for native sentence-level, "sentence_from_words" for sentences from word data, "both" for all formats
    - return_full_text: Whether to include a concatenated full transcript in the response
    
    Returns:
    - transcription: List of segments with timestamps (or multiple lists for "both" mode)
    - full_text: Concatenated transcript (if return_full_text=True)
    - metadata: Information about the transcription
    """
    
    # Validate file type
    allowed_extensions = {'.mp4', '.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac', '.webm', '.avi', '.mov', '.mkv'}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {file_extension}. Supported formats: {', '.join(allowed_extensions)}"
        )
    
    # Create temporary file to store the upload
    temp_dir = tempfile.mkdtemp()
    temp_file_path = os.path.join(temp_dir, f"temp_audio{file_extension}")
    
    try:
        # Save uploaded file to temporary location
        async with aiofiles.open(temp_file_path, 'wb') as temp_file:
            content = await file.read()
            await temp_file.write(content)
        
        # Perform transcription based on mode
        if mode == "word":
            transcription_result = transcribe_with_word_timestamps(temp_file_path)
            
            # Prepare response
            response_data = {
                "transcription": transcription_result,
                "metadata": {
                    "filename": file.filename,
                    "mode": mode,
                    "total_segments": len(transcription_result),
                    "device_used": device,
                    "compute_type": compute_type
                }
            }
            
            # Add full text if requested
            if return_full_text:
                full_text = " ".join([item["word"].strip() for item in transcription_result])
                response_data["full_text"] = full_text
            
            # Calculate total duration
            if transcription_result:
                total_duration = max(item["end"] for item in transcription_result)
                response_data["metadata"]["duration_seconds"] = total_duration
                
        elif mode == "sentence":
            transcription_result = transcribe_to_sentences(temp_file_path)
            
            # Prepare response
            response_data = {
                "transcription": transcription_result,
                "metadata": {
                    "filename": file.filename,
                    "mode": mode,
                    "total_segments": len(transcription_result),
                    "device_used": device,
                    "compute_type": compute_type
                }
            }
            
            # Add full text if requested
            if return_full_text:
                full_text = " ".join([item["text"].strip() for item in transcription_result])
                response_data["full_text"] = full_text
            
            # Calculate total duration
            if transcription_result:
                total_duration = max(item["end"] for item in transcription_result)
                response_data["metadata"]["duration_seconds"] = total_duration
                
        elif mode == "sentence_from_words":
            # Get word-level data first, then convert to sentences
            word_data = transcribe_with_word_timestamps(temp_file_path)
            transcription_result = convert_words_to_sentences(word_data)
            
            # Prepare response
            response_data = {
                "transcription": transcription_result,
                "metadata": {
                    "filename": file.filename,
                    "mode": mode,
                    "total_segments": len(transcription_result),
                    "device_used": device,
                    "compute_type": compute_type,
                    "source": "word_level_converted"
                }
            }
            
            # Add full text if requested
            if return_full_text:
                full_text = " ".join([item["sentence"].strip() for item in transcription_result])
                response_data["full_text"] = full_text
            
            # Calculate total duration
            if transcription_result:
                total_duration = max(item["end_time"] for item in transcription_result)
                response_data["metadata"]["duration_seconds"] = total_duration
                
        elif mode == "both":
            # Get both word-level and sentence-level data
            word_data = transcribe_with_word_timestamps(temp_file_path)
            sentence_native = transcribe_to_sentences(temp_file_path)
            sentence_from_words = convert_words_to_sentences(word_data)
            
            # Prepare response with all three formats
            response_data = {
                "word_level": word_data,
                "sentence_native": sentence_native,
                "sentence_from_words": sentence_from_words,
                "metadata": {
                    "filename": file.filename,
                    "mode": mode,
                    "word_segments": len(word_data),
                    "sentence_native_segments": len(sentence_native),
                    "sentence_from_words_segments": len(sentence_from_words),
                    "device_used": device,
                    "compute_type": compute_type
                }
            }
            
            # Add full text if requested
            if return_full_text:
                word_full_text = " ".join([item["word"].strip() for item in word_data])
                sentence_native_full_text = " ".join([item["text"].strip() for item in sentence_native])
                sentence_from_words_full_text = " ".join([item["sentence"].strip() for item in sentence_from_words])
                
                response_data["full_text"] = {
                    "word_level": word_full_text,
                    "sentence_native": sentence_native_full_text,
                    "sentence_from_words": sentence_from_words_full_text
                }
            
            # Calculate total duration
            if word_data:
                total_duration = max(item["end"] for item in word_data)
                response_data["metadata"]["duration_seconds"] = total_duration
        
        return JSONResponse(content=response_data)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error during transcription: {str(e)}"
        )
    
    finally:
        # Clean up temporary files
        try:
            shutil.rmtree(temp_dir)
        except Exception as e:
            print(f"Warning: Could not clean up temporary directory {temp_dir}: {e}")

@app.post("/transcribe/batch")
async def transcribe_batch(
    files: list[UploadFile] = File(..., description="Multiple audio or video files to transcribe"),
    mode: Literal["word", "sentence", "both", "sentence_from_words"] = Form(default="sentence", description="Transcription mode for all files"),
    return_full_text: bool = Form(default=True, description="Whether to return concatenated full transcript for each file")
):
    """
    Transcribe multiple uploaded audio or video files.
    
    Parameters:
    - files: List of audio or video files
    - mode: "word", "sentence", "sentence_from_words", or "both" for transcription mode
    - return_full_text: Whether to include concatenated full transcript for each file
    
    Returns:
    - results: List of transcription results for each file
    """
    
    if len(files) > 10:  # Limit batch size
        raise HTTPException(
            status_code=400,
            detail="Batch size limited to 10 files maximum"
        )
    
    results = []
    
    for file in files:
        try:
            # Use the single file transcription endpoint logic
            result = await transcribe_file(file, mode, return_full_text)
            result_data = result.body.decode('utf-8') if hasattr(result, 'body') else result
            if isinstance(result_data, str):
                result_data = json.loads(result_data)
            
            results.append({
                "filename": file.filename,
                "success": True,
                "result": result_data
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "success": False,
                "error": str(e)
            })
    
    return JSONResponse(content={"results": results})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)