"""
Nemetron Voice — Streamlit front end.

Pipeline: microphone audio -> Groq Whisper (ASR) -> Groq LLM agent
(with tool calling) -> ElevenLabs (TTS) -> spoken reply.
"""

import base64
import hashlib
import html as html_lib
import pathlib

import streamlit as st

import config
from speech_to_text import transcribe_audio
from llm_agent import get_agent_response
from tts import synthesize_speech

_LOGO_PATH = pathlib.Path(__file__).parent / "logo.png"

_C = {
    "bg":            "#0a0a0c",
    "surface":       "#111114",
    "surface_alt":   "#18181b",
    "accent":        "#76b900",
    "accent_dim":    "rgba(118,185,0,0.12)",
    "accent_glow":   "rgba(118,185,0,0.25)",
    "accent_border": "rgba(118,185,0,0.18)",
    "teal":          "#2dd4bf",
    "teal_dim":      "rgba(45,212,191,0.10)",
    "text":          "#e4e4e7",
    "text_muted":    "#a1a1aa",
    "text_dim":      "#71717a",
    "border":        "rgba(255,255,255,0.06)",
    "error":         "#f87171",
    "error_dim":     "rgba(248,113,113,0.10)",
}

st.set_page_config(page_title="Nemetron Voice", page_icon=None, layout="wide")


@st.cache_data
def _load_logo_b64() -> str:
    if _LOGO_PATH.exists():
        return base64.b64encode(_LOGO_PATH.read_bytes()).decode()
    return ""


def _safe(text: str) -> str:
    return html_lib.escape(str(text))


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
def _inject_css() -> None:
    C = _C
    logo_b64 = _load_logo_b64()
    if logo_b64:
        orb_bg = (
            f"url('data:image/png;base64,{logo_b64}') center/cover no-repeat, "
            f"radial-gradient(circle at 38% 38%, {C['accent_dim']}, {C['surface']} 72%)"
        )
    else:
        orb_bg = f"radial-gradient(circle at 38% 38%, {C['accent_dim']}, {C['surface']} 72%)"

    n_after = "" if logo_b64 else f"""
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button::after {{
    content: "N" !important;
    font-size: 2.6rem !important;
    font-weight: 700 !important;
    color: {C["accent"]} !important;
    text-shadow: 0 0 18px rgba(118,185,0,0.35) !important;
    pointer-events: none !important;
}}"""

    st.markdown(f"""<style>
/* ── base ──────────────────────────────────────────── */
html, body,
[data-testid="stAppViewContainer"],
[data-testid="stApp"] {{
    background: {C["bg"]} !important;
    color: {C["text"]};
    font-family: "Inter", -apple-system, BlinkMacSystemFont,
                 "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}}
[data-testid="stHeader"] {{ background: transparent !important; }}
[data-testid="stToolbar"],
footer, #MainMenu,
[data-testid="stDecoration"],
.stDeployButton {{ display: none !important; }}

.main .block-container {{
    padding-top: 0.3rem !important;
    padding-bottom: 0 !important;
    max-width: 82rem;
}}

/* ── header ────────────────────────────────────────── */
[data-testid="stHorizontalBlock"] {{
    margin-top: -2rem !important;
}}

.nm-hdr {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.3rem 0.2rem;
    border-bottom: 1px solid {C["border"]};
    margin-bottom: -3rem;
}}
.nm-hdr-brand {{ display:flex; align-items:baseline; gap:0.5rem; }}
.nm-hdr-mark {{
    font-size: 1rem; font-weight: 700;
    letter-spacing: 0.18em; color: {C["accent"]};
    text-transform: uppercase;
}}
.nm-hdr-tag {{ font-size:0.65rem; color:{C["text_dim"]}; }}
.nm-hdr-chip {{
    display:inline-flex; align-items:center; gap:0.3rem;
    font-size:0.62rem; color:{C["accent"]};
    background:{C["accent_dim"]}; padding:0.15rem 0.5rem;
    border-radius:999px; border:1px solid {C["accent_border"]};
}}
.nm-hdr-dot {{
    width:5px; height:5px; border-radius:50%;
    background:{C["accent"]}; animation:nm-blink 2.5s ease-in-out infinite;
}}
@keyframes nm-blink {{ 0%,100%{{opacity:.4}} 50%{{opacity:1}} }}

/* ── voice hero ────────────────────────────────────── */
.nm-hero {{
    text-align: center;
    padding: 0.3rem 0 0.1rem;
}}
.nm-state {{
    font-size: 0.72rem; font-weight: 600;
    letter-spacing: 0.14em; text-transform: uppercase;
    color: {C["accent"]}; margin-bottom: 0.1rem;
}}
.nm-hint {{
    font-size: 0.68rem; color: {C["text_dim"]};
    max-width: 22rem; margin: 0 auto; line-height: 1.4;
}}

/* ═══════════════════════════════════════════════════════
   N ORB — the st.audio_input button IS the orb.
   Fix 2 (widget reset) ensures only 1 button ever exists.
   ═══════════════════════════════════════════════════════ */
[class*="st-key-nm_rec"] {{
    display: flex !important;
    justify-content: center !important;
    margin: 1.5rem auto 1.5rem !important;
    min-height: 180px !important;
}}
[class*="st-key-nm_rec"] label {{
    display: none !important;
}}
[class*="st-key-nm_rec"] [data-testid="stAudioInput"],
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] > div {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    overflow: visible !important;
}}
/* hide non-button elements */
[class*="st-key-nm_rec"] audio,
[class*="st-key-nm_rec"] canvas,
[class*="st-key-nm_rec"] a {{
    display: none !important;
}}
/* make the timer text invisible */
[class*="st-key-nm_rec"] [data-testid="stAudioInput"],
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] > div {{
    color: transparent !important;
}}
/* the button = the N orb */
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button {{
    width: 150px !important;
    height: 150px !important;
    min-width: 150px !important;
    min-height: 150px !important;
    border-radius: 50% !important;
    background: {orb_bg} !important;
    border: 2px solid {C["accent_border"]} !important;
    cursor: pointer !important;
    box-shadow: 0 0 28px {C["accent_dim"]},
                0 0 60px rgba(118,185,0,0.06) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    position: relative !important;
    padding: 0 !important;
    margin: 0 auto !important;
    color: transparent !important;
    outline: none !important;
    overflow: visible !important;
    animation: nm-orb-idle 4s ease-in-out infinite !important;
    transition: box-shadow 0.3s, border-color 0.3s !important;
    -webkit-appearance: none !important;
    appearance: none !important;
    pointer-events: auto !important;
}}
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button:hover {{
    box-shadow: 0 0 40px {C["accent_glow"]},
                0 0 70px rgba(118,185,0,0.10) !important;
    border-color: {C["accent"]} !important;
}}
/* hide svg mic icon and inner spans/divs */
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button svg,
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button > span,
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button > div,
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button p {{
    display: none !important;
}}
/* N letter (only when logo.png is absent) */
{n_after}
/* decorative ring */
[class*="st-key-nm_rec"] [data-testid="stAudioInput"] button::before {{
    content: "" !important;
    position: absolute !important;
    inset: -12px !important;
    border-radius: 50% !important;
    border: 1px solid {C["accent_border"]} !important;
    animation: nm-ring 18s linear infinite !important;
    pointer-events: none !important;
}}

@keyframes nm-orb-idle {{
    0%,100% {{ box-shadow: 0 0 25px {C["accent_dim"]}; }}
    50%     {{ box-shadow: 0 0 38px {C["accent_glow"]}; }}
}}
@keyframes nm-ring {{ to {{ transform: rotate(360deg); }} }}

@media (prefers-reduced-motion: reduce) {{
    [class*="st-key-nm_rec"] [data-testid="stAudioInput"] button,
    [class*="st-key-nm_rec"] [data-testid="stAudioInput"] button::before,
    .nm-hdr-dot {{
        animation: none !important;
    }}
}}

/* ── privacy ───────────────────────────────────────── */
.nm-privacy {{
    font-size: 0.54rem; color: {C["text_dim"]};
    opacity: 0.5; text-align: center;
    margin: 0.3rem auto 0; max-width: 22rem; line-height: 1.4;
}}

/* ── autoplay — invisible but audible ──────────────── */
.st-key-nm_autoplay {{
    height: 0 !important;
    overflow: hidden !important;
    position: absolute !important;
    opacity: 0 !important;
    pointer-events: none !important;
}}

/* ── replay player — compact, dark ─────────────────── */
.nm-replay-lbl {{
    font-size: 0.62rem; font-weight: 500;
    letter-spacing: 0.06em; color: {C["teal"]};
    text-transform: uppercase; text-align: center;
    margin-top: 0.3rem; margin-bottom: 0.1rem;
}}
.st-key-nm_replay {{
    max-width: 16rem !important;
    margin: 0 auto !important;
}}
.st-key-nm_replay audio {{
    color-scheme: dark !important;
    width: 100% !important;
    height: 32px !important;
}}

/* ── chat panel ────────────────────────────────────── */
.nm-chat {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    height: calc(100vh - 80px);
    overflow: hidden;
}}
.nm-chat-hdr {{
    display: flex; align-items: center;
    justify-content: space-between;
    padding: 0.5rem 0.8rem;
    border-bottom: 1px solid {C["border"]};
    flex-shrink: 0;
}}
.nm-chat-ttl {{
    font-size: 0.68rem; font-weight: 600;
    letter-spacing: 0.1em; text-transform: uppercase;
    color: {C["text_muted"]};
}}
.nm-chat-count {{ font-size: 0.58rem; color: {C["text_dim"]}; }}

.nm-chat-scroll {{
    flex: 1; overflow-y: auto;
    padding: 0.6rem 0.8rem;
    display: flex; flex-direction: column;
}}
.nm-chat-scroll::-webkit-scrollbar {{ width: 4px; }}
.nm-chat-scroll::-webkit-scrollbar-track {{ background: {C["bg"]}; }}
.nm-chat-scroll::-webkit-scrollbar-thumb {{
    background: {C["text_dim"]}; border-radius: 4px;
}}

.nm-msg {{ display:flex; margin-bottom:0.5rem; }}
.nm-msg--u {{ justify-content:flex-end; }}
.nm-msg--n {{ justify-content:flex-start; }}
.nm-bbl {{
    max-width: 85%; padding: 0.2rem 0.6rem;
    border-radius: 8px; font-size: 0.82rem;
    line-height: 1.4; word-break: break-word;
}}
.nm-bbl--u {{
    background: {C["surface_alt"]};
    border: 1px solid {C["border"]};
    border-bottom-right-radius: 3px;
    color: {C["text"]};
}}
.nm-bbl--n {{
    background: linear-gradient(135deg,
        rgba(118,185,0,0.08), rgba(118,185,0,0.02));
    border: 1px solid {C["accent_border"]};
    border-bottom-left-radius: 3px;
    color: {C["text"]};
}}
.nm-rl {{
    display:block; font-size:0.55rem; font-weight:600;
    text-transform:uppercase; letter-spacing:0.08em;
    margin-bottom: 0;
}}
.nm-rl--u {{ color:{C["text_muted"]}; }}
.nm-rl--n {{ color:{C["accent"]}; }}

.nm-empty {{
    display:flex; flex-direction:column;
    align-items:center; justify-content:center;
    flex:1; text-align:center; padding:2rem 1rem;
}}
.nm-empty-ttl {{ font-size:0.78rem; color:{C["text_muted"]}; margin-bottom:0.8rem; }}
.nm-empty-list {{ display:flex; flex-direction:column; gap:0.35rem; align-items:center; }}
.nm-empty-item {{
    font-size:0.68rem; color:{C["text_dim"]};
    background:{C["surface_alt"]}; border:1px solid {C["border"]};
    padding:0.3rem 0.7rem; border-radius:7px;
}}

/* ── clear button ──────────────────────────────────── */
.st-key-nm_clear {{ display:flex; justify-content:flex-end; margin-top:0.3rem; }}
.st-key-nm_clear button {{
    background:transparent !important;
    border:1px solid {C["border"]} !important;
    color:{C["text_dim"]} !important;
    font-size:0.64rem !important;
    padding:0.12rem 0.5rem !important;
    border-radius:5px !important;
}}
.st-key-nm_clear button:hover {{
    background:{C["accent_dim"]} !important;
    color:{C["accent"]} !important;
}}

/* ── errors ────────────────────────────────────────── */
.nm-err {{
    background:{C["error_dim"]}; border:1px solid rgba(248,113,113,0.18);
    border-radius:8px; padding:0.5rem 0.8rem;
    margin:0.3rem auto; max-width:20rem; text-align:center;
}}
.nm-err-txt {{ font-size:0.74rem; color:{C["error"]}; line-height:1.4; }}

.nm-cfg-err {{
    max-width:24rem; margin:4rem auto; text-align:center;
    padding:1.5rem 1.2rem; background:{C["surface"]};
    border:1px solid rgba(248,113,113,0.18); border-radius:12px;
}}
.nm-cfg-err h3 {{ color:{C["error"]}; font-size:0.95rem; margin-bottom:0.4rem; }}
.nm-cfg-err p {{ color:{C["text_muted"]}; font-size:0.75rem; line-height:1.5; }}
.nm-cfg-err code {{
    background:{C["accent_dim"]}; padding:0.1rem 0.25rem;
    border-radius:3px; font-size:0.7rem; color:{C["accent"]};
}}

.nm-foot {{
    text-align:center; padding:0.3rem 0.5rem; margin-top:0.1rem;
}}
.nm-foot-txt {{
    font-size:0.52rem; color:{C["text_dim"]};
    line-height:1.5; opacity:0.45;
}}

/* ── responsive ────────────────────────────────────── */
@media (max-width: 768px) {{
    [class*="st-key-nm_rec"] [data-testid="stAudioInput"] button {{
        width:120px !important; height:120px !important;
        min-width:120px !important; min-height:120px !important;
    }}
    .nm-chat {{ height:55vh; margin-top:0.4rem; }}
    .nm-hdr-tag {{ display:none; }}
    .nm-bbl {{ max-width:92%; }}
}}
</style>""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
def _init_state() -> None:
    for key, default in {
        "history": [],
        "last_audio_hash": None,
        "pending_audio": None,
        "tts_error": None,
        "nm_replay_audio": None,
        "nm_turn_count": 0,
        "nm_error": None,
        "nm_rec_key": 0,
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default


def _clear_session() -> None:
    st.session_state.history = []
    st.session_state.last_audio_hash = None
    st.session_state.pending_audio = None
    st.session_state.tts_error = None
    st.session_state.nm_replay_audio = None
    st.session_state.nm_turn_count = 0
    st.session_state.nm_error = None
    st.session_state.nm_rec_key = 0


# ---------------------------------------------------------------------------
# Audio processing (original pipeline preserved)
# ---------------------------------------------------------------------------
def _process_audio(audio_bytes: bytes) -> None:
    with st.spinner("Transcribing audio..."):
        transcript = transcribe_audio(audio_bytes, filename="input.wav")

    if not transcript:
        st.session_state.nm_error = (
            "Could not detect clear speech. Please try again."
        )
        return

    st.session_state.history.append({"role": "user", "content": transcript})

    with st.spinner("Thinking..."):
        reply = get_agent_response(st.session_state.history)

    st.session_state.history.append({"role": "assistant", "content": reply})

    with st.spinner("Generating voice..."):
        try:
            audio_reply = synthesize_speech(reply)
            if audio_reply:
                st.session_state.pending_audio = audio_reply
                st.session_state.nm_replay_audio = audio_reply
                st.session_state.tts_error = None
            else:
                st.session_state.tts_error = (
                    "Voice generation returned an empty response. "
                    "Text reply is available in the conversation."
                )
        except Exception as exc:  # noqa: BLE001
            st.session_state.tts_error = str(exc)

    st.session_state.nm_turn_count += 1


# ---------------------------------------------------------------------------
# HTML builders
# ---------------------------------------------------------------------------
def _build_chat_html() -> str:
    tc = st.session_state.nm_turn_count
    count_txt = (
        f"{tc} turn{'s' if tc != 1 else ''}" if tc else "No turns yet"
    )

    if st.session_state.history:
        msgs: list[str] = []
        for turn in st.session_state.history:
            role = turn["role"]
            if role == "user":
                msgs.append(
                    f'<div class="nm-msg nm-msg--u">'
                    f'<div class="nm-bbl nm-bbl--u">'
                    f'<span class="nm-rl nm-rl--u">You</span>'
                    f'{_safe(turn["content"])}'
                    f'</div></div>'
                )
            else:
                msgs.append(
                    f'<div class="nm-msg nm-msg--n">'
                    f'<div class="nm-bbl nm-bbl--n">'
                    f'<span class="nm-rl nm-rl--n">Nemetron</span>'
                    f'{_safe(turn["content"])}'
                    f'</div></div>'
                )
        body = f'<div class="nm-chat-scroll">{"".join(msgs)}</div>'
    else:
        body = """<div class="nm-empty">
            <div class="nm-empty-ttl">Your voice conversation will appear here.</div>
            <div class="nm-empty-list">
                <span class="nm-empty-item">Ask for the current time</span>
                <span class="nm-empty-item">Check the weather</span>
                <span class="nm-empty-item">Try a calculation</span>
            </div>
        </div>"""

    return f"""<div class="nm-chat">
        <div class="nm-chat-hdr">
            <span class="nm-chat-ttl">Conversation</span>
            <span class="nm-chat-count">{_safe(count_txt)}</span>
        </div>
        {body}
    </div>"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    _inject_css()
    _init_state()

    missing = config.missing_keys()
    if missing:
        keys = ", ".join(f"<code>{_safe(k)}</code>" for k in missing)
        st.markdown(
            f'<div class="nm-cfg-err"><h3>Configuration Required</h3>'
            f"<p>Missing: {keys}</p>"
            f'<p style="margin-top:0.5rem;">Add them to <code>.env</code> '
            f"(see <code>.env.example</code>).</p></div>",
            unsafe_allow_html=True,
        )
        st.stop()

    # header
    st.markdown(
        """<div class="nm-hdr">
            <div class="nm-hdr-brand">
                <span class="nm-hdr-mark">Nemetron</span>
                <span class="nm-hdr-tag">Voice AI Prototype</span>
            </div>
            <span class="nm-hdr-chip">
                <span class="nm-hdr-dot"></span> Systems ready
            </span>
        </div>""",
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([3, 2], gap="medium")

    # ── left: voice panel ──
    with left_col:
        st.markdown(
            """<div class="nm-hero">
                <div class="nm-state">Ready</div>
                <div class="nm-hint">Click the orb to record &middot; Click again to stop</div>
            </div>""",
            unsafe_allow_html=True,
        )

        # The audio_input button IS the N orb (CSS-styled)
        audio_value = st.audio_input(
            "Record your message",
            label_visibility="collapsed",
            key=f"nm_rec_{st.session_state.nm_rec_key}",
        )

        if audio_value is not None:
            audio_bytes = audio_value.getvalue()
            audio_hash = hashlib.sha256(audio_bytes).hexdigest()
            if audio_hash != st.session_state.last_audio_hash:
                st.session_state.last_audio_hash = audio_hash
                st.session_state.audio_to_process = audio_bytes
            
            # fully reset widget by changing its key
            st.session_state.nm_rec_key += 1
            st.rerun()

        if st.session_state.get("audio_to_process"):
            audio_bytes = st.session_state.audio_to_process
            st.session_state.audio_to_process = None
            _process_audio(audio_bytes)
            st.rerun()

        if st.session_state.nm_error:
            st.markdown(
                f'<div class="nm-err"><div class="nm-err-txt">'
                f'{_safe(st.session_state.nm_error)}'
                f'</div></div>',
                unsafe_allow_html=True,
            )
            st.session_state.nm_error = None

        # autoplay (invisible but audible)
        if st.session_state.pending_audio:
            with st.container(key="nm_autoplay"):
                st.audio(
                    st.session_state.pending_audio,
                    format="audio/mp3",
                    autoplay=True,
                )
            st.session_state.pending_audio = None
        elif st.session_state.tts_error:
            st.markdown(
                '<div class="nm-err"><div class="nm-err-txt">'
                "Voice unavailable. Text response is in the conversation."
                "</div></div>",
                unsafe_allow_html=True,
            )
            with st.expander("Technical details"):
                st.code(st.session_state.tts_error, language=None)
            st.session_state.tts_error = None

        # compact replay
        if st.session_state.nm_replay_audio:
            st.markdown(
                '<div class="nm-replay-lbl">Replay latest response</div>',
                unsafe_allow_html=True,
            )
            with st.container(key="nm_replay"):
                st.audio(st.session_state.nm_replay_audio, format="audio/mp3")

        st.markdown(
            """<div class="nm-privacy">
                Audio is processed by third-party AI APIs (Groq, ElevenLabs).
                No recordings are stored.
            </div>""",
            unsafe_allow_html=True,
        )

    # ── right: conversation ──
    with right_col:
        st.markdown(_build_chat_html(), unsafe_allow_html=True)

        if st.session_state.history:
            st.button(
                "Clear Session",
                key="nm_clear",
                on_click=_clear_session,
            )

    st.markdown(
        """<div class="nm-foot"><div class="nm-foot-txt">
            Built with Groq Whisper, Groq LLM &amp; ElevenLabs TTS.
            Prototype &mdash; uses third-party AI APIs.
        </div></div>""",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
