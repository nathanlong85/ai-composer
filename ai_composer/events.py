"""The event type instrument generators emit."""

from dataclasses import dataclass


@dataclass
class NoteEvent:
    offset: float          # seconds from the start of the bar
    duration: float        # seconds
    pitch: int | None      # MIDI note number 0-127, or None for a rest
    velocity: int = 90
