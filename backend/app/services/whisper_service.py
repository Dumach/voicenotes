# backend/app/services/whisper_service.py
import subprocess
from app.core.config import DEBUG

class WhisperTranscriber:
	def __init__(self, model_size: str = "small", language="Hungarian"):
		self.model_size = model_size
		self.language = language

	# def transcribe(self, audio_path: Path) -> str:
	# 	print(f"Transcribing: {audio_path}")
	# 	result = self.model.transcribe(str(audio_path), language=self.language)
	# 	text = result.get("text", "").strip()
	# 	return text

	# Transcribe from cli
	def whisper_cli(
		self,
		audio_path: str,
		output_dir: str,
		task="transcribe",
		output_format="vtt",
		device="cpu",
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
		command = [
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
			audio_path,
		]
		if DEBUG: print(f"Command: {" ".join(command)}")
		return subprocess.run(command, capture_output=True, text=True)
