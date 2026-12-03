# Telegather

Export text messages from a Telegram channel to CSV. Messages are exported newest first, with `id,date,text` columns and line breaks in message text replaced by spaces.

## Install

```text
pip install --upgrade telegather
```

Get an API ID and API hash from [my.telegram.org](https://my.telegram.org/). Then run `telegather` in a terminal. Enter the API ID, API hash, channel username, message limit, and output filename when prompted. The API hash input is hidden.

On the first run with a new session, Telethon asks for your personal Telegram phone number and a login code. If your account has two-step verification, it also asks for your password. Later runs reuse that login.

You can supply options instead of using prompts. For example:

```text
telegather --channel telegram --limit 10 --output output.csv
```

The CLI will still prompt for a missing API ID or API hash. You can also set `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` in the environment. Pass `--session NAME` to choose a session name.

`--limit` counts messages inspected. Messages without text are skipped. Omit it or pass `0` to inspect the full channel history. The default output file is `msgs.csv`. The destination file is replaced only after an export succeeds.

## Bot session error

If you see `The API access for bot users is restricted` or `This session is signed in as a bot`, the saved session belongs to a bot. Telegather cannot export channel history with a bot login. Entering your API ID and hash again will keep using the saved bot session.

Start a separate session with your personal Telegram account:

```text
telegather --session personal_session --channel telegram --limit 10 --output output.csv
```

Enter your API ID and API hash when prompted, then sign in with your personal phone number and Telegram login code. The API hash from `my.telegram.org` is different from a bot token. You do not need to remove the old bot session.

Session files are saved in the directory where you run the command. The default is `telegram_scraper_session.session`. The example above creates `personal_session.session` in that directory. Keep session files private because they contain login data.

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

Both functions return the number of CSV rows written and raise `TelegramScraperError` for export failures. For a separate Python session, pass `session="personal_session"` to either function.

## Development

```text
python -m pip install -e .
python -m unittest discover -s tests
python -m build
python -m twine check dist/*
```

The license text is in [LICENSE](LICENSE).
