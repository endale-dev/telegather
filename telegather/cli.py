"""Command-line interface for Telegather."""

import argparse
import os
import sys
from getpass import getpass

from . import __version__
from .scraper import TelegramScraperError, scrape_channel


def _number(raw, minimum):
    value = int(raw)
    if value < minimum:
        raise ValueError(f"Enter an integer of at least {minimum}.")
    return value


def _prompt_number(label, minimum, default=None):
    while True:
        raw = input(label).strip()
        if not raw and default is not None:
            return default
        try:
            return _number(raw, minimum)
        except ValueError:
            print(f"Enter a whole number of at least {minimum}.", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="telegather", description="Export text messages from a Telegram channel to CSV."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--api-id", type=int, default=os.getenv("TELEGRAM_API_ID"),
                        help="Telegram API ID (or set TELEGRAM_API_ID).")
    parser.add_argument("--api-hash", default=os.getenv("TELEGRAM_API_HASH"),
                        help="Telegram API hash (or set TELEGRAM_API_HASH).")
    parser.add_argument("--channel", help="Telegram channel username.")
    parser.add_argument("--limit", type=int, help="Messages to inspect (0 or omitted for all).")
    parser.add_argument("--output", help="Destination CSV file (default: msgs.csv).")
    parser.add_argument("--session", default="telegram_scraper_session",
                        help="Telethon session name or path (default: telegram_scraper_session).")
    argv = sys.argv[1:] if argv is None else argv
    args = parser.parse_args(argv)
    interactive = sys.stdin.isatty()

    try:
        if interactive:
            if args.api_id is None:
                args.api_id = _prompt_number("Telegram API ID: ", 1)
            if not args.api_hash:
                args.api_hash = getpass("Telegram API hash: ").strip()
            if not args.channel:
                args.channel = input("Channel username: ").strip()
            if not argv:
                args.limit = _prompt_number("Messages to inspect [all]: ", 0, default=0)
                args.output = input("Output CSV [msgs.csv]: ").strip()

        if args.api_id is None or not args.api_hash or not args.channel:
            parser.error("supply --api-id, --api-hash and --channel, or run in a terminal for prompts")
        if args.limit is not None and args.limit < 0:
            parser.error("--limit must be zero or a positive integer")
        output = args.output or "msgs.csv"
        count = scrape_channel(args.api_id, args.api_hash, args.channel, args.limit or None,
                               output, session=args.session)
    except KeyboardInterrupt:
        print("Export interrupted.", file=sys.stderr)
        return 130
    except (EOFError, TelegramScraperError) as exc:
        print(f"Export failed: {exc}", file=sys.stderr)
        return 1
    print(f"Saved {count} messages to {output}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
