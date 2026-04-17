import logging
import anthropic
from .config import JarvisConfig

logger = logging.getLogger(__name__)


class ConversationHistory:
    def __init__(self, max_turns: int = 20):
        self._messages: list[dict] = []
        self.max_turns = max_turns

    def add(self, role: str, content: str) -> None:
        self._messages.append({"role": role, "content": content})
        limit = self.max_turns * 2
        if len(self._messages) > limit:
            self._messages = self._messages[-limit:]

    def get_messages(self) -> list[dict]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()

    def __len__(self) -> int:
        return len(self._messages)


class ClaudeClient:
    def __init__(self, config: JarvisConfig):
        self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)
        self.model = config.model
        self.system_prompt = config.system_prompt
        self.history = ConversationHistory(max_turns=config.max_history_turns)

    def chat(self, user_message: str) -> str:
        self.history.add("user", user_message)
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=self.system_prompt,
                messages=self.history.get_messages(),
            )
            reply = response.content[0].text
            self.history.add("assistant", reply)
            return reply
        except anthropic.AuthenticationError:
            self.history.clear()
            raise
        except anthropic.RateLimitError as e:
            self.history._messages.pop()
            raise e
        except anthropic.APIConnectionError as e:
            self.history._messages.pop()
            raise e
        except anthropic.APIStatusError as e:
            self.history._messages.pop()
            raise e

    def reset_history(self) -> None:
        self.history.clear()
        logger.info("Conversation history cleared.")
