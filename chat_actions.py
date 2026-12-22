import asyncio
from datetime import datetime, timedelta, timezone
from io import BytesIO

import requests
from telethon.tl.functions.messages import SendReactionRequest
from telethon.tl.types import ReactionEmoji

from message_formatting import format_telegram_message


UZBEKISTAN_TIMEZONE = timezone(timedelta(hours=5))
MAX_BOT_DOWNLOAD_BYTES = 20 * 1024 * 1024
LAST_MESSAGE_HINTS = {"last", "latest", "oxirgi", "so'ngi", "so‘ngi", "oxirgi xabar", "so'ngi xabar"}


def download_telegram_file(file_id, bot_token):
    if not bot_token:
        return None, "TELEGRAM_BOT_TOKEN sozlanmagan."
    try:
        info_response = requests.get(
            f"https://api.telegram.org/bot{bot_token}/getFile",
            params={"file_id": file_id},
            timeout=15,
        )
        info = info_response.json()
        if not info.get("ok"):
            return None, info.get("description", "Fayl topilmadi.")

        file_path = info.get("result", {}).get("file_path")
        if not file_path:
            return None, "Telegram fayl yo'lini qaytarmadi."
        download_response = requests.get(
            f"https://api.telegram.org/file/bot{bot_token}/{file_path}",
            timeout=40,
        )
        if download_response.status_code != 200:
            return None, f"Faylni yuklab olishda xatolik: HTTP {download_response.status_code}"
        return download_response.content, None
    except requests.RequestException as error:
        return None, f"Telegram faylini yuklab olishda tarmoq xatoligi: {error}"
    except ValueError as error:
        return None, f"Telegram fayl javobi yaroqsiz: {error}"


def parse_scheduled_at(value, now=None):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Rejalash vaqti bo'sh bo'lmasligi kerak.")

    try:
        scheduled_at = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("Vaqt ISO formatida bo'lishi kerak: YYYY-MM-DD HH:MM.") from error

    if scheduled_at.tzinfo is None:
        scheduled_at = scheduled_at.replace(tzinfo=UZBEKISTAN_TIMEZONE)

    current_time = now or datetime.now(UZBEKISTAN_TIMEZONE)
    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=UZBEKISTAN_TIMEZONE)
    if scheduled_at <= current_time:
        raise ValueError("Rejalash vaqti kelajakda bo'lishi kerak.")
    return scheduled_at


def extract_media_attachment(message):
    photo_sizes = message.get("photo")
    if photo_sizes:
        photo = max(photo_sizes, key=lambda item: item.get("file_size", 0))
        return {
            "file_id": photo["file_id"],
            "file_name": "photo.jpg",
            "file_size": photo.get("file_size"),
            "force_document": False,
        }

    media_types = {
        "document": ("file.bin", True),
        "video": ("video.mp4", False),
        "animation": ("animation.mp4", False),
        "audio": ("audio.mp3", False),
        "voice": ("voice.ogg", False),
        "video_note": ("video_note.mp4", False),
    }
    for media_type, (default_name, force_document) in media_types.items():
        media = message.get(media_type)
        if media:
            return {
                "file_id": media["file_id"],
                "file_name": media.get("file_name") or default_name,
                "file_size": media.get("file_size"),
                "force_document": force_document,
            }
    return None


def matching_messages(messages, hint, outgoing=None):
    if not isinstance(hint, str):
        return []
    eligible = [
        message for message in messages
        if outgoing is None or bool(getattr(message, "out", False)) is outgoing
    ]
    if hint.strip().casefold() in LAST_MESSAGE_HINTS:
        return eligible[:1]

    needle = hint.strip().casefold()
    if not needle:
        return []
    matches = []
    for message in eligible:
        text = getattr(message, "raw_text", None) or getattr(message, "text", None) or ""
        if needle in text.casefold():
            matches.append(message)
            if len(matches) == 2:
                break
    return matches


async def edit_telegram_message(client, entity, message_id, text, formatting):
    try:
        formatted_text, entities = format_telegram_message(text, formatting)
        await client.edit_message(
            entity,
            message_id,
            formatted_text,
            parse_mode=None,
            formatting_entities=entities,
        )
        return True, "Xabar tahrirlandi."
    except Exception as error:
        print(f"[EDIT MESSAGE ERROR] {error}")
        return False, f"Xabarni tahrirlashda xatolik: {error}"


async def reply_to_telegram_message(client, entity, message_id, text, formatting):
    try:
        formatted_text, entities = format_telegram_message(text, formatting)
        await client.send_message(
            entity,
            formatted_text,
            reply_to=message_id,
            parse_mode=None,
            formatting_entities=entities,
        )
        return True, "Xabarga javob yuborildi."
    except Exception as error:
        print(f"[REPLY MESSAGE ERROR] {error}")
        return False, f"Javob yuborishda xatolik: {error}"


async def set_telegram_message_reaction(client, entity, message_id, emoji, remove=False):
    try:
        peer = await client.get_input_entity(entity)
        reaction = [] if remove else [ReactionEmoji(emoticon=emoji)]
        await client(SendReactionRequest(peer=peer, msg_id=message_id, reaction=reaction))
        return True, "Reaksiya olib tashlandi." if remove else f"{emoji} reaksiyasi qo'yildi."
    except Exception as error:
        print(f"[MESSAGE REACTION ERROR] {error}")
        return False, f"Reaksiya bilan amal bajarilmadi: {error}"


async def schedule_telegram_message(client, entity, text, formatting, scheduled_at):
    try:
        formatted_text, entities = format_telegram_message(text, formatting)
        await client.send_message(
            entity,
            formatted_text,
            schedule=parse_scheduled_at(scheduled_at),
            parse_mode=None,
            formatting_entities=entities,
        )
        return True, "Xabar rejalashtirildi."
    except Exception as error:
        print(f"[SCHEDULE MESSAGE ERROR] {error}")
        return False, f"Xabarni rejalashtirishda xatolik: {error}"


async def send_telegram_media(
    client,
    entity,
    file_id,
    file_name,
    file_size,
    force_document,
    caption,
    formatting,
    download_file,
    bot_token,
):
    if isinstance(file_size, int) and file_size > MAX_BOT_DOWNLOAD_BYTES:
        return False, "Bot API orqali yuborish uchun fayl 20 MB dan kichik bo'lishi kerak."

    file_bytes, error = await asyncio.to_thread(download_file, file_id, bot_token)
    if not file_bytes:
        return False, f"Faylni yuklab bo'lmadi: {error or 'noma’lum xatolik'}"
    if len(file_bytes) > MAX_BOT_DOWNLOAD_BYTES:
        return False, "Yuklangan fayl 20 MB limitdan katta."

    safe_name = file_name.replace("\\", "/").split("/")[-1].strip() or "file.bin"
    media_file = BytesIO(file_bytes)
    media_file.name = safe_name

    formatted_caption, entities = format_telegram_message(caption, formatting) if caption else (None, None)
    try:
        await client.send_file(
            entity,
            media_file,
            caption=formatted_caption,
            force_document=force_document,
            parse_mode=None,
            formatting_entities=entities,
        )
        return True, "Media yuborildi."
    except Exception as error:
        print(f"[SEND MEDIA ERROR] {error}")
        return False, f"Media yuborishda xatolik: {error}"
