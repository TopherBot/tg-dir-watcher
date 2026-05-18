import os
import sys
import time
import json
import logging
from pathlib import Path
from typing import Optional

import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Configure basic logging
logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# ---------- Configuration ----------
TELEGRAM_TOKEN: Optional[str] = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID: Optional[str] = os.getenv("TELEGRAM_CHAT_ID")
WATCH_PATH: str = os.getenv("WATCH_PATH", os.getcwd())

if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
    logger.error("Both TELEGRAM_TOKEN and TELEGRAM_CHAT_ID environment variables must be set.")
    sys.exit(1)

TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"


def send_telegram_message(text: str) -> None:
    """Send a plain‑text message to the configured Telegram chat.
    Raises an exception on failure so the caller can decide what to do.
    """
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
    }
    try:
        response = requests.post(TELEGRAM_API_URL, json=payload, timeout=10)
        response.raise_for_status()
        logger.debug("Telegram message sent: %s", text)
    except Exception as exc:
        logger.error("Failed to send Telegram message: %s", exc)
        raise


class NewFileHandler(FileSystemEventHandler):
    """Handler that reacts to file creation events."""

    def on_created(self, event: FileCreatedEvent):
        # We only care about files, not directories
        if event.is_directory:
            return
        file_path = Path(event.src_path)
        message = f"📁 <b>New file detected</b>:\n<b>{file_path.name}</b> in <code>{file_path.parent}</code>"
        logger.info(message.replace("<b>", "").replace("</b>", "").replace("<code>", "").replace("</code>", ""))
        try:
            send_telegram_message(message)
        except Exception:
            # Swallow to keep the watcher alive
            pass


def main() -> None:
    watch_dir = Path(WATCH_PATH).resolve()
    if not watch_dir.is_dir():
        logger.error("Watch path %s is not a directory", watch_dir)
        sys.exit(1)

    logger.info("Starting directory watcher on: %s", watch_dir)
    event_handler = NewFileHandler()
    observer = Observer()
    observer.schedule(event_handler, str(watch_dir), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping watcher…")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
