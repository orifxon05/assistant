import unittest

from telethon.tl import types

from message_formatting import format_telegram_message


class MessageFormattingTests(unittest.TestCase):
    def test_plain_text_is_unchanged_without_parse_mode(self):
        self.assertEqual(format_telegram_message("Salom"), ("Salom", None))

    def test_requested_style_creates_telegram_entity_for_full_text(self):
        text, entities = format_telegram_message("A < B & C", "bold")
        self.assertEqual(text, "A < B & C")
        self.assertEqual(len(entities), 1)
        self.assertIsInstance(entities[0], types.MessageEntityBold)
        self.assertEqual((entities[0].offset, entities[0].length), (0, len(text)))

    def test_pre_style_counts_emoji_as_utf16_units(self):
        text, entities = format_telegram_message("Hi 🌤", "pre")
        self.assertEqual(entities[0].length, len(text.encode("utf-16-le")) // 2)
        self.assertEqual(entities[0].language, "")

    def test_spoiler_uses_telegram_spoiler_entity(self):
        _, entities = format_telegram_message("secret", "spoiler")
        self.assertIsInstance(entities[0], types.MessageEntitySpoiler)

    def test_unknown_style_is_rejected(self):
        with self.assertRaises(ValueError):
            format_telegram_message("Salom", "comic")


if __name__ == "__main__":
    unittest.main()
