import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


def build_prompt(transcript):
    prompt = "You are an expert meeting analyst. Analyze the transcript and extract structured insights.\n\n"
    prompt += "Return ONLY a valid JSON with keys: summary, key_topics, decisions, action_items, participants, sentiment.\n"
    prompt += "Each decision: {decision, owner}. Each action_item: {task, owner, due_date}.\n"
    prompt += "Rules: Return ONLY JSON. No markdown. No explanation.\n\n"
    prompt += "MEETING TRANSCRIPT:\n"
    prompt += transcript
    return prompt


def parse_response(raw_response):
    text = raw_response.strip()
    if text.startswith("```"):
        parts = text.split("\n")
        text = "\n".join(parts[1:-1])
    return json.loads(text)


def analyze_transcript(transcript, api_key=None):
    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")
    if api_key is None:
        api_key = os.getenv("GEMINI_API_KEY")
    genai.configure(api_key=api_key)
    gemini = genai.GenerativeModel("gemini-2.5-flash-lite")
    prompt = build_prompt(transcript)
    response = gemini.generate_content(prompt)
    return parse_response(response.text)