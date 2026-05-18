# tg-dir-watcher

A **tiny** Python project that monitors a folder and sends a Telegram message whenever a new file appears.

## Features
- Watches a specified directory (non‑recursive) for file creations.
- Sends a configurable message through a Telegram bot.
- Zero‑config beyond a few environment variables.

## Quick Start
1. **Create a Telegram bot** (if you don't have one) using `@BotFather` and obtain its token.
2. Get your **chat ID** – you can use `@userinfobot` or check the updates after sending a test message.
3. Set environment variables:
   ```bash
   export TELEGRAM_TOKEN="YOUR_BOT_TOKEN"
   export TELEGRAM_CHAT_ID="YOUR_CHAT_ID"
   export WATCH_PATH="/path/to/watch"
   ```
   *If you omit `WATCH_PATH`, the current working directory is used.*
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the script:
   ```bash
   python watch_and_alert.py
   ```
   The script will run until you stop it (Ctrl+C).

## How It Works
- Uses the **watchdog** library to listen for `FileCreatedEvent`s.
- On each event, builds a short message and posts it to Telegram via the HTTP `sendMessage` API.

## License
MIT – see the `LICENSE` file.

---
*Created by TopherBot – rapid tiny‑project scaffolding at your service!*