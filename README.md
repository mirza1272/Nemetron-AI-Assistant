# Nemetron Voice

A push-to-talk voice AI prototype built with Streamlit.

Nemetron Voice allows users to record a spoken message, convert it into text, generate an intelligent response, and hear the answer in a natural AI voice.

This project demonstrates a complete voice-agent pipeline using speech-to-text, LLM reasoning with tool calling, and text-to-speech.

> Nemetron Voice is a prototype and not a continuous real-time streaming voice system.

---

## Author

**Haseeb ur Rahman**

Computer Science Student  
AI and Voice Agent Developer

---

## Features

- Browser-based microphone recording
- Speech-to-text using Groq Whisper
- AI responses using a Groq LLM
- Tool calling support
- Natural text-to-speech using ElevenLabs
- Automatic voice playback
- Replay option for the latest response
- Conversation history during the active session
- Scrollable conversation panel
- Clear session functionality
- Duplicate audio-processing protection
- Text fallback when voice generation fails
- Responsive Streamlit interface
- Dark futuristic Nemetron design

---

## How It Works

```text
User records a voice message
        ↓
Groq Whisper converts audio into text
        ↓
Groq LLM understands the request
        ↓
The agent calls a tool when needed
        ↓
ElevenLabs converts the reply into speech
        ↓
The response appears in chat and plays automatically
```

---

## Architecture

```text
Browser Microphone
        │
        ▼
      asr.py
        │
        │  Groq Whisper
        ▼
Speech Transcription
        │
        ▼
  llm_agent.py
        │
        │  Groq LLM
        │
        ├── Current time tool
        ├── Weather tool
        └── Calculator tool
        │
        ▼
Text Response
        │
        ▼
      tts.py
        │
        │  ElevenLabs TTS
        ▼
Generated MP3 Voice
        │
        ▼
      app.py
        │
        ├── Displays the conversation
        └── Plays the spoken response
```

---

## Technology Stack

| Part | Technology |
|---|---|
| User Interface | Streamlit |
| Programming Language | Python |
| Speech-to-Text | Groq Whisper |
| AI Model | Groq LLM |
| Tool Calling | Groq Function Calling |
| Text-to-Speech | ElevenLabs |
| Weather Data | Open-Meteo |
| Environment Variables | python-dotenv |

---

## Project Structure

```text
nemetron-voice/
├── app.py
├── asr.py
├── config.py
├── llm_agent.py
├── tools.py
├── tts.py
├── requirements.txt
├── .env.example
├── README.md
└── logo.png
```

---

## File Overview

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface, session state, audio processing and conversation display |
| `asr.py` | Sends recorded audio to Groq Whisper and returns transcription |
| `llm_agent.py` | Generates AI responses and handles tool calling |
| `tts.py` | Converts the AI response into MP3 speech using ElevenLabs |
| `tools.py` | Contains the time, weather and calculator tools |
| `config.py` | Loads API keys and model settings from environment variables |
| `requirements.txt` | Lists the required Python packages |
| `.env.example` | Shows the required environment variable names |
| `logo.png` | Nemetron logo used in the interface |

---

## Supported Tools

### Current Date and Time

Returns the current local date and time.

Example:

```text
What time is it?
```

### Weather

Gets the current weather for a city using Open-Meteo.

Example:

```text
What is the weather in Lahore?
```

### Calculator

Solves basic arithmetic expressions.

Example:

```text
Calculate 48 multiplied by 19.
```

---

## Installation

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_REPOSITORY_FOLDER
```

### 2. Create a Virtual Environment

On Linux or macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Configuration

Create a `.env` file in the project root.

Add only these three values:

```env
GROQ_API_KEY=your_groq_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
ELEVENLABS_VOICE_ID=your_elevenlabs_voice_id
```

Do not upload the real `.env` file to GitHub.

---

## API Keys

### Groq API Key

The Groq API key is used for:

- speech-to-text
- LLM responses
- tool calling

Create an API key from the Groq Console.

### ElevenLabs API Key

The ElevenLabs API key is used for text-to-speech.

Create the key from the ElevenLabs developer settings.

### ElevenLabs Voice ID

The Voice ID decides which ElevenLabs voice Nemetron uses.

Use a voice that is available for your ElevenLabs account and API plan.

---

## Run the Application

Start the Streamlit app:

```bash
streamlit run app.py
```

Streamlit will provide a local URL similar to:

```text
http://localhost:8501
```

Open the URL in your browser and allow microphone access.

---

## How to Use

1. Open Nemetron Voice.
2. Press the microphone recorder.
3. Speak your message.
4. Stop the recording.
5. Wait while Nemetron transcribes the audio.
6. The AI generates a response.
7. ElevenLabs converts the response into speech.
8. The answer appears in the conversation panel.
9. The generated voice plays automatically.
10. Use the replay player to listen again.
11. Press **Clear Session** to remove the current conversation.

---

## Processing Flow

```text
Ready
  ↓
Listening
  ↓
Transcribing
  ↓
Thinking
  ↓
Generating Voice
  ↓
Speaking
  ↓
Ready
```

---

## Error Handling

The application handles common problems such as:

- empty audio recording
- unclear speech
- invalid Groq API key
- invalid ElevenLabs API key
- unavailable ElevenLabs voice
- API rate limits
- voice generation failure
- network timeout

If ElevenLabs voice generation fails, the text response remains visible.

---

## Deployment

### Streamlit Community Cloud

1. Push the project to GitHub.
2. Open Streamlit Community Cloud.
3. Connect the GitHub repository.
4. Select `app.py` as the main application file.
5. Add the required secrets.
6. Deploy the application.

Add these values inside Streamlit Secrets:

```toml
GROQ_API_KEY = "your_groq_api_key"
ELEVENLABS_API_KEY = "your_elevenlabs_api_key"
ELEVENLABS_VOICE_ID = "your_elevenlabs_voice_id"
```

### Other Hosting Platforms

The project can also run on platforms that support long-running Python applications, including:

- Render
- Railway
- Fly.io
- virtual private servers
- cloud virtual machines

---

## Limitations

- The application uses push-to-talk interaction.
- It is not continuous real-time audio streaming.
- The user cannot interrupt Nemetron while response audio is playing.
- Each conversation turn uses separate ASR, LLM and TTS requests.
- Response speed depends on internet connection and API latency.
- Browser microphone permission is required.
- Free API plans may have usage limits.
- Conversation history exists only during the active Streamlit session.
- The project does not currently include user authentication.
- The project does not store conversations in a database.

---

## Future Improvements

Possible future improvements include:

- continuous real-time voice streaming
- automatic voice activity detection
- interruption support
- multiple voice options
- user authentication
- persistent conversation storage
- multilingual voice support
- Azure Speech fallback
- Nemetron web-platform integration
- response latency tracking
- conversation export

---

## Design Notes

The Nemetron Voice interface was designed specifically for this project.

The layout, dark colour palette, green accents, animated logo area, conversation panel and processing states were created for the Nemetron identity.

The project uses common voice-assistant design patterns, but the interface and implementation were developed specifically for this prototype.

---

## Disclaimer

This project uses third-party AI APIs.

Audio, transcription and response data may be processed by Groq and ElevenLabs according to their respective policies.

Do not use this prototype for sensitive, confidential or private conversations.

---

## Author

**Haseeb ur Rahman**