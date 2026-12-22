import secrets
import time


CONFIRMATION_TTL_SECONDS = 600


def attach_confirmation_token(action, keyboard, now=None):
    if not isinstance(action, dict) or not isinstance(keyboard, dict):
        return False

    buttons = [
        button
        for row in keyboard.get("inline_keyboard", [])
        for button in row
        if button.get("callback_data") in ("confirm_yes", "confirm_no")
    ]
    if not buttons:
        return False

    token = secrets.token_hex(8)
    action["confirmation_id"] = token
    action["confirmation_created_at"] = time.time() if now is None else now
    for button in buttons:
        button["callback_data"] = f"{button['callback_data']}:{token}"
    return True


def is_confirmation_valid(action, callback_data, now=None):
    if not isinstance(action, dict):
        return False

    prefix, separator, token = callback_data.partition(":")
    if not separator or prefix not in ("confirm_yes", "confirm_no"):
        return False
    if not secrets.compare_digest(token, str(action.get("confirmation_id", ""))):
        return False

    created_at = action.get("confirmation_created_at")
    if not isinstance(created_at, (int, float)):
        return False
    current_time = time.time() if now is None else now
    return 0 <= current_time - created_at <= CONFIRMATION_TTL_SECONDS
