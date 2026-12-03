# Telegather

Export text messages from a Telegram channel to CSV. Telegather uses [Telethon](https://docs.telethon.dev/) and keeps the same `id,date,text` columns as earlier releases. Messages are exported newest first, with line breaks in message text replaced by spaces.

## Install

```bash
pip install telegather
```

Get an API ID and API hash from [my.telegram.org](https://my.telegram.org/), then run:

```bash
telegather --api-id 123456 --api-hash YOUR_API_HASH --channel example --limit 50 --output messages.csv
```

Run `telegather` in a terminal to enter the details through prompts. The API hash prompt hides your input. You can also set `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` in the environment. Telegram may ask you to sign in on the first run. The session is saved as `telegram_scraper_session.session` by default. Use `--session PATH` to choose another location.

If a saved session was signed in with a bot token, use a new session name and sign in with your personal Telegram account. Bot accounts cannot fetch channel history with this exporter. For example, run `telegather --session personal_session --limit 10 --output output.csv`, then enter your API ID, API hash, channel, phone number, and Telegram login code when prompted. Your API hash and bot token are different credentials.

`--limit` counts messages inspected. Messages without text are skipped. Omit it or pass `0` to inspect the full channel history. The default output file is `msgs.csv`. The destination file is replaced only after an export succeeds.

## Use from Python

```python
from telegather import scrape_channel

count = scrape_channel(123456, "YOUR_API_HASH", "example", limit=50, output_csv="messages.csv")
```

In an async program:

```python
from telegather import scrape_channel_async

count = await scrape_channel_async(123456, "YOUR_API_HASH", "example", limit=50)
```

Both functions return the number of CSV rows written and raise `TelegramScraperError` for export failures.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests
python -m build
python -m twine check dist/*
```

The license text is in [LICENSE](LICENSE).
