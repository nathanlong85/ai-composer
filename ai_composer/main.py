"""CLI entry point.

Examples:
    python -m ai_composer.main --backend file --bars 32 --out demo.mid
    python -m ai_composer.main --backend virtual --bars 0
"""

import argparse
import sys
import threading

from .conductor import Conductor
from .controls import LiveControls
from .instruments import BassGenerator, DrumMachine, HarmonyGenerator, MelodyGenerator
from .midi_backend import MidiFileBackend, NullBackend, VirtualPortBackend
from .scheduler import LookaheadScheduler
from .state import MusicalState
from .theory import NOTE_TO_PC


def build_default_system(tempo_bpm: float, key_root_pc: int, mode: str):
    controls = LiveControls()
    state = MusicalState(tempo_bpm=tempo_bpm, key_root_pc=key_root_pc, mode=mode)
    instruments = [DrumMachine(), BassGenerator(), HarmonyGenerator(), MelodyGenerator()]
    conductor = Conductor(state, controls, instruments)
    return state, controls, conductor


def _start_control_input_thread(controls: LiveControls) -> None:
    """Reads lines like `energy 0.8` from stdin and retargets that knob."""

    def loop():
        for line in sys.stdin:
            parts = line.strip().split()
            if len(parts) == 2 and hasattr(controls, parts[0]):
                try:
                    controls.set(parts[0], float(parts[1]))
                except ValueError:
                    pass

    threading.Thread(target=loop, daemon=True).start()


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Composer: procedural real-time music streaming engine")
    parser.add_argument("--backend", choices=["file", "virtual", "null"], default="file")
    parser.add_argument("--out", default="demo.mid", help="Output path (file backend only)")
    parser.add_argument("--bars", type=int, default=32, help="0 = run until stopped (virtual/null only)")
    parser.add_argument("--tempo", type=float, default=96.0)
    parser.add_argument("--key", default="C", choices=sorted(NOTE_TO_PC))
    parser.add_argument("--mode", choices=["major", "minor"], default="major")
    args = parser.parse_args()

    mode = "major" if args.mode == "major" else "natural_minor"
    state, controls, conductor = build_default_system(args.tempo, NOTE_TO_PC[args.key], mode)

    if args.backend == "file":
        backend = MidiFileBackend(args.out, tempo_bpm=args.tempo)
        scheduler = LookaheadScheduler(conductor, backend)
        scheduler.render_offline(args.bars)
        print(f"Wrote {args.bars} bars to {args.out}")
        return

    backend = VirtualPortBackend() if args.backend == "virtual" else NullBackend()
    scheduler = LookaheadScheduler(conductor, backend)
    if args.backend == "virtual":
        _start_control_input_thread(controls)
        print("Streaming to virtual MIDI port 'AI Composer'. Ctrl+C to stop.")
        print("Type e.g. `energy 0.8` + Enter to nudge a control knob.")
    try:
        scheduler.run_realtime(max_bars=args.bars or None)
    except KeyboardInterrupt:
        scheduler.stop()


if __name__ == "__main__":
    main()
