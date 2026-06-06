import subprocess
import os

def speak(text, output_path="output.wav"):
    cmd = [
        "espeak-ng",
        "-v", "ar",
        "-s", "140",
        "-a", "180",
        "-w", output_path,
        text
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        raise RuntimeError(f"[TTS] espeak-ng فشل: {result.stderr}")
    
    if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
        raise FileNotFoundError(f"[TTS] الملف فاضي: {output_path}")
    
    print(f"[TTS] ✅ تم إنشاء الملف: {output_path}")
    return output_path