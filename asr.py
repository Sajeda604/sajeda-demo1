from faster_whisper import WhisperModel
def transcribe(audio_path):
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, language="ar")
    return " ".join(s.text for s in segments).strip()
