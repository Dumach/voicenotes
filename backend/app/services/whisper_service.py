# backend/app/services/whisper_service.py
import asyncio
from pathlib import Path

from app.core.config import get_settings
from app.core.logger import logger


class WhisperTranscriber:
    def __init__(
        self,
        model_size: str = "small",
        language: str = "hu",
    ):
        self.settings = get_settings()
        self.model_size = model_size
        self.language = language

    # def transcribe(self, audio_path: Path) -> str:
    # 	print(f"Transcribing: {audio_path}")
    # 	result = self.model.transcribe(str(audio_path), language=self.language)
    # 	text = result.get("text", "").strip()
    # 	return text

    # Transcribe from cli
    async def whisper_cli(
        self,
        audio_path: Path,
        output_dir: Path,
        task: str = "transcribe",
        output_format: str = "vtt",
        device: str = "cpu",
    ):
        """_summary_

        Args:
                file_path (str): _description_
                task (str, optional): _description_. Defaults to "transcribe".
                output_format (str, optional): _description_. Defaults to "vtt".
                device (str, optional): _description_. Defaults to "cpu".

        Returns:
                _type_: _description_
        """

        command: list[str] = [
            "whisper",
            "--model",
            self.model_size,
            "--language",
            self.language,
            "--task",
            task,
            "--output_format",
            output_format,
            "--output_dir",
            str(output_dir),
            "--device",
            device,
            str(audio_path),
        ]

        logger.debug(f"Command: {' '.join(command)}")

        process = await asyncio.create_subprocess_exec(
            *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await process.communicate()

        logger.debug(f"Whisper exites with code: {process.returncode}")
        if stdout:
            logger.debug("[STDOUT]", stdout.decode())
        if stderr:
            logger.error("[STDERR]", stderr.decode())

        return process.returncode, stdout.decode(), stderr.decode()
