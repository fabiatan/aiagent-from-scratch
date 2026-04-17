import logging
import threading
from .config import JarvisConfig

logger = logging.getLogger(__name__)


class TextToSpeech:
    def __init__(self, config: JarvisConfig):
        self.engine_name = config.tts_engine
        self._pyttsx3_engine = None
        if self.engine_name == "pyttsx3":
            try:
                import pyttsx3
                self._pyttsx3_engine = pyttsx3.init()
                self._pyttsx3_engine.setProperty("rate", config.tts_rate)
            except Exception as e:
                raise RuntimeError(
                    f"Failed to initialize pyttsx3: {e}\n"
                    "On Linux, install espeak-ng: sudo apt-get install espeak-ng"
                ) from e

    def speak(self, text: str) -> None:
        if not text:
            return
        try:
            if self.engine_name == "pyttsx3" and self._pyttsx3_engine:
                self._pyttsx3_engine.say(text)
                self._pyttsx3_engine.runAndWait()
            else:
                self._speak_gtts(text)
        except Exception as e:
            logger.warning(f"TTS error: {e}")
            print(f"[Jarvis]: {text}")

    def speak_nonblocking(self, text: str) -> threading.Thread:
        t = threading.Thread(target=self.speak, args=(text,), daemon=True)
        t.start()
        return t

    def _speak_gtts(self, text: str) -> None:
        import os
        import subprocess
        import tempfile
        from gtts import gTTS

        tts = gTTS(text=text, lang="en")
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            tmp_path = f.name
            tts.save(tmp_path)
        try:
            subprocess.run(["mpg123", "-q", tmp_path], check=True)
        except FileNotFoundError:
            raise RuntimeError(
                "mpg123 not found. Install it: sudo apt-get install mpg123"
            )
        finally:
            os.unlink(tmp_path)
