from faster_whisper import WhisperModel
import os

print("------------------------------------------------")
print("Testing GPU (CUDA) for Faster-Whisper...")

try:
    # We attempt to load the model directly onto the GPU
    # 'tiny' is used because it downloads in seconds
    model = WhisperModel("tiny", device="cuda", compute_type="float16")
    
    print("\n✅ SUCCESS! The RTX 5090 is active.")
    print("   Faster-Whisper is successfully using the GPU.")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\n[TROUBLESHOOTING NOTE]")
    print("If the error says 'Could not load library', it means Windows")
    print("cannot find the NVIDIA DLL files we just installed.")
    print("We can fix this easily in the next step.")

print("------------------------------------------------")