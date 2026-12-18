# backend/app/services/whisper_service.py
import asyncio
import os
import shutil
import sys
import sysconfig
from pathlib import Path

from app.core.config import get_settings
from app.core.logger import logger

# Only one transcription at a time: the GPU is the bottleneck, so concurrent
# uploads queue here instead of running in parallel and exhausting VRAM.
# The faster-whisper CLI runs as a subprocess, so VRAM is fully released
# between requests.
TRANSCRIBE_SEMAPHORE = asyncio.Semaphore(1)

# A hung faster-whisper process (GPU/driver hiccup) must not block the
# pipeline forever: the semaphore above serializes every request, so one
# stuck subprocess would queue all later uploads until the service is
# restarted. After this many seconds the process is killed.
TRANSCRIBE_TIMEOUT_SECONDS = 1800  # 30 minutes -> 6h long transcription


def _nvidia_lib_paths() -> list[str]:
    """Library directories of the pip-installed nvidia CUDA 12 wheels.

    ctranslate2 dlopens libcublas.so.12 (and cuDNN) at inference time, but
    the nvidia wheels install into site-packages/nvidia/*/lib, which is not
    on the dynamic linker's search path — and the system only ships CUDA 13.
    Adding these directories to LD_LIBRARY_PATH makes the CLI subprocess
    find the right CUDA 12 libraries regardless of shell configuration.
    """
    nvidia_root = Path(sysconfig.get_paths()["purelib"]) / "nvidia"
    if not nvidia_root.is_dir():
        return []
    return [str(pkg / "lib") for pkg in sorted(nvidia_root.iterdir()) if (pkg / "lib").is_dir()]


def _whisper_binary() -> str:
    """Locate the faster-whisper CLI binary.

    Prefers the one next to the current interpreter (i.e. inside the active
    venv) and falls back to whatever is on PATH.
    """
    candidate = Path(sys.executable).parent / "faster-whisper"
    if candidate.exists():
        return str(candidate)
    found = shutil.which("faster-whisper")
    if found:
        return found
    raise RuntimeError("faster-whisper binary not found; install it with 'uv sync' (faster-whisper-cli package)")


def _strip_timestamps(content: str) -> str:
    """Convert SRT-style subtitle content to plain text.

    The faster-whisper CLI always writes numbered blocks with
    ``start --> end`` timestamp lines, regardless of the requested output
    extension. When timestamps are disabled we drop the index and
    timestamp lines and keep only the transcribed text.

    A bare integer is only treated as a block index when the line below it
    is a timestamp line, so transcribed text that happens to be numeric
    (e.g. a segment reading "42") is preserved.
    """
    lines = content.splitlines()
    result = []
    i = 0
    total = len(lines)
    while i < total:
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        # block index line: a bare integer directly above a "start --> end" line
        if line.isdigit() and i + 1 < total and "-->" in lines[i + 1]:
            i += 2  # skip the index and its timestamp line together
            continue
        # timestamp line
        if "-->" in line:
            i += 1
            continue
        # transcribed text
        result.append(line)
        i += 1
    return "\n".join(result)


class WhisperTranscriber:
    def __init__(
        self,
        model_size: str = "small",
        language: str = "hu",
    ):
        self.settings = get_settings()
        self.model_size = model_size
        self.language = language

    # Transcribe from cli
    async def whisper_cli(
        self,
        audio_path: Path,
        output_dir: Path,
        with_timestamps: bool,
        task: str = "transcribe",
        output_format: str = "vtt",
        device: str | None = None,
    ):
        """Run the faster-whisper CLI on ``audio_path``.

        Args:
            audio_path: Input audio file to transcribe.
            output_dir: Directory the transcription is written to.
            with_timestamps: When False, the SRT-style output is stripped
                back to plain text (index and timestamp lines removed).
            task: "transcribe" or "translate".
            output_format: Output file extension ("txt" or "vtt"). Note the
                faster-whisper CLI always writes SRT-style content; the
                extension only names the file (legacy behaviour kept).
            device: Device the model is loaded on ("cpu", "cuda", ...).
                Defaults to the configured device.

        Returns:
            Tuple of (return code, stdout, stderr). If the CLI process runs
            longer than ``TRANSCRIBE_TIMEOUT_SECONDS``, it is killed and a
            non-zero return code with a timeout message is returned.
        """
        settings = self.settings
        device = device or settings.device
        output_file = output_dir / f"{audio_path.stem}.{output_format}"

        command: list[str] = [
            _whisper_binary(),
            str(audio_path),
            "--model_size_or_path",
            self.model_size,
            "--language",
            self.language,
            "--task",
            task,
            "-o",
            str(output_file),
            "--device",
            self.settings.device,
            "--device_index",
            self.settings.device_index,
            "--compute_type",
            self.settings.compute_type,
        ]

        logger.debug(f"Command: {' '.join(command)}")

        env = dict(os.environ)
        nvidia_paths = _nvidia_lib_paths()
        if nvidia_paths:
            existing = env.get("LD_LIBRARY_PATH")
            env["LD_LIBRARY_PATH"] = ":".join([*nvidia_paths, existing] if existing else nvidia_paths)

        async with TRANSCRIBE_SEMAPHORE:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )
            try:
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=TRANSCRIBE_TIMEOUT_SECONDS)
            except TimeoutError:
                logger.error(f"Whisper timed out after {TRANSCRIBE_TIMEOUT_SECONDS}s; killing the process")
                process.kill()
                await process.wait()  # reap the killed process
                return (
                    1,
                    "",
                    f"Transcription timed out after {TRANSCRIBE_TIMEOUT_SECONDS}s",
                )

        logger.debug(f"Whisper exited with code: {process.returncode}")
        if stdout:
            logger.debug(f"[STDOUT] {stdout.decode()}")
        if stderr:
            logger.error(f"[STDERR] {stderr.decode()}")

        # The CLI always writes SRT-style content; strip the timestamps
        # back down to plain text when the caller opted out of them.
        if process.returncode == 0 and not with_timestamps and output_file.exists():
            output_file.write_text(
                _strip_timestamps(output_file.read_text(encoding="utf-8")),
                encoding="utf-8",
            )

        return process.returncode, stdout.decode(), stderr.decode()
