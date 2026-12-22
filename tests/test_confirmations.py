import unittest

from confirmations import (
    CONFIRMATION_TTL_SECONDS,
    attach_confirmation_token,
    is_confirmation_valid,
)


class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.action = {"type": "send_message"}
        self.keyboard = {
            "inline_keyboard": [[
                {"text": "Ha", "callback_data": "confirm_yes"},
                {"text": "Yo'q", "callback_data": "confirm_no"},
            ]]
        }

    def test_issued_token_matches_both_confirmation_choices(self):
        self.assertTrue(attach_confirmation_token(self.action, self.keyboard, now=100))
        yes, no = self.keyboard["inline_keyboard"][0]

        self.assertTrue(is_confirmation_valid(self.action, yes["callback_data"], now=101))
        self.assertTrue(is_confirmation_valid(self.action, no["callback_data"], now=101))

    def test_old_token_cannot_confirm_a_replacement_action(self):
        attach_confirmation_token(self.action, self.keyboard, now=100)
        old_yes = self.keyboard["inline_keyboard"][0][0]["callback_data"]
        replacement_keyboard = {
            "inline_keyboard": [[{"text": "Ha", "callback_data": "confirm_yes"}]]
        }
        attach_confirmation_token(self.action, replacement_keyboard, now=101)

        self.assertFalse(is_confirmation_valid(self.action, old_yes, now=102))

    def test_confirmation_expires_after_ten_minutes(self):
        attach_confirmation_token(self.action, self.keyboard, now=100)
        yes = self.keyboard["inline_keyboard"][0][0]["callback_data"]

        self.assertFalse(
            is_confirmation_valid(
                self.action,
                yes,
                now=101 + CONFIRMATION_TTL_SECONDS,
            )
        )

    def test_legacy_confirmation_callback_is_rejected(self):
        self.assertFalse(is_confirmation_valid(self.action, "confirm_yes", now=100))


if __name__ == "__main__":
    unittest.main()
