import sys
import os
import time

from asr import transcribe
from llm import generate
from tts import speak


def main():
    if len(sys.argv) < 2:
        print("❌ Usage: python main.py input.wav")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.exists(input_file):
        print(f"❌ File not found: {input_file}")
        sys.exit(1)

    print("=" * 50)
    print("🤖 Arabic Voice Agent — Local Pipeline")
    print("=" * 50)

    start_time = time.time()

    # ── Stage 1: ASR ──────────────────────────────────
    print("\n📍 Stage 1: Speech-to-Text (ASR)")
    asr_start = time.time()

    text = transcribe(input_file)

    print(f"📝 Transcribed text: {text}")
    print(f"⏱  ASR time: {time.time() - asr_start:.1f}s")

    if not text.strip():
        print("❌ ASR returned empty text. Check audio file.")
        sys.exit(1)

    # ── Stage 2: LLM ──────────────────────────────────
    print("\n📍 Stage 2: LLM Response Generation")
    llm_start = time.time()

    reply = generate(text)

    print(f"💬 LLM reply: {reply}")
    print(f"⏱  LLM time: {time.time() - llm_start:.1f}s")

    # ── Stage 3: TTS ──────────────────────────────────
    print("\n📍 Stage 3: Text-to-Speech (TTS)")
    tts_start = time.time()

    output_file = "output.wav"
    speak(reply, output_file)

    print(f"🔊 Output file: {output_file}")
    print(f"⏱  TTS time: {time.time() - tts_start:.1f}s")

    # ── Summary ───────────────────────────────────────
    print("\n" + "=" * 50)
    print("✅ Pipeline complete")
    print(f"🔊 Output: {output_file}")
    print(f"⏱  Total time: {time.time() - start_time:.1f}s")
    print("=" * 50)


if __name__ == "__main__":
    main()
