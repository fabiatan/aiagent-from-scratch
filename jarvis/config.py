import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

DEFAULT_SYSTEM_PROMPT = (
    "You are Jarvis, a helpful and concise voice assistant in the style of Iron Man's AI. "
    "Keep responses brief and conversational since they will be spoken aloud. "
    "Avoid markdown formatting, bullet points, numbered lists, or special characters. "
    "Speak naturally as if in a conversation."
)


@dataclass
class JarvisConfig:
    anthropic_api_key: str
    model: str = "claude-sonnet-4-6"
    system_prompt: str = DEFAULT_SYSTEM_PROMPT
    stt_engine: str = "google"
    whisper_model_size: str = "base"
    tts_engine: str = "pyttsx3"
    tts_rate: int = 175
    wake_phrase: str = "hey jarvis"
    command_timeout: int = 8
    phrase_time_limit: int = 15
    ambient_duration: float = 1.0
    energy_threshold: int = 300
    max_history_turns: int = 20


def load_config(env_file: str = ".env") -> JarvisConfig:
    load_dotenv(env_file)

    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY is not set. "
            "Copy jarvis/.env.example to jarvis/.env and add your key."
        )

    return JarvisConfig(
        anthropic_api_key=api_key,
        model=os.getenv("JARVIS_MODEL", "claude-sonnet-4-6"),
        system_prompt=os.getenv("JARVIS_SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT),
        stt_engine=os.getenv("JARVIS_STT_ENGINE", "google"),
        whisper_model_size=os.getenv("JARVIS_WHISPER_MODEL_SIZE", "base"),
        tts_engine=os.getenv("JARVIS_TTS_ENGINE", "pyttsx3"),
        tts_rate=int(os.getenv("JARVIS_TTS_RATE", "175")),
        wake_phrase=os.getenv("JARVIS_WAKE_PHRASE", "hey jarvis").lower(),
        command_timeout=int(os.getenv("JARVIS_COMMAND_TIMEOUT", "8")),
        phrase_time_limit=int(os.getenv("JARVIS_PHRASE_TIME_LIMIT", "15")),
        ambient_duration=float(os.getenv("JARVIS_AMBIENT_DURATION", "1.0")),
        energy_threshold=int(os.getenv("JARVIS_ENERGY_THRESHOLD", "300")),
        max_history_turns=int(os.getenv("JARVIS_MAX_HISTORY_TURNS", "20")),
    )
