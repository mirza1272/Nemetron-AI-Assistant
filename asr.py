"""
Speech-to-Text (ASR).

Sends recorded microphone audio to Groq's hosted Whisper endpoint and
returns the transcribed text. Groq's Whisper API is OpenAI-compatible
and is significantly faster than running Whisper locally.
"""

from groq import Groq
import config

_client = Groq(api_key=config.GROQ_API_KEY)


def transcribe_audio(audio_bytes: bytes, filename: str = "input.wav") -> str:
    """
    Transcribe raw audio bytes into text.

    Parameters
    ----------
    audio_bytes: raw bytes of a WAV/MP3/M4A/etc. audio file
    filename: filename hint (extension matters for the API to detect format)

    Returns
    -------
    The transcribed text, stripped of leading/trailing whitespace.
    """
    if not audio_bytes:
        return ""

    result = _client.audio.transcriptions.create(
        file=(filename, audio_bytes),
        model=config.ASR_MODEL,
        response_format="text",
        language="en",
        temperature=0.0,
    )

    # The Groq SDK returns a plain string when response_format="text"
    if isinstance(result, str):
        return result.strip()
    return getattr(result, "text", "").strip()
