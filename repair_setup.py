import os
import sys
import subprocess
import shutil
import site
from pathlib import Path

def install_package(package_name):
    """Forces a clean install of a package using pip."""
    print(f"📦 Installing {package_name}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--force-reinstall", package_name])
        print(f"   ✅ Installed {package_name}")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Failed to install {package_name}. Error: {e}")

def find_nvidia_files():
    """Scans all Python paths to find where pip hid the nvidia folders."""
    found_files = []
    print("\n🔎 Scanning system paths for NVIDIA DLLs...")
    
    # Look in all paths where Python installs libraries (site-packages)
    possible_paths = sys.path
    
    target_folders = ["nvidia", "cublas", "cudnn"]
    
    for path in possible_paths:
        path = Path(path)
        if not path.exists(): continue
        
        # Look for 'nvidia' folder inside this path
        nvidia_dir = path / "nvidia"
        if nvidia_dir.exists():
            print(f"   found nvidia folder at: {nvidia_dir}")
            # Recursively look for .dll files inside
            for dll in nvidia_dir.rglob("*.dll"):
                found_files.append(dll)

    return found_files

def main():
    print(f"🛠️ STARTING REPAIR on {sys.executable}")
    
    # 1. Force Re-Install of the critical libraries
    print("---------------------------------------")
    install_package("nvidia-cublas-cu12")
    install_package("nvidia-cudnn-cu12")
    print("---------------------------------------")

    # 2. Find the files
    dlls = find_nvidia_files()
    
    if not dlls:
        print("❌ CRITICAL: No DLL files found even after install.")
        print("   Please check your internet connection.")
        return

    # 3. Copy them to the current directory
    dest_dir = Path(__file__).parent.resolve()
    print(f"\n🚚 Copying {len(dlls)} DLLs to: {dest_dir}")
    
    count = 0
    for dll in dlls:
        target = dest_dir / dll.name
        try:
            if not target.exists():
                shutil.copy(dll, target)
                print(f"   Copied: {dll.name}")
                count += 1
        except Exception as e:
            print(f"   Error copying {dll.name}: {e}")

    print(f"🎉 Repair Complete! Copied {count} new files.")
    
    # 4. Check for the manual file
    if not (dest_dir / "zlibwapi.dll").exists():
        print("\n⚠️  WARNING: 'zlibwapi.dll' is STILL MISSING!")
        print("   You must download it manually and drag it here.")
        print("   Link: http://www.winimage.com/zLibDll/zlib123dllx64.zip")
    else:
        print("\n✅ zlibwapi.dll is present.")
        print("🚀 You should be ready to run '1_transcribe.py' now.")

if __name__ == "__main__":
    main()