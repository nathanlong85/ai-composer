"""Minimal music theory helpers: pitch classes, scales, diatonic seventh chords.

Hand-rolled rather than pulling in a heavy library (e.g. music21) so the
real-time engine stays cheap to import and iterate on during Phase 0/1.
"""

from dataclasses import dataclass

NOTE_TO_PC = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5,
    "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10,
    "B": 11,
}

SCALE_INTERVALS = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "natural_minor": [0, 2, 3, 5, 7, 8, 10],
}

# Diatonic seventh-chord qualities built on each scale degree.
DIATONIC_SEVENTH_QUALITIES = {
    "major": ["maj7", "min7", "min7", "maj7", "dom7", "min7", "m7b5"],
    "natural_minor": ["min7", "m7b5", "maj7", "min7", "min7", "maj7", "dom7"],
}

CHORD_INTERVALS = {
    "maj7": [0, 4, 7, 11],
    "min7": [0, 3, 7, 10],
    "dom7": [0, 4, 7, 10],
    "m7b5": [0, 3, 6, 10],
}


def note_name_to_midi(name: str, octave: int) -> int:
    return NOTE_TO_PC[name] + (octave + 1) * 12


@dataclass(frozen=True)
class Chord:
    root_pc: int
    quality: str

    def tones(self, octave_base: int = 4) -> list[int]:
        root_midi = (octave_base + 1) * 12 + self.root_pc
        return [root_midi + iv for iv in CHORD_INTERVALS[self.quality]]


def diatonic_chord(key_root_pc: int, mode: str, degree_index: int) -> Chord:
    scale = SCALE_INTERVALS[mode]
    n = len(scale)
    root_pc = (key_root_pc + scale[degree_index % n]) % 12
    quality = DIATONIC_SEVENTH_QUALITIES[mode][degree_index % n]
    return Chord(root_pc, quality)


def scale_pitch_classes(key_root_pc: int, mode: str) -> list[int]:
    return [(key_root_pc + iv) % 12 for iv in SCALE_INTERVALS[mode]]
