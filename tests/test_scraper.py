import asyncio
import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from telegather.scraper import TelegramScraperError, scrape_channel, scrape_channel_async


class FakeClient:
    messages = []
    failure = None
    disconnected = False
    bot = False
    last_instance = None

    def __init__(self, session, api_id, api_hash):
        self.session = session
        FakeClient.last_instance = self

    async def start(self):
        pass

    async def disconnect(self):
        self.disconnected = True

    async def is_bot(self):
        return self.bot

    async def iter_messages(self, channel, limit):
        for message in self.messages[:limit]:
            if self.failure:
                raise self.failure
            yield message


class ScraperTests(unittest.TestCase):
    def setUp(self):
        FakeClient.messages = [
            SimpleNamespace(id=3, date=datetime(2025, 1, 1, tzinfo=timezone.utc), message="hello\nworld"),
            SimpleNamespace(id=2, date=datetime(2025, 1, 1, tzinfo=timezone.utc), message=None),
            SimpleNamespace(id=1, date=datetime(2025, 1, 1, tzinfo=timezone.utc), message="last"),
        ]
        FakeClient.failure = None
        FakeClient.disconnected = False
        FakeClient.bot = False
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.output = Path(self.directory.name) / "messages.csv"
        self.client_patch = patch("telegather.scraper.TelegramClient", FakeClient)
        self.client_patch.start()
        self.addCleanup(self.client_patch.stop)

    def test_streams_messages_and_counts_only_text_rows(self):
        count = scrape_channel(123, "hash", "channel", 2, self.output)
        self.assertEqual(count, 1)
        with self.output.open(encoding="utf-8-sig", newline="") as stream:
            self.assertEqual(list(csv.reader(stream)), [
                ["id", "date", "text"],
                ["3", "2025-01-01T00:00:00+00:00", "hello world"],
            ])
        self.assertTrue(FakeClient.last_instance.disconnected)

    def test_failure_keeps_existing_output(self):
        self.output.write_text("existing", encoding="utf-8")
        FakeClient.failure = RuntimeError("connection lost")
        with self.assertRaises(TelegramScraperError):
            scrape_channel(123, "hash", "channel", None, self.output)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "existing")
        self.assertEqual(list(self.output.parent.glob(".telegather-*.tmp")), [])
        self.assertTrue(FakeClient.last_instance.disconnected)

    def test_async_entry_point(self):
        count = asyncio.run(scrape_channel_async(123, "hash", "channel", None, self.output))
        self.assertEqual(count, 2)

    def test_bot_session_reports_how_to_sign_in_as_user(self):
        FakeClient.bot = True
        with self.assertRaisesRegex(TelegramScraperError, "signed in as a bot"):
            scrape_channel(123, "hash", "channel", 10, self.output)
        self.assertFalse(self.output.exists())
        self.assertTrue(FakeClient.last_instance.disconnected)

    def test_running_loop_guides_to_async_entry_point(self):
        async def call_sync():
            with self.assertRaisesRegex(TelegramScraperError, "scrape_channel_async"):
                scrape_channel(123, "hash", "channel", None, self.output)

        asyncio.run(call_sync())


if __name__ == "__main__":
    unittest.main()
