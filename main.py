"""Main entry point for the Text-to-Speech CLI application."""

import os
import sys
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm

from tts.sapi_engine import SapiEngine
from tts.gtts_engine import GttsEngine
from tts.edge_engine import EdgeEngine
from tts.audio_player import play_audio

console = Console()


def print_banner():
    banner = """[bold cyan]╔══════════════════════════════════════════════╗
║        🎙️  Python Text-to-Speech Suite        ║
╚══════════════════════════════════════════════╝[/bold cyan]"""
    console.print(banner)


def run_interactive():
    print_banner()

    while True:
        console.print("\n[bold yellow]Main Menu:[/bold yellow]")
        console.print("  [bold green]1.[/bold green] ⚡ Quick Speak (Offline Windows Voice)")
        console.print("  [bold green]2.[/bold green] 🌟 Realistic Neural TTS to MP3 (Microsoft Edge TTS)")
        console.print("  [bold green]3.[/bold green] 🌐 Google TTS to MP3 (gTTS)")
        console.print("  [bold green]4.[/bold green] 📄 Convert a Text File (.txt) to Audio")
        console.print("  [bold green]5.[/bold green] 🗣️  Browse Available Neural Voices")
        console.print("  [bold red]0.[/bold red] 🚪 Exit")

        choice = Prompt.ask("\n[cyan]Select an option[/cyan]", choices=["0", "1", "2", "3", "4", "5"], default="2")

        if choice == "0":
            console.print("[green]Goodbye![/green]")
            break

        elif choice == "1":
            # SAPI Offline
            text = Prompt.ask("[cyan]Enter text to speak[/cyan]")
            if not text.strip():
                continue
            engine = SapiEngine()
            console.print("[dim]Speaking...[/dim]")
            engine.speak(text)
            if Confirm.ask("[yellow]Save to a WAV file?[/yellow]", default=False):
                fname = Prompt.ask("[cyan]Filename[/cyan]", default="output.wav")
                path = engine.save_to_file(text, fname)
                console.print(f"[bold green]✔ Saved to:[/bold green] {path}")

        elif choice == "2":
            # Edge Neural TTS
            text = Prompt.ask("[cyan]Enter text to convert[/cyan]")
            if not text.strip():
                continue

            # Voice selection
            voices = EdgeEngine.list_popular_voices()
            table = Table(title="Select Voice")
            table.add_column("Key", style="cyan")
            table.add_column("Voice Name", style="magenta")
            table.add_column("Description", style="green")
            for k, (v_name, desc) in voices.items():
                table.add_row(k, v_name, desc)
            console.print(table)

            v_choice = Prompt.ask("[cyan]Select voice number[/cyan]", choices=list(voices.keys()), default="1")
            chosen_voice, _ = voices[v_choice]

            output_file = Prompt.ask("[cyan]Output file name[/cyan]", default="neural_speech.mp3")

            engine = EdgeEngine(voice=chosen_voice)
            with console.status("[bold green]Generating neural speech..."):
                saved_path = engine.save_to_file(text, output_file)

            console.print(f"[bold green]✔ Audio generated successfully:[/bold green] {saved_path}")
            if Confirm.ask("[yellow]Play audio now?[/yellow]", default=True):
                play_audio(saved_path)

        elif choice == "3":
            # Google TTS
            text = Prompt.ask("[cyan]Enter text to convert[/cyan]")
            if not text.strip():
                continue
            lang = Prompt.ask("[cyan]Language code (e.g., en, es, fr, de, hi)[/cyan]", default="en")
            output_file = Prompt.ask("[cyan]Output file name[/cyan]", default="google_speech.mp3")

            engine = GttsEngine(lang=lang)
            with console.status("[bold green]Generating Google TTS audio..."):
                saved_path = engine.save_to_file(text, output_file)

            console.print(f"[bold green]✔ Audio saved:[/bold green] {saved_path}")
            if Confirm.ask("[yellow]Play audio now?[/yellow]", default=True):
                play_audio(saved_path)

        elif choice == "4":
            # Text file conversion
            file_path = Prompt.ask("[cyan]Enter path to text file[/cyan]", default="sample.txt")
            if not os.path.exists(file_path):
                console.print(f"[bold red]File not found: {file_path}[/bold red]")
                continue

            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read().strip()

            console.print(f"[dim]Loaded {len(content)} characters from {file_path}[/dim]")
            engine_choice = Prompt.ask(
                "[cyan]Choose engine[/cyan]",
                choices=["edge", "gtts", "offline"],
                default="edge"
            )
            output_file = Prompt.ask("[cyan]Output file name[/cyan]", default="file_audio.mp3")

            if engine_choice == "edge":
                engine = EdgeEngine()
                with console.status("[bold green]Generating audio from file..."):
                    saved_path = engine.save_to_file(content, output_file)
            elif engine_choice == "gtts":
                engine = GttsEngine()
                with console.status("[bold green]Generating audio from file..."):
                    saved_path = engine.save_to_file(content, output_file)
            else:
                engine = SapiEngine()
                with console.status("[bold green]Generating audio from file..."):
                    saved_path = engine.save_to_file(content, output_file.replace(".mp3", ".wav"))

            console.print(f"[bold green]✔ File converted to audio:[/bold green] {saved_path}")
            if Confirm.ask("[yellow]Play audio now?[/yellow]", default=True):
                play_audio(saved_path)

        elif choice == "5":
            voices = EdgeEngine.list_popular_voices()
            table = Table(title="Popular Neural Voices")
            table.add_column("Number", style="cyan")
            table.add_column("Voice Identifier", style="magenta")
            table.add_column("Description", style="green")
            for k, (v_name, desc) in voices.items():
                table.add_row(k, v_name, desc)
            console.print(table)


def run_cli(args):
    # Determine text source
    text = args.text
    if args.file:
        if not os.path.exists(args.file):
            console.print(f"[bold red]Error: File not found: {args.file}[/bold red]")
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

    if not text:
        console.print("[bold red]Error: No text provided. Use --text or --file, or run without arguments for interactive mode.[/bold red]")
        sys.exit(1)

    engine_name = args.engine.lower()
    output_path = args.output

    if engine_name in ("offline", "sapi"):
        engine = SapiEngine(rate=int(args.rate) if args.rate else 0)
        if output_path:
            saved = engine.save_to_file(text, output_path)
            console.print(f"[bold green]Saved WAV audio to:[/bold green] {saved}")
            if args.play:
                play_audio(saved)
        else:
            engine.speak(text)

    elif engine_name == "gtts":
        out = output_path or "speech.mp3"
        engine = GttsEngine(lang=args.lang or "en")
        saved = engine.save_to_file(text, out)
        console.print(f"[bold green]Saved MP3 audio to:[/bold green] {saved}")
        if args.play:
            play_audio(saved)

    else:  # default: edge
        out = output_path or "speech.mp3"
        voice = args.voice or EdgeEngine.DEFAULT_VOICE
        engine = EdgeEngine(voice=voice)
        saved = engine.save_to_file(text, out)
        console.print(f"[bold green]Saved Neural MP3 audio to:[/bold green] {saved}")
        if args.play:
            play_audio(saved)


def main():
    parser = argparse.ArgumentParser(description="Python Text-to-Speech CLI & Suite")
    parser.add_argument("-t", "--text", type=str, help="Text to convert to speech")
    parser.add_argument("-f", "--file", type=str, help="Text file (.txt) to convert to speech")
    parser.add_argument("-e", "--engine", choices=["edge", "gtts", "offline", "sapi"], default="edge", help="TTS Engine (edge, gtts, offline)")
    parser.add_argument("-o", "--output", type=str, help="Output audio file path (.mp3 or .wav)")
    parser.add_argument("-v", "--voice", type=str, help="Voice name for Edge TTS (e.g., en-US-JennyNeural)")
    parser.add_argument("-l", "--lang", type=str, default="en", help="Language code for gTTS (default: en)")
    parser.add_argument("-r", "--rate", type=str, help="Speed adjustment (e.g., 0 for SAPI, +10%% for Edge)")
    parser.add_argument("-p", "--play", action="store_true", help="Play audio immediately after generation")

    args = parser.parse_args()

    # If no flags passed, launch interactive mode
    if len(sys.argv) == 1:
        run_interactive()
    else:
        run_cli(args)


if __name__ == "__main__":
    main()
