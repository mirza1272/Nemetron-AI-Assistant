"""
Text-to-Speech (TTS).

Converts the agent's text reply into natural-sounding speech using the
ElevenLabs REST API.
"""

import requests
import config


def synthesize_speech(text: str) -> bytes:
    """
    Convert text into speech audio.

    Returns raw MP3 bytes, or empty bytes if synthesis fails.
    """
    if not text:
        return b""

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{config.ELEVENLABS_VOICE_ID}"
    headers = {
        "xi-api-key": config.ELEVENLABS_API_KEY,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": text,
        "model_id": config.TTS_MODEL_ID,
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.8,
        },
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)

    if not response.ok:
        # ElevenLabs returns a JSON body describing exactly what went wrong
        # (invalid key, quota exceeded, bad voice id, etc.) — surface that
        # instead of a generic "401 Client Error" message.
        try:
            detail = response.json()
        except ValueError:
            detail = response.text
        raise RuntimeError(f"ElevenLabs API error {response.status_code}: {detail}")

    return response.content
