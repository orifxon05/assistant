import os
import subprocess
import tempfile
from pathlib import Path


WHISPER_ROOT = Path.home() / ".local" / "share" / "jarvis" / "whisper.cpp"
WHISPER_CLI = Path(os.getenv("WHISPER_CLI_PATH", WHISPER_ROOT / "build" / "bin" / "whisper-cli"))
WHISPER_MODEL = Path(os.getenv("WHISPER_MODEL_PATH", WHISPER_ROOT / "models" / "ggml-base.bin"))
WHISPER_LANGUAGE = os.getenv("WHISPER_LANGUAGE", "uz")
TRANSCRIPTION_TIMEOUT_SECONDS = 300


class SpeechTranscriptionError(Exception):
    pass


def transcribe_voice_bytes(audio_bytes):
    if not audio_bytes:
        raise SpeechTranscriptionError("Ovozli xabar bo'sh.")
    if not WHISPER_CLI.is_file() or not WHISPER_MODEL.is_file():
        raise SpeechTranscriptionError(
            "Mahalliy Whisper o'rnatilmagan. Loyiha papkasida `bash install_voice.sh` ni bir marta ishga tushiring."
        )

    try:
        with tempfile.TemporaryDirectory(prefix="jarvis-voice-") as temporary_directory:
            temporary_path = Path(temporary_directory)
            audio_path = temporary_path / "voice.ogg"
            output_path = temporary_path / "transcript"
            audio_path.write_bytes(audio_bytes)

            result = subprocess.run(
                [
                    str(WHISPER_CLI),
                    "-m",
                    str(WHISPER_MODEL),
                    "-f",
                    str(audio_path),
                    "-l",
                    WHISPER_LANGUAGE,
                    "-otxt",
                    "-of",
                    str(output_path),
                    "-nt",
                    "-np",
                ],
                capture_output=True,
                text=True,
                timeout=TRANSCRIPTION_TIMEOUT_SECONDS,
                check=False,
            )
            if result.returncode:
                detail = result.stderr.strip()[-500:]
                raise SpeechTranscriptionError(
                    f"Whisper ovozni matnga aylantira olmadi: {detail or 'nomaʼlum xatolik'}"
                )

            transcript_file = output_path.with_suffix(".txt")
            if not transcript_file.is_file():
                raise SpeechTranscriptionError("Whisper transkripsiya faylini yaratmadi.")

            transcript = transcript_file.read_text(encoding="utf-8").strip()
            if not transcript:
                raise SpeechTranscriptionError("Ovozdan tushunarli nutq aniqlanmadi.")
            return transcript
    except subprocess.TimeoutExpired as error:
        raise SpeechTranscriptionError("Ovozni tanish 5 daqiqada tugamadi.") from error
    except OSError as error:
        raise SpeechTranscriptionError(f"Ovoz faylini qayta ishlashda xatolik: {error}") from error
