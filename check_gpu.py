from faster_whisper import WhisperModel
import time

print("--- 🔍 GPU DIAGNOSTIC ---")
try:
    # Load the model on the GPU (cuda) using float16 (standard for RTX)
    print("Attempting to load model on RTX 5090...")
    start = time.time()
    
    model = WhisperModel("tiny", device="cuda", compute_type="float16")
    
    print(f"✅ SUCCESS! Model loaded in {time.time() - start:.2f} seconds.")
    print("   Your system is fully operational.")
    
except Exception as e:
    print(f"❌ FAILURE: {e}")
