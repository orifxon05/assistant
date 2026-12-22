import os
import time

import requests


API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openrouter/free"


def call_ai(messages, use_tools=True, temperature=0.7, tools=None):
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        return {
            "error": {
                "code": "missing_api_key",
                "message": "OPENROUTER_API_KEY .env faylida sozlanmagan.",
            }
        }

    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
    }
    if use_tools and tools:
        payload["tools"] = tools

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": "Jarvis AI Assistant",
    }

    for attempt in range(2):
        try:
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        except requests.exceptions.RequestException as exc:
            if attempt == 0:
                time.sleep(0.5)
                continue
            return {"error": {"code": "network_error", "message": str(exc)}}

        if response.status_code in (429, 500, 502, 503, 504) and attempt == 0:
            try:
                delay = min(max(float(response.headers.get("Retry-After", "0.5")), 0), 3)
            except ValueError:
                delay = 0.5
            time.sleep(delay)
            continue

        try:
            data = response.json()
        except ValueError:
            return {
                "error": {
                    "code": "invalid_response",
                    "message": f"OpenRouter yaroqsiz javob qaytardi (HTTP {response.status_code}).",
                }
            }

        if not isinstance(data, dict):
            return {
                "error": {
                    "code": "invalid_response",
                    "message": f"OpenRouter JSON object qaytarmadi (HTTP {response.status_code}).",
                }
            }

        if not response.ok and "error" not in data:
            data["error"] = {
                "code": response.status_code,
                "message": str(data)[:500],
            }
        return data

    return {"error": {"code": "request_failed", "message": "OpenRouter so'rovi bajarilmadi."}}
