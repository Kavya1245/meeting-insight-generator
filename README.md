# Meeting Insight Generator

An AI-powered web app that converts meeting transcripts and audio recordings into structured insights — summaries, decisions, action items, key topics, and sentiment analysis.

Built for **Vibeathon 2.0**

---

## What it does

Paste a meeting transcript or upload an audio file and get back:

- **Summary** — a clear 3-5 sentence overview of the meeting
- **Participants** — everyone who attended
- **Key Topics** — main subjects discussed
- **Decisions Made** — what was decided and by whom
- **Action Items** — tasks with owners and due dates
- **Sentiment** — overall meeting tone (positive / neutral / negative)
- **Download Report** — export everything as a .txt file

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI + Uvicorn |
| Speech-to-Text | OpenAI Whisper (local) |
| AI Extraction | Google Gemini 2.5 Flash Lite |
| Language | Python 3.14 |

---

## Project Structure

```
meeting_insight_generator/
├── backend/
│   ├── __init__.py
│   ├── transcriber.py    # Whisper audio-to-text
│   ├── analyzer.py       # Gemini AI insight extraction
│   └── main.py           # FastAPI server
├── frontend/
│   └── app.py            # Streamlit web UI
├── sample_inputs/
│   └── sample_transcript.txt
├── .env.example
├── .gitignore
└── requirements.txt
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/meeting_insight_generator.git
cd meeting_insight_generator
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install setuptools wheel
pip install openai-whisper
pip install -r requirements.txt
```

### 4. Set up environment variables

```bash
copy .env.example .env
```

Edit `.env` and add your API key:

```
GEMINI_API_KEY=your_gemini_api_key_here
BACKEND_URL=http://localhost:8000
```

Get a free Gemini API key at: https://aistudio.google.com/apikey

### 5. Run the app

Open two terminals:

**Terminal 1 — Backend:**
```bash
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
streamlit run frontend/app.py
```

Open your browser at: **http://localhost:8501**

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check server status |
| POST | /analyze-text | Analyze transcript text |
| POST | /analyze-audio | Analyze audio file |

Interactive API docs: **http://localhost:8000/docs**

---

## Supported Audio Formats

MP3, WAV, M4A, MP4, WEBM

---

## Sample Output

```
SUMMARY
The Q3 planning meeting focused on finalizing scope and timelines.
A decision was made to drop OAuth1 support entirely.

DECISIONS
- Drop OAuth1 support (Owner: Ravi)
- June 10th launch target (Owner: Sarah)

ACTION ITEMS
- Send API spec to Priya (Owner: Ravi | Due: Thursday)
- Set up staging environment (Owner: Ravi | Due: Next Friday)

SENTIMENT: POSITIVE
```

---

## Team

Built with love for Vibeathon 2.0
