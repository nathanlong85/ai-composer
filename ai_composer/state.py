"""Musical state: the shared memory that persists across bars."""

from collections import deque
from dataclasses import dataclass, field
from typing import Any

from .theory import Chord


class HistoryBuffer:
    """Short-term, medium-term, and motif memory shared across instruments."""

    def __init__(self, short_len: int = 2, medium_len: int = 16):
        self.short_term: deque[dict[str, Any]] = deque(maxlen=short_len)
        self.medium_term: deque[dict[str, Any]] = deque(maxlen=medium_len)
        self.motifs: list[Any] = []

    def record_bar(self, bar_index: int, chord: Chord, section: str, events_by_channel: dict) -> None:
        self.short_term.append({"bar": bar_index, "chord": chord, "events": events_by_channel})
        self.medium_term.append({"bar": bar_index, "chord": chord, "section": section})


@dataclass
class MusicalState:
    tempo_bpm: float = 96.0
    key_root_pc: int = 0  # 0 = C
    mode: str = "major"   # "major" or "natural_minor"

    section: str = "intro"
    progression_index: int = 0
    bar_count: int = 0

    current_chord: Chord = field(default_factory=lambda: Chord(0, "maj7"))
    energy: float = 0.5  # mirrors the live energy control, kept on state for history/logging

    history: HistoryBuffer = field(default_factory=HistoryBuffer)
