import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import speech_to_text


class SpeechToTextTests(unittest.TestCase):
    def test_transcribes_audio_with_uzbek_model_and_returns_full_text(self):
        with tempfile.TemporaryDirectory() as directory:
            whisper_cli = Path(directory) / "whisper-cli"
            model = Path(directory) / "ggml-base.bin"
            whisper_cli.touch()
            model.touch()

            def run_whisper(command, **kwargs):
                output_path = Path(command[command.index("-of") + 1])
                output_path.with_suffix(".txt").write_text(
                    "Profil rasmimni almashtir.", encoding="utf-8"
                )
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

            with (
                patch.object(speech_to_text, "WHISPER_CLI", whisper_cli),
                patch.object(speech_to_text, "WHISPER_MODEL", model),
                patch.object(speech_to_text.subprocess, "run", side_effect=run_whisper) as run,
            ):
                transcript = speech_to_text.transcribe_voice_bytes(b"ogg-audio")

        self.assertEqual(transcript, "Profil rasmimni almashtir.")
        command = run.call_args.args[0]
        self.assertEqual(command[command.index("-l") + 1], "uz")
        self.assertEqual(command[command.index("-m") + 1], str(model))

    def test_reports_missing_local_whisper(self):
        with (
            patch.object(speech_to_text, "WHISPER_CLI", Path("missing-whisper-cli")),
            patch.object(speech_to_text, "WHISPER_MODEL", Path("missing-model")),
        ):
            with self.assertRaisesRegex(speech_to_text.SpeechTranscriptionError, "install_voice.sh"):
                speech_to_text.transcribe_voice_bytes(b"ogg-audio")

    def test_rejects_empty_audio(self):
        with self.assertRaisesRegex(speech_to_text.SpeechTranscriptionError, "bo'sh"):
            speech_to_text.transcribe_voice_bytes(b"")

    def test_reports_whisper_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            whisper_cli = Path(directory) / "whisper-cli"
            model = Path(directory) / "ggml-base.bin"
            whisper_cli.touch()
            model.touch()

            with (
                patch.object(speech_to_text, "WHISPER_CLI", whisper_cli),
                patch.object(speech_to_text, "WHISPER_MODEL", model),
                patch.object(
                    speech_to_text.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess([], 1, stdout="", stderr="bad audio"),
                ),
            ):
                with self.assertRaisesRegex(speech_to_text.SpeechTranscriptionError, "bad audio"):
                    speech_to_text.transcribe_voice_bytes(b"ogg-audio")


if __name__ == "__main__":
    unittest.main()
