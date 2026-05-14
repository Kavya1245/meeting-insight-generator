import whisper
import os
import tempfile

model = None

def load_model(model_size: str = "base"):
    global model
    if model is None:
        print(f"Loading Whisper model: {model_size} ...")
        model = whisper.load_model(model_size)
        print("Whisper model loaded.")
    return model

def transcribe_audio(audio_path: str, model_size: str = "base") -> dict:
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    whisper_model = load_model(model_size)
    print(f"Transcribing: {audio_path}")
    result = whisper_model.transcribe(audio_path, fp16=False)
    return {
        "text": result["text"].strip(),
        "language": result.get("language", "unknown"),
        "segments": [
            {"start": round(seg["start"], 2), "end": round(seg["end"], 2), "text": seg["text"].strip()}
            for seg in result.get("segments", [])
        ],
    }

def transcribe_audio_bytes(audio_bytes: bytes, suffix: str = ".wav", model_size: str = "base") -> dict:
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name
    try:
        result = transcribe_audio(tmp_path, model_size)
    finally:
        os.remove(tmp_path)
    return result

def transcribe_text_input(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("Transcript text cannot be empty.")
    return {"text": text.strip(), "language": "text-input", "segments": []}
