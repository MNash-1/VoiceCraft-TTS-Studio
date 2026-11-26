"""Audio playback helper for Windows."""

import os
import subprocess
import sys


def play_audio(file_path: str, wait: bool = True) -> None:
    """
    Play an audio file (.wav or .mp3) on Windows.
    :param file_path: Path to the audio file.
    :param wait: Whether to block until playback is finished (for WAV files).
    """
    abs_path = os.path.abspath(file_path)
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"Audio file not found: {abs_path}")

    ext = os.path.splitext(abs_path)[1].lower()

    if ext == ".wav" and sys.platform == "win32":
        import winsound
        flags = winsound.SND_FILENAME
        if not wait:
            flags |= winsound.SND_ASYNC
        winsound.PlaySound(abs_path, flags)
    else:
        # Use Windows Media Player or PowerShell MediaPlayer
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            f"Add-Type -AssemblyName PresentationCore; "
            f"$player = New-Object System.Windows.Media.MediaPlayer; "
            f"$player.Open('{abs_path.replace(chr(92), '/')}'); "
            f"$player.Play(); "
            f"Start-Sleep -Seconds 1; "
            f"while ($player.NaturalDuration.HasTimeSpan -and $player.Position -lt $player.NaturalDuration.TimeSpan) {{ Start-Sleep -Milliseconds 250 }}"
        ]
        try:
            if wait:
                subprocess.run(cmd, check=False)
            else:
                subprocess.Popen(cmd)
        except Exception:
            # Fallback: launch default audio player
            os.startfile(abs_path)
