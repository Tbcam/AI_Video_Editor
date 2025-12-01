import os
import sys
from pathlib import Path
import site

def find_paths():
    # 1. Find where pip installs packages
    site_packages = site.getsitepackages()[0]
    base_dir = Path(site_packages) / "nvidia"
    
    if not base_dir.exists():
        print(f"❌ Error: Could not find {base_dir}")
        return

    # 2. Hunt for the folders containing .so files (Linux DLLs)
    lib_paths = set()
    
    # Look specifically in cublas and cudnn
    for target in ["cublas", "cudnn"]:
        target_dir = base_dir / target / "lib"
        if target_dir.exists():
            lib_paths.add(str(target_dir))
        else:
            # Sometimes they are not in /lib, so search recursively
            found = list(base_dir.joinpath(target).rglob("libcublas.so*")) + \
                    list(base_dir.joinpath(target).rglob("libcudnn.so*"))
            if found:
                lib_paths.add(str(found[0].parent))

    # 3. Print the command
    if lib_paths:
        final_path = ":".join(lib_paths)
        print(f"export LD_LIBRARY_PATH={final_path}:$LD_LIBRARY_PATH")
    else:
        print("❌ Could not find .so library files.")

if __name__ == "__main__":
    find_paths()
