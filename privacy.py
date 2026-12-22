import re


PHONE_SHARE_TTL_SECONDS = 24 * 60 * 60

_PHONE_INFO = re.compile(
    r"\b(?:telefon\w*|tel\w*|raqam\w*|nomer\w*|nmr|phone|number|телефон\w*|номер\w*)\b",
    re.IGNORECASE,
)
_PERSONAL_INFO = re.compile(
    r"\b(?:telefon\w*|tel\w*|raqam\w*|nomer\w*|nmr|phone|number|"
    r"manzil\w*|adres\w*|address|uy(?:ing|ingiz|im|imiz|i)?|location|email|e-mail|"
    r"pasport\w*|passport|tug[’'`ʻʼ]?ilgan\w*|birth\w*|"
    r"телефон\w*|номер\w*|адрес\w*|где|паспорт\w*)\b",
    re.IGNORECASE,
)
_WHERE_QUESTION = re.compile(
    r"\bqayer(?:da|ga|dan)(?:san|siz|dilar)\b|"
    r"\b(?:sen|siz|u|egasi)\s+qayer(?:da|ga|dan)?\b|"
    r"\bqayer(?:da|ga|dan)?\s+(?:sen|siz|u|egasi)\b|"
    r"\bwhere\s+(?:are\s+you|is\s+(?:he|she|the owner))\b",
    re.IGNORECASE,
)
_REQUEST_CUE = re.compile(
    r"\b(?:ber\w*|ayt\w*|yoz\w*|yubor\w*|jo[’'`ʻʼ]?nat\w*|"
    r"tashla\w*|qanaqa\w*|qanday\w*|qaysi\w*|bormi|kerak|"
    r"send|give|share|what|where|дай|скинь|отправь)\b",
    re.IGNORECASE,
)


def is_phone_number_request(text):
    return bool(_PHONE_INFO.search(text) and (_REQUEST_CUE.search(text) or "?" in text or "؟" in text))


def is_personal_information_request(text, owner_name=None):
    has_request_cue = _REQUEST_CUE.search(text) or "?" in text or "؟" in text
    if not has_request_cue:
        return False
    if _PERSONAL_INFO.search(text) or _WHERE_QUESTION.search(text):
        return True
    return bool(
        owner_name
        and owner_name.casefold() in text.casefold()
        and re.search(r"\b(?:qayer\w*|where)\b", text, re.IGNORECASE)
    )


def phone_share_permission_status(status, sender_id, now, owner_id):
    permission = status.get("phone_share_once")
    if not isinstance(permission, dict):
        return False, False

    expires_at = permission.get("expires_at")
    if (
        not isinstance(expires_at, (int, float))
        or now >= expires_at
        or str(permission.get("owner_id")) != str(owner_id)
    ):
        status.pop("phone_share_once", None)
        return False, True

    return str(permission.get("user_id")) == str(sender_id), False
