import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from backend.transcriber import transcribe_audio_bytes, transcribe_text_input
from backend.analyzer import analyze_transcript

load_dotenv()

app = FastAPI(
    title="Meeting Insight Generator API",
    description="Converts meeting transcripts and audio into structured insights",
    version="1.0.0"
)

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextRequest(BaseModel):
    transcript: str


@app.get("/health")
def health_check():
    """Check if the server is running."""
    return {"status": "ok", "message": "Meeting Insight Generator is running"}


@app.post("/analyze-text")
def analyze_text(request: TextRequest):
    """
    Accept a plain text transcript and return structured insights.
    """
    try:
        transcript_data = transcribe_text_input(request.transcript)
        insights = analyze_transcript(transcript_data["text"])
        return {
            "success": True,
            "transcript": transcript_data["text"],
            "insights": insights
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/analyze-audio")
async def analyze_audio(file: UploadFile = File(...)):
    """
    Accept an audio file upload and return structured insights.
    Supports: mp3, wav, m4a, mp4, webm
    """
    allowed = [".mp3", ".wav", ".m4a", ".mp4", ".webm"]
    ext = os.path.splitext(file.filename)[1].lower()

    if ext not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {allowed}"
        )

    try:
        audio_bytes = await file.read()
        transcript_data = transcribe_audio_bytes(audio_bytes, suffix=ext)
        insights = analyze_transcript(transcript_data["text"])
        return {
            "success": True,
            "transcript": transcript_data["text"],
            "language": transcript_data["language"],
            "insights": insights
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio processing failed: {str(e)}")
