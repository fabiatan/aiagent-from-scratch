import logging
import speech_recognition as sr
from .config import JarvisConfig

logger = logging.getLogger(__name__)


class SpeechToText:
    def __init__(self, config: JarvisConfig):
        self.engine = config.stt_engine
        self.recognizer = sr.Recognizer()
        self._whisper_model = None
        if self.engine == "whisper":
            import whisper
            print(f"Loading Whisper '{config.whisper_model_size}' model (first run may download it)...")
            self._whisper_model = whisper.load_model(config.whisper_model_size)

    def transcribe(self, audio: sr.AudioData) -> str | None:
        """Transcribe AudioData to text. Returns None on failure."""
        try:
            if self.engine == "whisper" and self._whisper_model:
                return self._transcribe_whisper(audio)
            return self.recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            logger.debug("Could not understand audio.")
            return None
        except sr.RequestError as e:
            logger.warning(f"STT request error: {e}")
            return None
        except Exception as e:
            logger.warning(f"Unexpected STT error: {e}")
            return None

    def _transcribe_whisper(self, audio: sr.AudioData) -> str | None:
        import numpy as np
        wav_bytes = audio.get_wav_data()
        audio_np = np.frombuffer(wav_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        result = self._whisper_model.transcribe(audio_np)
        text = result.get("text", "").strip()
        return text if text else None
