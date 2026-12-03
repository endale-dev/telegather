"""Stream Telegram messages to an Excel-compatible CSV file."""

import asyncio
import csv
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Optional, Union

from telethon import TelegramClient
from telethon.errors import (
    ChannelInvalidError,
    ChannelPrivateError,
    FloodWaitError,
    RPCError,
    SessionPasswordNeededError,
)


class TelegramScraperError(Exception):
    """A channel export could not be completed."""


async def scrape_channel_async(
    api_id: int,
    api_hash: str,
    channel: str,
    limit: Optional[int] = None,
    output_csv: Union[str, Path] = "msgs.csv",
    *,
    session: Union[str, Path] = "telegram_scraper_session",
) -> int:
    """Export newest messages first and return the number of rows written.

    The limit counts Telegram messages inspected, including those without text.
    An empty export or a failed request leaves the destination intact.
    """
    if type(api_id) is not int or api_id <= 0:
        raise TelegramScraperError("API ID must be a positive integer.")
    if not isinstance(api_hash, str) or not api_hash.strip():
        raise TelegramScraperError("API hash is required.")
    if not isinstance(channel, str) or not channel.strip():
        raise TelegramScraperError("Channel is required.")
    if limit is not None and (type(limit) is not int or limit <= 0):
        raise TelegramScraperError("Limit must be a positive integer or None.")

    temporary = None
    count = 0
    try:
        destination = Path(output_csv)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8-sig", newline="", dir=destination.parent,
            prefix=".telegather-", suffix=".tmp", delete=False,
        ) as stream:
            temporary = stream.name
            writer = csv.writer(stream)
            writer.writerow(("id", "date", "text"))
            client = TelegramClient(str(session), api_id, api_hash.strip())
            try:
                await client.start()
                if await client.is_bot():
                    raise TelegramScraperError(
                        "This session is signed in as a bot. Use --session with a new name "
                        "and sign in with your personal Telegram account."
                    )
                async for message in client.iter_messages(channel.strip(), limit=limit):
                    if message.message:
                        text = message.message.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
                        writer.writerow((message.id, message.date.isoformat(), text))
                        count += 1
            finally:
                await client.disconnect()

        if not count:
            raise TelegramScraperError(f"No text messages found in '{channel}' within the requested limit.")
        os.replace(temporary, destination)
        temporary = None
        return count
    except TelegramScraperError:
        raise
    except SessionPasswordNeededError as exc:
        raise TelegramScraperError("Sign in interactively with your two-step verification password.") from exc
    except ChannelPrivateError as exc:
        raise TelegramScraperError(f"Your account cannot access '{channel}'.") from exc
    except ChannelInvalidError as exc:
        raise TelegramScraperError(f"Invalid channel '{channel}'.") from exc
    except FloodWaitError as exc:
        raise TelegramScraperError(f"Telegram rate limit reached. Try again in {exc.seconds} seconds.") from exc
    except RPCError as exc:
        raise TelegramScraperError(f"Telegram request failed: {exc}") from exc
    except Exception as exc:
        raise TelegramScraperError(f"Could not export '{channel}' to '{output_csv}': {exc}") from exc
    finally:
        if temporary is not None and os.path.exists(temporary):
            os.unlink(temporary)


def scrape_channel(
    api_id: int,
    api_hash: str,
    channel: str,
    limit: Optional[int] = None,
    output_csv: Union[str, Path] = "msgs.csv",
    *,
    session: Union[str, Path] = "telegram_scraper_session",
) -> int:
    """Run an export synchronously. In an event loop, await scrape_channel_async."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        pass
    else:
        raise TelegramScraperError("An event loop is running. Use await scrape_channel_async(...).")

    return asyncio.run(scrape_channel_async(api_id, api_hash, channel, limit, output_csv, session=session))
