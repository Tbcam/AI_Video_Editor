import os
from pathlib import Path
from faster_whisper import WhisperModel
import time

# --- CONFIGURATION ---
MODEL_SIZE = "large-v3"
# Extensions to look for
VIDEO_EXTS = {'.mp4', '.mkv', '.avi', '.mov'}
# ---------------------

def main():
    # 1. Setup Paths
    current_dir = Path(".")
    
    # Find all video files in the current folder
    videos = [f for f in current_dir.iterdir() if f.suffix.lower() in VIDEO_EXTS]
    videos.sort()

    if not videos:
        print("❌ No video files found in this folder.")
        return

    print(f"--- 🐧 Loading {MODEL_SIZE} on RTX 5090 ---")
    start_load = time.time()

    # Load model
    try:
        model = WhisperModel(MODEL_SIZE, device="cuda", compute_type="float16")
        print(f"✅ Model loaded in {time.time() - start_load:.2f} seconds.")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return

    # 2. Process Videos
    for video in videos:
        output_filename = f"{video.stem}_transcript.txt"
        if os.path.exists(output_filename):
            print(f"⚠️ Skipping {video.name} (Transcript exists)")
            continue

        print(f"\n🎥 Transcribing: {video.name}")
        print("   (This may take a moment to start while it analyzes audio...)")
        
        start_time = time.time()
        
        # vad_filter=True is CRITICAL for low quality mics/silence
        segments, info = model.transcribe(str(video), language="tr", vad_filter=True)

        print(f"   Detected Language: {info.language} ({info.language_probability:.0%})")
        
        # Write to file immediately so you can see results growing
        with open(output_filename, "w", encoding="utf-8") as f:
            count = 0
            for segment in segments:
                # Format: [START-END] Text
                line = f"[{segment.start:.2f}-{segment.end:.2f}] {segment.text.strip()}"
                
                # Write to file
                f.write(line + "\n")
                
                # Print progress to terminal
                print(line)
                count += 1

        elapsed = time.time() - start_time
        print(f"✅ Done! Saved to {output_filename}")
        print(f"   Time: {elapsed:.2f}s | Speed: {info.duration / elapsed:.1f}x realtime")

if __name__ == "__main__":
    main()
