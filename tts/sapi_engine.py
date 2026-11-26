"""Windows SAPI Offline Text-to-Speech Engine."""

import os
from typing import Optional


class SapiEngine:
    """Offline TTS using Microsoft Speech API (SAPI) on Windows."""

    def __init__(self, rate: int = 0, volume: int = 100):
        """
        Initialize SAPI engine.
        :param rate: Speed of speech (-10 to 10, default 0).
        :param volume: Volume of speech (0 to 100, default 100).
        """
        import win32com.client
        self.voice = win32com.client.Dispatch("SAPI.SpVoice")
        self.voice.Rate = max(-10, min(10, rate))
        self.voice.Volume = max(0, min(100, volume))

    def speak(self, text: str) -> None:
        """Speak the text directly through the default audio output."""
        self.voice.Speak(text)

    def save_to_file(self, text: str, output_path: str) -> str:
        """
        Save speech to a .wav audio file.
        :param text: Text to convert.
        :param output_path: Destination path for .wav file.
        :return: Absolute path to the generated file.
        """
        import win32com.client
        if not output_path.lower().endswith(".wav"):
            output_path += ".wav"

        abs_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(abs_path) or ".", exist_ok=True)

        # 3 is SSFMCreateForWrite in SpeechStreamFileMode
        stream = win32com.client.Dispatch("SAPI.SpFileStream")
        stream.Open(abs_path, 3)
        try:
            self.voice.AudioOutputStream = stream
            self.voice.Speak(text)
        finally:
            stream.Close()
            try:
                self.voice.AudioOutputStream = None
            except Exception:
                pass

        return abs_path
