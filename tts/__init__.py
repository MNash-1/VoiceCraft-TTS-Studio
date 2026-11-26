"""Text-to-Speech Engine Suite."""

import sys

try:
    if sys.platform == "win32":
        from .sapi_engine import SapiEngine
    else:
        SapiEngine = None
except Exception:
    SapiEngine = None

from .gtts_engine import GttsEngine
from .edge_engine import EdgeEngine
from .audio_player import play_audio

__all__ = ["SapiEngine", "GttsEngine", "EdgeEngine", "play_audio"]
