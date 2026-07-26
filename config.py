"""
Central configuration for the Voice Agent.
All secrets are loaded from environment variables (via a local .env file
during development, or via Streamlit Cloud / host secrets in production).
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --- API keys -----------------------------------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")

# --- Model / voice selection ---------------------------------------------
# Groq Whisper model used for speech-to-text
ASR_MODEL = os.getenv("ASR_MODEL", "whisper-large-v3-turbo")

# Groq LLM used for the agent's reasoning + tool calling
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")

# ElevenLabs voice + model used for text-to-speech
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")  # "Rachel"
TTS_MODEL_ID = os.getenv("TTS_MODEL_ID", "eleven_turbo_v2_5")


def missing_keys() -> list[str]:
    """Return a list of required environment variables that are not set."""
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not ELEVENLABS_API_KEY:
        missing.append("ELEVENLABS_API_KEY")
    return missing
