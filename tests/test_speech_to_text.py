import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import speech_to_text


class SpeechToTextTests(unittest.TestCase):
    def test_converts_voice_to_wav_then_transcribes_full_uzbek_text(self):
        with tempfile.TemporaryDirectory() as directory:
            whisper_cli = Path(directory) / "whisper-cli"
            model = Path(directory) / "ggml-base.bin"
            whisper_cli.touch()
            model.touch()

            def run_whisper(command, **kwargs):
                if command[0] == "ffmpeg":
                    Path(command[-1]).write_bytes(b"wav-audio")
                    return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

                self.assertEqual(Path(command[command.index("-f") + 1]).suffix, ".wav")
                output_path = Path(command[command.index("-of") + 1])
                output_path.with_suffix(".txt").write_text(
                    "Profil rasmimni almashtir.", encoding="utf-8"
                )
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

            with (
                patch.object(speech_to_text, "WHISPER_CLI", whisper_cli),
                patch.object(speech_to_text, "WHISPER_MODEL", model),
                patch.object(speech_to_text.shutil, "which", return_value="ffmpeg"),
                patch.object(speech_to_text.subprocess, "run", side_effect=run_whisper) as run,
            ):
                transcript = speech_to_text.transcribe_voice_bytes(b"ogg-audio")

        self.assertEqual(transcript, "Profil rasmimni almashtir.")
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(commands[0][0], "ffmpeg")
        self.assertEqual(commands[0][commands[0].index("-ar") + 1], "16000")
        self.assertEqual(commands[1][commands[1].index("-l") + 1], "uz")
        self.assertEqual(commands[1][commands[1].index("-m") + 1], str(model))
        self.assertEqual(commands[1][commands[1].index("--prompt") + 1], speech_to_text.WHISPER_PROMPT)
        self.assertEqual(commands[1][commands[1].index("-bs") + 1], "5")

    def test_defaults_to_multilingual_small_model(self):
        self.assertEqual(speech_to_text.WHISPER_MODEL.name, "ggml-small.bin")
        self.assertEqual(speech_to_text.WHISPER_LANGUAGE, "uz")

    def test_reports_missing_local_whisper(self):
        with (
            patch.object(speech_to_text, "WHISPER_CLI", Path("missing-whisper-cli")),
            patch.object(speech_to_text, "WHISPER_MODEL", Path("missing-model")),
        ):
            with self.assertRaisesRegex(speech_to_text.SpeechTranscriptionError, "install_voice.sh"):
                speech_to_text.transcribe_voice_bytes(b"ogg-audio")

    def test_reports_missing_ffmpeg(self):
        with tempfile.TemporaryDirectory() as directory:
            whisper_cli = Path(directory) / "whisper-cli"
            model = Path(directory) / "ggml-base.bin"
            whisper_cli.touch()
            model.touch()

            with (
                patch.object(speech_to_text, "WHISPER_CLI", whisper_cli),
                patch.object(speech_to_text, "WHISPER_MODEL", model),
                patch.object(speech_to_text.shutil, "which", return_value=None),
            ):
                with self.assertRaisesRegex(speech_to_text.SpeechTranscriptionError, "pkg install ffmpeg"):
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
                patch.object(speech_to_text.shutil, "which", return_value="ffmpeg"),
                patch.object(
                    speech_to_text.subprocess,
                    "run",
                    side_effect=[
                        subprocess.CompletedProcess([], 0, stdout="", stderr=""),
                        subprocess.CompletedProcess([], 1, stdout="", stderr="bad audio"),
                    ],
                ),
            ):
                with self.assertRaisesRegex(speech_to_text.SpeechTranscriptionError, "bad audio"):
                    speech_to_text.transcribe_voice_bytes(b"ogg-audio")


if __name__ == "__main__":
    unittest.main()
