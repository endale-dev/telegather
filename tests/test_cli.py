import unittest
from io import StringIO
from unittest.mock import patch

from telegather.cli import main


class CliTests(unittest.TestCase):
    def test_flags_run_without_prompts_or_exposing_hash(self):
        output = StringIO()
        with patch("telegather.cli.scrape_channel", return_value=2) as scrape:
            with patch("sys.stdin.isatty", return_value=True):
                with patch("builtins.input", side_effect=AssertionError("unexpected prompt")):
                    with patch("sys.stdout", output):
                        result = main([
                            "--api-id", "123", "--api-hash", "secret",
                            "--channel", "example", "--limit", "0",
                        ])
        self.assertEqual(result, 0)
        self.assertEqual(scrape.call_args.args, (123, "secret", "example", None, "msgs.csv"))
        self.assertNotIn("secret", output.getvalue())


if __name__ == "__main__":
    unittest.main()
