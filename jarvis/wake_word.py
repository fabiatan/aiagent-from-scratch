import logging
import speech_recognition as sr
from .config import JarvisConfig

logger = logging.getLogger(__name__)


class WakeWordDetector:
    def __init__(self, config: JarvisConfig):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = config.energy_threshold
        self.microphone = sr.Microphone()
        self.wake_phrase = config.wake_phrase.lower()
        self.ambient_duration = config.ambient_duration
        self._stt_engine = config.stt_engine
        self._whisper_model = None
        if self._stt_engine == "whisper":
            import whisper as wh
            self._whisper_model = wh.load_model("base")

    def calibrate(self) -> None:
        print("Calibrating microphone for ambient noise...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=self.ambient_duration)
        print(f"Calibration done. Energy threshold: {self.recognizer.energy_threshold:.0f}")

    def listen_for_wake_word(self) -> bool:
        """Capture a short audio burst and return True if wake phrase is detected."""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=None, phrase_time_limit=3)
            text = self._transcribe(audio)
            if text and self.wake_phrase in text.lower():
                logger.debug(f"Wake phrase detected in: '{text}'")
                return True
        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            pass
        except sr.RequestError as e:
            logger.warning(f"STT request error during wake detection: {e}")
        except Exception as e:
            logger.warning(f"Unexpected error in wake detection: {e}")
        return False

    def _transcribe(self, audio: sr.AudioData) -> str | None:
        if self._stt_engine == "whisper" and self._whisper_model:
            import io
            import numpy as np
            wav_bytes = audio.get_wav_data()
            audio_np = np.frombuffer(wav_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            result = self._whisper_model.transcribe(audio_np)
            return result.get("text", "")
        return self.recognizer.recognize_google(audio)
