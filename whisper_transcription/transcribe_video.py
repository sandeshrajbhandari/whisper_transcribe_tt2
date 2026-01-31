"""
Transcribe videos from inputs folder with word-level timestamps using faster-whisper.

Requirements:
    pip install faster-whisper ffmpeg-python
    # Also ensure ffmpeg is installed and in your PATH
"""

import json
import os

# Set up CUDNN environment variables before importing faster-whisper
# Use the correct "Program Files" spelling and a raw string to avoid escape-sequence issues.
cudnn_path = r"D:\Program Files\NVIDIA\CUDNN\bin\12.9"
if os.path.exists(cudnn_path):
    try:
        # Prefer using add_dll_directory on supported Python/Windows versions
        os.add_dll_directory(cudnn_path)
        print(f"Added CUDNN dll directory: {cudnn_path}")
    except AttributeError:
        # Fallback for environments without add_dll_directory: append to PATH if not present
        current_path = os.environ.get('PATH', '')
        if cudnn_path not in current_path:
            os.environ['PATH'] = current_path + os.pathsep + cudnn_path
            print(f"Added CUDNN path to environment: {cudnn_path}")
else:
    print(f"CUDNN path not found: {cudnn_path}")

from faster_whisper.utils import download_model
from faster_whisper import WhisperModel
import sys
import argparse

# Updated paths for new folder structure
INPUT_VIDEO_PATH = "inputs/wendover.mp4"
OUTPUT_JSON = "outputs/video_auto_test_transcript.json"
MODEL_DIR = "whisper_models/base"
MODEL_SIZE = "base"  # You can use "small", "medium", etc. for better accuracy

# Download model if not present
if not os.path.exists(MODEL_DIR):
    print(f"Model not found in {MODEL_DIR}, downloading...")
    download_model(MODEL_SIZE, output_dir=MODEL_DIR)

# Load model from local directory with intelligent device selection
def get_optimal_device_config():
    """
    Determine the best device and compute type configuration.
    Returns tuple of (device, compute_type)
    """
    try:
        # Try to import and test CUDA availability
        import ctranslate2
        
        # Check if CUDA is available in CTranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            try:
                # Test if we can actually use CUDA without errors
                test_model = WhisperModel(MODEL_DIR, device="cuda", compute_type="float16")
                # If we get here without exception, CUDA works
                print("✓ CUDA device detected and working, using GPU acceleration")
                return "cuda", "float16"
            except Exception as e:
                print(f"✗ CUDA detected but failed to initialize: {e}")
                print("→ Falling back to CPU")
                return "cpu", "int8"
        else:
            print("✗ No CUDA devices detected, using CPU")
            return "cpu", "int8"
    except Exception as e:
        print(f"✗ Error checking CUDA availability: {e}")
        print("→ Falling back to CPU")
        return "cpu", "int8"

# Get optimal configuration
device, compute_type = get_optimal_device_config()
model = WhisperModel(MODEL_DIR, device=device, compute_type=compute_type)
print(f"Model loaded with device='{device}', compute_type='{compute_type}'")
import faster_whisper

# Transcribe with word-level timestamps
def transcribe_with_word_timestamps(video_path):
    segments, info = model.transcribe(video_path, word_timestamps=True)
    words = []
    for segment in segments:
        for word in segment.words:
            words.append({
                "word": word.word,
                "start": word.start,
                "end": word.end
            })
    return words

# Convert word-level transcript to sentence-level using punctuation boundaries
def convert_words_to_sentences(word_transcript):
    """
    Convert word-level transcript to sentence-level using punctuation boundaries.
    Args:
        word_transcript: List of word dictionaries with 'word', 'start', 'end' keys
    Returns:
        List of sentence dictionaries with 'sentence', 'start_time', 'end_time', 'duration' keys
    """
    if not word_transcript:
        return []
    
    # Find sentence boundaries based on punctuation
    sentence_boundaries = []
    for i, item in enumerate(word_transcript):
        if item['word'].rstrip().endswith(('.', '!', '?')):
            sentence_boundaries.append(i)
    
    # If no punctuation found, treat the entire transcript as one sentence
    if not sentence_boundaries:
        sentence_boundaries.append(len(word_transcript) - 1)
    
    sentences_with_timestamps = []
    start_index = 0
    
    for boundary_index in sentence_boundaries:
        sentence_words = word_transcript[start_index : boundary_index + 1]
        sentence = "".join([item["word"] for item in sentence_words])
        start_time = word_transcript[start_index]["start"]
        end_time = word_transcript[boundary_index]["end"]
        
        # Calculate duration
        duration = round(end_time - start_time, 2)
        
        sentences_with_timestamps.append({
            "sentence": sentence.strip(),
            "start_time": start_time,
            "end_time": end_time,
            "duration": duration
        })
        start_index = boundary_index + 1
    
    return sentences_with_timestamps

# Transcribe and get sentence-level segments
def transcribe_to_sentences(video_path):
    # The 'segments' object is an iterator that yields sentence-like chunks
    segments, info = model.transcribe(video_path, word_timestamps=False) # No need for word timestamps here

    sentence_list = []
    print("Detected language '%s' with probability %f" % (info.language, info.language_probability))
    print("Transcribing...")
    
    for segment in segments:
        sentence_list.append({
            'text': segment.text.strip(),
            'start': segment.start,
            'end': segment.end
        })
        # Optional: Print progress to the console
        print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text.strip()}")

    return sentence_list

def main():
    parser = argparse.ArgumentParser(description="Transcribe video with word or sentence level timestamps.")
    parser.add_argument('--mode', choices=['word', 'sentence', 'both'], default='sentence', 
                       help='Transcription mode: word, sentence, or both (default: sentence)')
    parser.add_argument('--input', type=str, default=INPUT_VIDEO_PATH, help='Path to input video file')
    parser.add_argument('--device', choices=['auto', 'cpu', 'cuda'], default='auto', 
                       help='Force device usage: auto (detect best), cpu, or cuda (default: auto)')
    args = parser.parse_args()

    # Override device selection if specified
    global model
    if args.device != 'auto':
        if args.device == 'cpu':
            model = WhisperModel(MODEL_DIR, device="cpu", compute_type="int8")
            print(f"Model reloaded with forced CPU usage")
        elif args.device == 'cuda':
            try:
                model = WhisperModel(MODEL_DIR, device="cuda", compute_type="float16")
                print(f"Model reloaded with forced CUDA usage")
            except Exception as e:
                print(f"Failed to load with CUDA: {e}")
                print("Falling back to CPU")
                model = WhisperModel(MODEL_DIR, device="cpu", compute_type="int8")

    # Ensure output directory exists
    os.makedirs("outputs", exist_ok=True)

    print(f"Transcribing {args.input} in {args.mode} mode...")
    
    if args.mode == 'word':
        # Generate word-level transcript
        word_result = transcribe_with_word_timestamps(args.input)
        word_output_json = OUTPUT_JSON.replace('.json', '_word_level.json')
        
        with open(word_output_json, "w", encoding="utf-8") as f:
            json.dump(word_result, f, ensure_ascii=False, indent=2)
        print(f"Word-level transcription saved to {word_output_json}")
        
        # Also generate sentence-level from word-level data
        sentence_result = convert_words_to_sentences(word_result)
        sentence_output_json = OUTPUT_JSON.replace('.json', '_sentence_level.json')
        
        with open(sentence_output_json, "w", encoding="utf-8") as f:
            json.dump(sentence_result, f, ensure_ascii=False, indent=2)
        print(f"Sentence-level transcription (from word data) saved to {sentence_output_json}")
        
    elif args.mode == 'sentence':
        # Generate sentence-level transcript using native whisper segmentation
        result = transcribe_to_sentences(args.input)
        output_json = OUTPUT_JSON.replace('.json', '_sentence_level.json')
        
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"Sentence-level transcription saved to {output_json}")
        
    elif args.mode == 'both':
        # Generate both word-level and sentence-level transcripts
        print("Generating word-level transcript...")
        word_result = transcribe_with_word_timestamps(args.input)
        word_output_json = OUTPUT_JSON.replace('.json', '_word_level.json')
        
        with open(word_output_json, "w", encoding="utf-8") as f:
            json.dump(word_result, f, ensure_ascii=False, indent=2)
        print(f"Word-level transcription saved to {word_output_json}")
        
        print("Generating sentence-level transcript from word data...")
        sentence_result_from_words = convert_words_to_sentences(word_result)
        sentence_from_words_json = OUTPUT_JSON.replace('.json', '_sentence_from_words.json')
        
        with open(sentence_from_words_json, "w", encoding="utf-8") as f:
            json.dump(sentence_result_from_words, f, ensure_ascii=False, indent=2)
        print(f"Sentence-level transcription (from word data) saved to {sentence_from_words_json}")
        
        print("Generating native sentence-level transcript...")
        sentence_result_native = transcribe_to_sentences(args.input)
        sentence_native_json = OUTPUT_JSON.replace('.json', '_sentence_native.json')
        
        with open(sentence_native_json, "w", encoding="utf-8") as f:
            json.dump(sentence_result_native, f, ensure_ascii=False, indent=2)
        print(f"Native sentence-level transcription saved to {sentence_native_json}")

if __name__ == "__main__":
    main()
