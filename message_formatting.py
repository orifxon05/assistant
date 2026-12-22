from telethon.tl import types


MESSAGE_ENTITIES = {
    "bold": types.MessageEntityBold,
    "italic": types.MessageEntityItalic,
    "underline": types.MessageEntityUnderline,
    "strikethrough": types.MessageEntityStrike,
    "spoiler": types.MessageEntitySpoiler,
    "code": types.MessageEntityCode,
}


def format_telegram_message(text, formatting="plain"):
    if not isinstance(formatting, str):
        raise ValueError("Message formatting must be a string.")
    if formatting == "plain":
        return text, None
    if formatting != "pre" and formatting not in MESSAGE_ENTITIES:
        raise ValueError(f"Unsupported message formatting: {formatting}")
    if not text:
        raise ValueError("Cannot format an empty Telegram message.")

    length = len(text.encode("utf-16-le")) // 2
    if formatting == "pre":
        entity = types.MessageEntityPre(offset=0, length=length, language="")
    else:
        entity = MESSAGE_ENTITIES[formatting](offset=0, length=length)
    return text, [entity]
