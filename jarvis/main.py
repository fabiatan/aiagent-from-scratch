import argparse
import logging
import sys

from .config import load_config
from .assistant import JarvisAssistant


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Jarvis — Iron Man-style voice assistant powered by Claude"
    )
    parser.add_argument(
        "--env-file",
        default="jarvis/.env",
        help="Path to the .env file (default: jarvis/.env)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose debug logging",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    try:
        config = load_config(env_file=args.env_file)
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        assistant = JarvisAssistant(config)
    except RuntimeError as e:
        print(f"Initialization error: {e}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(
            f"Microphone error: {e}\n"
            "Make sure a microphone is connected and portaudio is installed:\n"
            "  sudo apt-get install portaudio19-dev",
            file=sys.stderr,
        )
        sys.exit(1)

    assistant.run()


if __name__ == "__main__":
    main()
