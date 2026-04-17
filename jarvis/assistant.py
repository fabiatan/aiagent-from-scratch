import logging
import sys
import anthropic

from .config import JarvisConfig
from .wake_word import WakeWordDetector
from .listener import CommandListener
from .stt import SpeechToText
from .llm import ClaudeClient
from .tts import TextToSpeech

logger = logging.getLogger(__name__)

_EXIT_PHRASES = {"goodbye", "exit", "quit", "shut down", "shutdown", "bye"}
_CLEAR_PHRASES = {"clear history", "reset conversation", "forget everything", "start over"}


class JarvisAssistant:
    def __init__(self, config: JarvisConfig):
        self.config = config
        self.wake_word_detector = WakeWordDetector(config)
        self.command_listener = CommandListener(config)
        self.stt = SpeechToText(config)
        self.llm = ClaudeClient(config)
        self.tts = TextToSpeech(config)
        self._running = False

    def run(self) -> None:
        self._running = True
        self.wake_word_detector.calibrate()
        self.tts.speak("Jarvis is online. Say hey Jarvis to start.")
        print("\n[Jarvis is ready — say 'hey Jarvis' to activate]\n")

        while self._running:
            try:
                self._loop_iteration()
            except KeyboardInterrupt:
                self._running = False
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}", exc_info=True)

        self.tts.speak("Goodbye.")
        print("[Jarvis offline]")

    def _loop_iteration(self) -> None:
        # Phase 1: wake word
        if not self.wake_word_detector.listen_for_wake_word():
            return

        # Phase 2: acknowledgement
        print("[Jarvis activated]")
        self.tts.speak("Yes?")

        # Phase 3: record command
        audio = self.command_listener.record_command()
        if audio is None:
            self.tts.speak("I didn't hear anything.")
            return

        # Phase 4: transcribe
        text = self.stt.transcribe(audio)
        if not text or not text.strip():
            self.tts.speak("Sorry, I didn't catch that.")
            return

        print(f"You: {text}")

        # Phase 5: special commands
        if self._handle_special_commands(text):
            return

        # Phase 6: send to Claude
        try:
            response = self.llm.chat(text)
        except anthropic.AuthenticationError:
            self.tts.speak("Authentication failed. Please check your Anthropic API key.")
            sys.exit(1)
        except anthropic.RateLimitError:
            self.tts.speak("I'm being rate limited. Please wait a moment and try again.")
            return
        except anthropic.APIConnectionError:
            self.tts.speak("I can't reach Claude right now. Please check your connection.")
            return
        except anthropic.APIStatusError as e:
            self.tts.speak(f"Claude returned an error. Please try again.")
            logger.error(f"APIStatusError: {e}")
            return

        # Phase 7: speak response
        print(f"Jarvis: {response}")
        self.tts.speak(response)

    def _handle_special_commands(self, text: str) -> bool:
        normalized = text.lower().strip()

        if any(phrase in normalized for phrase in _EXIT_PHRASES):
            self._running = False
            return True

        if any(phrase in normalized for phrase in _CLEAR_PHRASES):
            self.llm.reset_history()
            self.tts.speak("Conversation history cleared.")
            return True

        return False
