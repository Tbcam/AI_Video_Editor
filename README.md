# 🎬 AI Video Editor

GPU-accelerated video transcription and editing toolkit using Whisper AI and FFmpeg.

## Features

- **🎧 Audio Transcription** - Uses Faster-Whisper with NVIDIA GPU acceleration
- **✂️ Smart Video Cutting** - Automated scene extraction based on JSON timestamps
- **⚡ RTX 5090 Optimized** - Configured for high-performance GPU processing
- **🇹🇷 Turkish Language Support** - Optimized for Turkish transcription

## Prerequisites

- **Python 3.8+**
- **NVIDIA GPU** (RTX series recommended)
- **CUDA Toolkit** (12.x)
- **FFmpeg** with NVENC support

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/AI_Video_Editor.git
cd AI_Video_Editor
```

2. Install Python dependencies:
```bash
pip install faster-whisper nvidia-cublas-cu12 nvidia-cudnn-cu12
```

3. Fix NVIDIA DLL paths (Windows):
```bash
python fix_dlls.py
```

4. Verify GPU access:
```bash
python test_gpu.py
```

## Usage

### Transcription

**Basic transcription:**
```bash
python transcribe.py
```

**Batch transcription with metadata:**
```bash
python 1_transcribe.py
```

### Video Editing

1. Create a JSON file matching your video name (e.g., `video.json` for `video.mp4`)
2. Define clip timestamps:
```json
[
  {
    "start": 10.5,
    "end": 45.2,
    "description": "Opening scene"
  },
  {
    "start": 120.0,
    "end": 180.5,
    "description": "Main action"
  }
]
```

3. Run the cutter:
```bash
python gpu_cutter.py
```

## Troubleshooting

### DLL Errors (Windows)

If you see "Could not load library" errors:

```bash
python repair_setup.py
```

### Missing zlibwapi.dll

Download from: http://www.winimage.com/zLibDll/zlib123dllx64.zip

Extract and place `zlibwapi.dll` in the project folder.

### Linux Library Path

```bash
python find_libs.py
# Follow the output instructions
```

## File Structure

- `transcribe.py` - Simple transcription script
- `1_transcribe.py` - Advanced batch transcription with metadata
- `gpu_cutter.py` - GPU-accelerated video editor
- `fix_dlls.py` - Windows DLL path fixer
- `repair_setup.py` - Comprehensive environment repair
- `test_gpu.py` - GPU availability checker
- `check_gpu.py` - Detailed GPU diagnostics

## Configuration

Edit these constants in the scripts:

- `MODEL_SIZE = "large-v3"` - Whisper model size
- `ENCODER = "h264_nvenc"` - Video encoder (GPU vs CPU)
- `VIDEO_EXTS` - Supported video formats

## Performance

On RTX 5090:
- Transcription speed: ~10-15x realtime
- Video encoding: ~200-300 FPS (1080p)

## License

MIT License - See LICENSE file for details

## Contributing

Pull requests welcome! Please ensure code follows existing style.