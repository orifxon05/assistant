import os
import unittest
from unittest.mock import Mock, patch

from ai_provider import API_URL, MODEL, call_ai


class CallAiTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    @patch("ai_provider.requests.post")
    def test_requires_openrouter_key_without_sending_request(self, post):
        result = call_ai([{"role": "user", "content": "salom"}])

        self.assertEqual(result["error"]["code"], "missing_api_key")
        post.assert_not_called()

    @patch.dict(
        os.environ,
        {"OPENROUTER_API_KEY": "test-key", "OPENROUTER_MODEL": "a-paid-model"},
    )
    @patch("ai_provider.requests.post")
    def test_uses_free_router_and_passes_tools(self, post):
        response = Mock()
        response.status_code = 200
        response.ok = True
        response.json.return_value = {"choices": [{"message": {"content": "Salom"}}]}
        post.return_value = response
        tools = [{"type": "function", "function": {"name": "get_weather"}}]

        result = call_ai([{"role": "user", "content": "salom"}], tools=tools)

        self.assertEqual(result["choices"][0]["message"]["content"], "Salom")
        post.assert_called_once()
        args, kwargs = post.call_args
        self.assertEqual(args[0], API_URL)
        self.assertEqual(kwargs["json"]["model"], MODEL)
        self.assertEqual(kwargs["json"]["model"], "openrouter/free")
        self.assertEqual(kwargs["json"]["tools"], tools)

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"})
    @patch("ai_provider.requests.post")
    def test_omits_tools_for_plain_chat_requests(self, post):
        response = Mock()
        response.status_code = 200
        response.ok = True
        response.json.return_value = {"choices": [{"message": {"content": "Salom"}}]}
        post.return_value = response

        call_ai([{"role": "user", "content": "salom"}], use_tools=False)

        self.assertNotIn("tools", post.call_args.kwargs["json"])

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"})
    @patch("ai_provider.time.sleep")
    @patch("ai_provider.requests.post")
    def test_retries_a_rate_limit_once(self, post, sleep):
        limited = Mock()
        limited.status_code = 429
        limited.headers = {"Retry-After": "0"}
        successful = Mock()
        successful.status_code = 200
        successful.ok = True
        successful.json.return_value = {"choices": [{"message": {"content": "Tayyor"}}]}
        post.side_effect = [limited, successful]

        result = call_ai([{"role": "user", "content": "sinov"}], use_tools=False)

        self.assertEqual(result["choices"][0]["message"]["content"], "Tayyor")
        self.assertEqual(post.call_count, 2)
        sleep.assert_called_once_with(0)


if __name__ == "__main__":
    unittest.main()
