"""Shared context and base class for instrument generators."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..events import NoteEvent
from ..state import HistoryBuffer
from ..theory import Chord


@dataclass
class BarContext:
    """Everything an instrument needs to generate one bar, and nothing else."""

    bar_index: int
    bar_duration: float
    beat_duration: float
    tempo_bpm: float
    chord: Chord
    scale_pcs: list[int]
    section: str
    controls: dict[str, float]
    history: HistoryBuffer


class Instrument(ABC):
    channel: int

    @abstractmethod
    def generate(self, ctx: BarContext) -> list[NoteEvent]:
        """Return this instrument's notes for the given bar."""
