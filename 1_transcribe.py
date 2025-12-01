import os
import sys
import time
from pathlib import Path

# --- 🛠️ CRITICAL NVIDIA DLL PATCH 🛠️ ---
# This forces Windows to find the drivers for your RTX 5090
try:
    import importlib

    # Import as runtime modules to avoid static analysis errors (and handle missing packages)
    try:
        cublas_mod = importlib.import_module("nvidia.cublas.lib")
        cudnn_mod = importlib.import_module("nvidia.cudnn.lib")
    except ModuleNotFoundError:
        raise ImportError("nvidia.cublas.lib or nvidia.cudnn.lib not available")

    cublas_path = os.path.dirname(cublas_mod.__file__)
    cudnn_path = os.path.dirname(cudnn_mod.__file__)

    # 1. Add to Python's internal DLL search path
    if hasattr(os, 'add_dll_directory'):
        os.add_dll_directory(cublas_path)
        os.add_dll_directory(cudnn_path)

    # 2. Add to System PATH (Double safety)
    os.environ['PATH'] = cublas_path + os.pathsep + os.environ['PATH']
    os.environ['PATH'] = cudnn_path + os.pathsep + os.environ['PATH']
    
    print("✅ NVIDIA Libraries patched successfully.")

except ImportError:
    print("⚠️ Warning: NVIDIA libraries not found via pip.")
    print("If you see a DLL error, run: pip install nvidia-cudnn-cu12 nvidia-cublas-cu12")
except Exception as e:
    print(f"⚠️ Warning: Could not apply DLL patch. Details: {e}")
# ----------------------------------------

from faster_whisper import WhisperModel

# --- CONFIGURATION ---
MODEL_SIZE = "large-v3"        # Best accuracy for Turkish
VIDEO_EXTENSIONS = [".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".webm"]
# ---------------------

def main():
    try:
        script_dir = Path(__file__).parent.resolve()
        
        # 1. Find Video Files
        video_files = []
        for ext in VIDEO_EXTENSIONS:
            video_files.extend(script_dir.glob(f"*{ext}"))
            video_files.extend(script_dir.glob(f"*{ext.upper()}"))
        
        video_files = list(set(video_files)) # Remove duplicates
        video_files.sort()
        
        if not video_files:
            print(f"❌ No video files found in {script_dir}")
            return
        
        print(f"Found {len(video_files)} video file(s).")

        # 2. Load Model (RTX 5090)
        print(f"--- 🎧 Loading {MODEL_SIZE} Model ---")
        start_load = time.time()
        
        # 'float16' is the sweet spot for RTX cards
        model = WhisperModel(MODEL_SIZE, device="cuda", compute_type="float16")
        
        print(f"✅ Model loaded in {time.time() - start_load:.2f} seconds.\n")
        
        # 3. Process Each File
        for idx, video_file in enumerate(video_files, 1):
            print(f"--- Processing {idx}/{len(video_files)}: {video_file.name} ---")
            
            output_file = script_dir / f"{video_file.stem}_transcript.txt"
            
            # Skip if already done
            if output_file.exists():
                print(f"⚠️ Transcript exists. Skipping...")
                continue
            
            try:
                print(f"Starting transcription (Turkish)...")
                start_time = time.time()
                
                # vad_filter=True removes silence/background noise
                segments, info = model.transcribe(
                    str(video_file), 
                    language="tr", 
                    beam_size=5, 
                    vad_filter=True
                )
                
                print(f"Detected Language: {info.language} ({info.language_probability:.0%})")
                print("Writing to file...", end="", flush=True)
                
                with open(output_file, "w", encoding="utf-8") as f:
                    # Header
                    f.write(f"--- TRANSCRIPT START: {video_file.name} ---\n")
                    f.write(f"Duration: {info.duration:.2f}s\n\n")
                    
                    segment_count = 0
                    for segment in segments:
                        # Format: [START-END] Text
                        line = f"[{segment.start:.2f}-{segment.end:.2f}] {segment.text.strip()}"
                        f.write(line + "\n")
                        
                        segment_count += 1
                        if segment_count % 50 == 0: print(".", end="", flush=True)

                elapsed = time.time() - start_time
                print(f"\n✅ Done! Saved to: {output_file.name}")
                print(f"Speed: {info.duration / elapsed:.1f}x realtime\n")
                
            except Exception as e:
                print(f"\n❌ Error on file {video_file.name}: {e}\n")

        print("=== All tasks completed ===")

    except Exception as e:
        print(f"❌ Fatal Error: {e}")

if __name__ == "__main__":
    main()