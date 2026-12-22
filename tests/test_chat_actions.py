import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

from telethon.tl.functions.messages import SendReactionRequest

from chat_actions import (
    MAX_BOT_DOWNLOAD_BYTES,
    UZBEKISTAN_TIMEZONE,
    download_telegram_file,
    edit_telegram_message,
    extract_media_attachment,
    matching_messages,
    parse_scheduled_at,
    reply_to_telegram_message,
    schedule_telegram_message,
    send_telegram_media,
    set_telegram_message_reaction,
)


class FakeMessage:
    def __init__(self, text, outgoing=False):
        self.raw_text = text
        self.out = outgoing


class FakeClient:
    def __init__(self):
        self.calls = []

    async def edit_message(self, *args, **kwargs):
        self.calls.append(("edit_message", args, kwargs))

    async def send_message(self, *args, **kwargs):
        self.calls.append(("send_message", args, kwargs))

    async def get_input_entity(self, entity):
        return entity

    async def __call__(self, request):
        self.calls.append(("request", request))

    async def send_file(self, *args, **kwargs):
        self.calls.append(("send_file", args, kwargs))


class ChatActionTests(unittest.IsolatedAsyncioTestCase):
    def test_schedule_time_defaults_to_uzbekistan_timezone(self):
        now = datetime(2026, 12, 22, 9, 0, tzinfo=UZBEKISTAN_TIMEZONE)
        result = parse_scheduled_at("2026-12-22 10:30", now)
        self.assertEqual(result.utcoffset(), timedelta(hours=5))
        self.assertEqual(result.hour, 10)

    def test_past_or_invalid_schedule_time_is_rejected(self):
        now = datetime(2026, 12, 22, 9, 0, tzinfo=UZBEKISTAN_TIMEZONE)
        with self.assertRaises(ValueError):
            parse_scheduled_at("2026-12-22 08:59", now)
        with self.assertRaises(ValueError):
            parse_scheduled_at("tomorrow morning", now)

    def test_photo_attachment_uses_largest_available_size(self):
        attachment = extract_media_attachment({
            "photo": [
                {"file_id": "small", "file_size": 50},
                {"file_id": "large", "file_size": 200},
            ]
        })
        self.assertEqual(attachment["file_id"], "large")
        self.assertFalse(attachment["force_document"])

    def test_document_attachment_preserves_document_mode(self):
        attachment = extract_media_attachment({
            "document": {"file_id": "doc-id", "file_name": "notes.pdf", "file_size": 500}
        })
        self.assertEqual(attachment["file_name"], "notes.pdf")
        self.assertTrue(attachment["force_document"])

    def test_download_telegram_file_uses_bot_api_file_path(self):
        info_response = Mock()
        info_response.json.return_value = {
            "ok": True,
            "result": {"file_path": "documents/file.pdf"},
        }
        download_response = Mock(status_code=200, content=b"file-content")
        with patch(
            "chat_actions.requests.get",
            side_effect=[info_response, download_response],
        ) as get:
            self.assertEqual(
                download_telegram_file("file-id", "fake-token"),
                (b"file-content", None),
            )

        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[0].kwargs["params"], {"file_id": "file-id"})

    def test_message_matching_handles_latest_and_ambiguous_fragments(self):
        latest = FakeMessage("newest")
        older = FakeMessage("same phrase one", outgoing=True)
        other = FakeMessage("same phrase two", outgoing=True)
        self.assertEqual(matching_messages([latest, older], "latest"), [latest])
        self.assertEqual(matching_messages([older, other], "same phrase", outgoing=True), [older, other])

    async def test_edit_reply_and_schedule_use_requested_targets(self):
        client = FakeClient()
        self.assertEqual(
            await edit_telegram_message(client, "peer", 12, "updated", "bold"),
            (True, "Xabar tahrirlandi."),
        )
        self.assertEqual(
            await reply_to_telegram_message(client, "peer", 13, "answer", "plain"),
            (True, "Xabarga javob yuborildi."),
        )
        future_time = (datetime.now(UZBEKISTAN_TIMEZONE) + timedelta(hours=1)).isoformat()
        self.assertEqual(
            await schedule_telegram_message(client, "peer", "later", "plain", future_time),
            (True, "Xabar rejalashtirildi."),
        )
        self.assertEqual(client.calls[0][0], "edit_message")
        self.assertEqual(client.calls[1][2]["reply_to"], 13)
        self.assertGreater(client.calls[2][2]["schedule"], datetime.now(UZBEKISTAN_TIMEZONE))

    async def test_reaction_uses_telegram_emoji_entity(self):
        client = FakeClient()
        self.assertEqual(
            await set_telegram_message_reaction(client, "peer", 9, "👍"),
            (True, "👍 reaksiyasi qo'yildi."),
        )
        self.assertIsInstance(client.calls[0][1], SendReactionRequest)

    async def test_media_is_downloaded_only_under_bot_api_size_limit(self):
        client = FakeClient()
        downloads = []

        def download_file(file_id, token):
            downloads.append((file_id, token))
            return b"payload", None

        self.assertEqual(
            await send_telegram_media(
                client, "peer", "file-id", "photo.jpg", 7, False, "caption", "plain",
                download_file, "token"
            ),
            (True, "Media yuborildi."),
        )
        self.assertEqual(downloads, [("file-id", "token")])
        self.assertEqual(client.calls[0][0], "send_file")
        self.assertEqual(client.calls[0][1][1].read(), b"payload")

        downloads.clear()
        result = await send_telegram_media(
            client, "peer", "large-id", "large.bin", MAX_BOT_DOWNLOAD_BYTES + 1, True,
            "", "plain", download_file, "token"
        )
        self.assertFalse(result[0])
        self.assertEqual(downloads, [])


if __name__ == "__main__":
    unittest.main()
