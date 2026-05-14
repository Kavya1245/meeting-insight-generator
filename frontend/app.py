import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Meeting Insight Generator",
    page_icon="favicon.ico" if os.path.exists("favicon.ico") else None,
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px;
        margin-bottom: 2rem;
    }
    .insight-card {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.5rem 0;
    }
    .action-item {
        background: #fff8e1;
        border-left: 4px solid #ffc107;
        padding: 0.8rem;
        border-radius: 6px;
        margin: 0.4rem 0;
    }
    .decision-item {
        background: #e8f5e9;
        border-left: 4px solid #28a745;
        padding: 0.8rem;
        border-radius: 6px;
        margin: 0.4rem 0;
    }
    .sentiment-positive { color: #28a745; font-weight: bold; font-size: 1.3rem; }
    .sentiment-negative { color: #dc3545; font-weight: bold; font-size: 1.3rem; }
    .sentiment-neutral  { color: #6c757d; font-weight: bold; font-size: 1.3rem; }
</style>
""", unsafe_allow_html=True)


def call_analyze_text(transcript):
    try:
        response = requests.post(
            f"{BACKEND_URL}/analyze-text",
            json={"transcript": transcript},
            timeout=60
        )
        return response.json()
    except Exception as e:
        return {"success": False, "detail": str(e)}


def call_analyze_audio(audio_bytes, filename):
    try:
        response = requests.post(
            f"{BACKEND_URL}/analyze-audio",
            files={"file": (filename, audio_bytes)},
            timeout=300
        )
        return response.json()
    except Exception as e:
        return {"success": False, "detail": str(e)}


def build_report(transcript, insights):
    lines = []
    lines.append("MEETING INSIGHT REPORT")
    lines.append("=" * 50)
    lines.append("")
    lines.append("SUMMARY")
    lines.append(insights.get("summary", "N/A"))
    lines.append("")
    lines.append("PARTICIPANTS")
    for p in insights.get("participants", []):
        lines.append(f"  - {p}")
    lines.append("")
    lines.append("KEY TOPICS")
    for t in insights.get("key_topics", []):
        lines.append(f"  - {t}")
    lines.append("")
    lines.append("DECISIONS MADE")
    for d in insights.get("decisions", []):
        lines.append(f"  - {d['decision']}")
        if d.get("owner"):
            lines.append(f"    Owner: {d['owner']}")
    lines.append("")
    lines.append("ACTION ITEMS")
    for item in insights.get("action_items", []):
        lines.append(f"  - {item['task']}")
        lines.append(f"    Owner: {item.get('owner', 'TBD')} | Due: {item.get('due_date', 'TBD')}")
    lines.append("")
    lines.append(f"SENTIMENT: {insights.get('sentiment', 'N/A').upper()}")
    lines.append("")
    lines.append("FULL TRANSCRIPT")
    lines.append("-" * 50)
    lines.append(transcript)
    return "\n".join(lines)


def show_insights(result):
    if not result.get("success"):
        st.error(f"Error: {result.get('detail', 'Unknown error')}")
        return

    insights = result["insights"]
    transcript = result["transcript"]

    st.success("Insights extracted successfully!")
    st.markdown("---")

    # Row 1: Summary + Sentiment
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader("Summary")
        st.markdown(
            f'<div class="insight-card">{insights.get("summary", "N/A")}</div>',
            unsafe_allow_html=True
        )
    with col2:
        st.subheader("Sentiment")
        sentiment = insights.get("sentiment", "neutral").lower()
        label = sentiment.upper()
        st.markdown(
            f'<div class="sentiment-{sentiment}">{label}</div>',
            unsafe_allow_html=True
        )

    st.markdown("")

    # Row 2: Participants + Key Topics
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Participants")
        for p in insights.get("participants", []):
            st.markdown(f"- {p}")
    with col4:
        st.subheader("Key Topics")
        for topic in insights.get("key_topics", []):
            st.markdown(f"- {topic}")

    st.markdown("")

    # Decisions
    st.subheader("Decisions Made")
    decisions = insights.get("decisions", [])
    if decisions:
        for d in decisions:
            owner = f" &mdash; Owner: <b>{d['owner']}</b>" if d.get("owner") else ""
            st.markdown(
                f'<div class="decision-item">{d["decision"]}{owner}</div>',
                unsafe_allow_html=True
            )
    else:
        st.info("No decisions recorded.")

    st.markdown("")

    # Action Items
    st.subheader("Action Items")
    action_items = insights.get("action_items", [])
    if action_items:
        for item in action_items:
            owner = item.get("owner", "TBD")
            due = item.get("due_date", "TBD") or "TBD"
            st.markdown(
                f'<div class="action-item">{item["task"]}<br>'
                f'<small>Owner: {owner} &nbsp;|&nbsp; Due: {due}</small></div>',
                unsafe_allow_html=True
            )
    else:
        st.info("No action items recorded.")

    st.markdown("")

    # Transcript + Download
    with st.expander("View Full Transcript"):
        st.text_area("", transcript, height=200)

    report = build_report(transcript, insights)
    st.download_button(
        label="Download Report as .txt",
        data=report,
        file_name="meeting_insights.txt",
        mime="text/plain"
    )


# ─── MAIN UI ───────────────────────────────────────────────

st.markdown(
    '<div class="main-header">'
    '<h1>Meeting Insight Generator</h1>'
    '<p>Turn your meetings into structured insights instantly</p>'
    '</div>',
    unsafe_allow_html=True
)

st.subheader("Choose Input Method")
tab1, tab2 = st.tabs(["Paste Transcript", "Upload Audio File"])

with tab1:
    st.markdown("Paste your meeting transcript below:")
    transcript_input = st.text_area(
        "",
        placeholder="Sarah: Let's get started...\nRavi: The backend is ready...",
        height=250
    )
    if st.button("Generate Insights", type="primary", key="text_btn"):
        if not transcript_input.strip():
            st.warning("Please paste a transcript first.")
        else:
            with st.spinner("Analyzing your meeting..."):
                result = call_analyze_text(transcript_input)
            show_insights(result)

with tab2:
    st.markdown("Upload a meeting audio file (MP3, WAV, M4A):")
    audio_file = st.file_uploader(
        "",
        type=["mp3", "wav", "m4a", "mp4", "webm"]
    )
    if audio_file is not None:
        st.audio(audio_file)
        if st.button("Transcribe and Generate Insights", type="primary", key="audio_btn"):
            with st.spinner("Transcribing audio and analyzing... (this may take 1-2 minutes)"):
                result = call_analyze_audio(audio_file.read(), audio_file.name)
            show_insights(result)
