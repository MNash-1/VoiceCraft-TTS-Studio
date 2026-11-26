"""Microsoft Edge Neural TTS Online Engine."""

import asyncio
import os
from typing import List, Dict, Any
import edge_tts


class EdgeEngine:
    """High-quality Neural TTS using Microsoft Edge TTS."""

    DEFAULT_VOICE = "en-US-ChristopherNeural"

    POPULAR_VOICES = {
        # YouTube Explainer & Documentary Voices (Male)
        "1": ("en-US-ChristopherNeural", "🎬 Christopher (US) - Documentary & Video Essay Narrator"),
        "2": ("en-US-GuyNeural", "🎬 Guy (US) - Deep Tech & Science Explainer"),
        "3": ("en-US-BrianNeural", "🎬 Brian (US) - Deep Business & Case Study Narrator"),
        "4": ("en-US-RogerNeural", "🎬 Roger (US) - Dramatic & Finance Storytelling"),
        "5": ("en-GB-RyanNeural", "🎬 Ryan (UK) - Classic BBC-Style History & Nature Narrator"),
        "6": ("en-GB-ThomasNeural", "🎬 Thomas (UK) - Deep, Authoritative British Voice"),
        
        # YouTube Explainer & Storytelling Voices (Female)
        "7": ("en-US-AriaNeural", "🌟 Aria (US) - Expressive & Dramatic Storyteller"),
        "8": ("en-US-AvaNeural", "🌟 Ava (US) - Modern, Crisp Video Essayist"),
        "9": ("en-US-JennyNeural", "🌟 Jenny (US) - Clear, Professional Guide & Tutorial"),
        "10": ("en-US-MichelleNeural", "🌟 Michelle (US) - Energetic Listicle & YouTube Host"),
        "11": ("en-GB-SoniaNeural", "🌟 Sonia (UK) - Elegant British Educational Presenter"),
        
        # Casual, Podcast & Energetic Explainer
        "12": ("en-US-EricNeural", "🎙️ Eric (US) - Warm Podcast Host & Casual Explainer"),
        "13": ("en-US-AndrewNeural", "🎙️ Andrew (US) - Natural Conversational Educator"),
        "14": ("en-US-SteffanNeural", "🎙️ Steffan (US) - Upbeat & Dynamic YouTube Host"),
        "15": ("en-AU-WilliamMultilingualNeural", "🌍 William (Australia) - Adventurous Wildlife/Geopolitics"),
        
        # Regional & Indian English / Hindi Explainer
        "16": ("en-IN-PrabhatNeural", "🇮🇳 Prabhat (India) - Professional Tech & Coding Tutorial"),
        "17": ("en-IN-NeerjaNeural", "🇮🇳 Neerja (India) - Standard Indian English Voice"),
        "18": ("en-IN-NeerjaExpressiveNeural", "🇮🇳 Neerja Expressive (India) - Expressive Indian English Educator"),
        "19": ("hi-IN-MadhurNeural", "🇮🇳 Madhur (Hindi) - Deep Hindi YouTube Explainer Male"),
        "20": ("hi-IN-SwaraNeural", "🇮🇳 Swara (Hindi) - Smooth Hindi YouTube Explainer Female"),

        # International & Multilingual Default Voices
        "21": ("es-ES-ElviraNeural", "🌐 Elvira (Spanish - Spain)"),
        "22": ("fr-FR-DeniseNeural", "🌐 Denise (French - France)"),
        "23": ("de-DE-KatjaNeural", "🌐 Katja (German - Germany)"),
        "24": ("it-IT-ElsaNeural", "🌐 Elsa (Italian - Italy)"),
        "25": ("pt-BR-FranciscaNeural", "🌐 Francisca (Portuguese - Brazil)"),
        "26": ("ja-JP-NanamiNeural", "🌐 Nanami (Japanese - Japan)")
    }

    def __init__(self, voice: str = DEFAULT_VOICE, rate: str = "+0%", pitch: str = "+0Hz"):
        """
        Initialize Edge Neural TTS engine.
        :param voice: Voice name (e.g. 'en-US-JennyNeural').
        :param rate: Speed offset (e.g. '+10%', '-20%', '+0%').
        :param pitch: Pitch offset (e.g. '+5Hz', '-10Hz', '+0Hz').
        """
        self.voice = voice
        self.rate = rate
        self.pitch = pitch

    async def _generate_async(self, text: str, output_path: str) -> str:
        abs_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(abs_path) or ".", exist_ok=True)
        communicate = edge_tts.Communicate(
            text=text,
            voice=self.voice,
            rate=self.rate,
            pitch=self.pitch
        )
        await communicate.save(abs_path)
        return abs_path

    def save_to_file(self, text: str, output_path: str) -> str:
        """
        Convert text to MP3 audio using natural neural voice.
        :param text: Text to convert.
        :param output_path: Destination path for .mp3 file.
        :return: Absolute path to the generated file.
        """
        if not output_path.lower().endswith(".mp3"):
            output_path += ".mp3"

        return asyncio.run(self._generate_async(text, output_path))

    @staticmethod
    def list_popular_voices() -> Dict[str, tuple]:
        return EdgeEngine.POPULAR_VOICES
