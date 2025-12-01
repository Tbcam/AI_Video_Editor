import os
import shutil
from pathlib import Path
import sys

def smart_copy():
    print(f"🐍 Python is running from: {sys.executable}")
    print("🔎 locating NVIDIA libraries via import...")

    try:
        import nvidia.cublas
        import nvidia.cudnn
    except ImportError:
        print("\n❌ CRITICAL ERROR: Python cannot find 'nvidia-cublas' or 'nvidia-cudnn'.")
        print("   Run this command first:")
        print(f'   & "{sys.executable}" -m pip install nvidia-cublas-cu12 nvidia-cudnn-cu12')
        return

    # 1. Ask the modules exactly where they live
    # Note: The DLLs are usually in the 'bin' or 'lib' subfolder of the package
    cublas_dir = Path(os.path.dirname(nvidia.cublas.__file__)) / "bin"
    cudnn_dir = Path(os.path.dirname(nvidia.cudnn.__file__)) / "bin"

    # 2. Define destination (Where this script is running)
    dest_dir = Path(__file__).parent.resolve()
    print(f"📂 Target Folder: {dest_dir}")

    source_dirs = [cublas_dir, cudnn_dir]
    count = 0

    print("\n--- 🚚 Starting Copy ---")
    for source in source_dirs:
        if not source.exists():
            # Fallback: Sometimes they are directly in the folder, not in 'bin'
            source = source.parent 
        
        if not source.exists():
            print(f"⚠️ Could not locate DLL folder inside: {source.parent}")
            continue

        print(f"   Source: {source}")
        
        # Copy all .dll files
        for dll in source.glob("*.dll"):
            target = dest_dir / dll.name
            if not target.exists():
                try:
                    shutil.copy(dll, target)
                    print(f"   ✅ Copied: {dll.name}")
                    count += 1
                except Exception as e:
                    print(f"   ❌ Failed to copy {dll.name}: {e}")
            else:
                # If it exists, we skip (or you can force overwrite)
                print(f"   ℹ️ Exists: {dll.name}")

    print(f"\n🎉 Operation Complete. Copied {count} new DLLs.")
    
    # 3. Check for the final boss: zlibwapi.dll
    zlib = dest_dir / "zlibwapi.dll"
    if zlib.exists():
        print("✅ zlibwapi.dll is present.")
    else:
        print("❌ WARNING: zlibwapi.dll is MISSING.")
        print("   You MUST download it and drag it here manually.")
        print("   Link: http://www.winimage.com/zLibDll/zlib123dllx64.zip")

if __name__ == "__main__":
    smart_copy()