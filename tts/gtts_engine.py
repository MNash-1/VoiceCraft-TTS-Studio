"""Google Text-to-Speech (gTTS) Online Engine."""

import os
from gtts import gTTS


class GttsEngine:
    """Online TTS using Google Translate Text-to-Speech."""

    def __init__(self, lang: str = "en", slow: bool = False, tld: str = "com"):
        """
        Initialize gTTS engine.
        :param lang: Language code (e.g. 'en', 'es', 'fr', 'de', 'hi').
        :param slow: Whether to speak slowly.
        :param tld: Top-level domain for regional accents (e.g. 'com', 'co.uk', 'ca', 'co.in').
        """
        self.lang = lang
        self.slow = slow
        self.tld = tld

    def save_to_file(self, text: str, output_path: str) -> str:
        """
        Convert text to MP3 audio file.
        :param text: Text to convert.
        :param output_path: Destination path for .mp3 file.
        :return: Absolute path to the generated file.
        """
        if not output_path.lower().endswith(".mp3"):
            output_path += ".mp3"

        abs_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(abs_path) or ".", exist_ok=True)

        tts = gTTS(text=text, lang=self.lang, slow=self.slow, tld=self.tld)
        tts.save(abs_path)
        return abs_path
