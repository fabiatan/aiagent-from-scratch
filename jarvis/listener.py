import logging
import speech_recognition as sr
from .config import JarvisConfig

logger = logging.getLogger(__name__)


class CommandListener:
    def __init__(self, config: JarvisConfig):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = config.energy_threshold
        self.microphone = sr.Microphone()
        self.timeout = config.command_timeout
        self.phrase_time_limit = config.phrase_time_limit

    def record_command(self) -> sr.AudioData | None:
        """Record audio after wake word. Returns AudioData or None on timeout."""
        print("Listening...")
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )
            return audio
        except sr.WaitTimeoutError:
            logger.debug("Command timeout — no speech detected.")
            return None
        except Exception as e:
            logger.warning(f"Error recording command: {e}")
            return None
