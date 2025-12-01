import json
import subprocess
import os
import time
from pathlib import Path

# --- SETTINGS ---
# Extensions to scan for
VIDEO_EXTS = {'.mp4', '.mkv', '.avi', '.mov', '.webm'}
# Encoder settings
# Use 'h264_nvenc' for NVIDIA GPUs (Fast)
# Use 'libx264' for CPU (Slow but works on any computer)
ENCODER = "h264_nvenc" 
# ----------------

def main():
    current_dir = Path(".")
    # Find video files in the current directory
    videos = [f for f in current_dir.iterdir() if f.suffix.lower() in VIDEO_EXTS]
    videos.sort()

    if not videos:
        print("❌ No video files found in this directory.")
        return

    print(f"--- 🎬 Auto-Edit Engine Started ---")
    print(f"📂 Videos found: {len(videos)}")
    
    processed_count = 0

    for video_path in videos:
        # 1. Look for a matching JSON file
        # Example: if video is "Movie.mkv", look for "Movie.json"
        json_path = video_path.with_suffix(".json")
        
        if not json_path.exists():
            # If no JSON exists, skip this video
            continue

        print(f"\n==========================================")
        print(f"🎥 Match Found: {video_path.name}")
        print(f"📄 Cut File: {json_path.name}")
        
        # 2. Read JSON
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                clips = json.load(f)
        except Exception as e:
            print(f"❌ JSON Error: {e}")
            continue

        # 3. Prepare Output Filename
        total_duration = sum(clip['end'] - clip['start'] for clip in clips)
        duration_str = f"{int(total_duration)}s"
        output_file = f"{video_path.stem}_{duration_str}_edited.mp4"

        # Check if output already exists
        if os.path.exists(output_file):
            print(f"⚠️ Skipping: Output file already exists ({output_file})")
            continue

        print(f"✂️  Scenes to cut: {len(clips)}")
        print(f"⏱️  New Duration: {duration_str}")
        
        # 4. Process Video
        process_video(video_path, clips, output_file)
        processed_count += 1

    print(f"\n✅ ALL TASKS COMPLETED!")
    print(f"Total videos edited: {processed_count}")

def process_video(input_video, clips, output_file):
    temp_files = []
    concat_list = []
    
    # Create a unique prefix for temp files to avoid collisions
    prefix = input_video.stem.replace(" ", "_")

    for i, clip in enumerate(clips):
        start = clip['start']
        end = clip['end']
        duration = end - start
        
        temp_name = f"temp_{prefix}_{i:03d}.mp4"
        temp_files.append(temp_name)
        
        print(f"   ► Scene {i+1}: {start:.1f}s - {end:.1f}s ({clip.get('description', 'No Desc')})")

        # FFmpeg Command
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", str(start),
            "-t", str(duration),
            "-i", str(input_video),
            "-c:v", ENCODER,        # Uses variable defined at top
            "-preset", "p7",        # Best quality for NVENC
            "-cq", "19",            # Constant Quality
            "-c:a", "aac",          # Audio Codec
            temp_name
        ]
        
        # If using CPU (libx264), remove NVENC specific flags like -cq and -preset p7
        if ENCODER == "libx264":
            cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", str(start),
            "-t", str(duration),
            "-i", str(input_video),
            "-c:v", "libx264",
            "-crf", "18",           # Quality for CPU (lower is better)
            "-preset", "fast",
            "-c:a", "aac",
            temp_name
            ]

        subprocess.run(cmd)
        concat_list.append(f"file '{temp_name}'")

    # Create Concat List
    list_name = f"concat_{prefix}.txt"
    with open(list_name, "w") as f:
        f.write("\n".join(concat_list))

    print("🔗 Merging clips...")
    merge_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat",
        "-safe", "0",
        "-i", list_name,
        "-c", "copy",
        str(output_file)
    ]
    subprocess.run(merge_cmd)

    # Cleanup
    if os.path.exists(list_name):
        os.remove(list_name)
    for f in temp_files:
        if os.path.exists(f):
            os.remove(f)

    print(f"✅ Saved: {output_file}")

if __name__ == "__main__":
    main()
