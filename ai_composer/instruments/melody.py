"""Motif-based melody: holds a short motif in memory and, each bar, either
repeats it (per the repetition knob), replaces it, or nudges one note
(per the surprise knob) — the simplest possible model of musical continuity.
"""

import random

from ..events import NoteEvent
from .base import BarContext, Instrument

Motif = list[tuple[float, int, float]]  # (beat_offset, scale_degree, duration_beats)


class MelodyGenerator(Instrument):
    channel = 3

    def __init__(self) -> None:
        self._motif: Motif | None = None

    def generate(self, ctx: BarContext) -> list[NoteEvent]:
        repetition = ctx.controls["repetition"]
        complexity = ctx.controls["complexity"]
        surprise = ctx.controls["surprise"]

        if self._motif is None or random.random() > repetition:
            self._motif = self._new_motif(complexity)
            ctx.history.motifs.append(self._motif)

        motif = self._motif
        if random.random() < surprise:
            motif = self._vary_motif(motif)

        scale = ctx.scale_pcs
        beat = ctx.beat_duration
        octave = 5
        velocity = int(70 + ctx.controls["energy"] * 30)

        events = []
        for beat_off, degree, dur_beats in motif:
            pc = scale[degree % len(scale)]
            pitch = (octave + 1) * 12 + pc
            events.append(NoteEvent(beat_off * beat, dur_beats * beat * 0.9, pitch, velocity=velocity))
        return events

    @staticmethod
    def _new_motif(complexity: float) -> Motif:
        n_notes = 3 + int(complexity * 5)
        motif: Motif = []
        t = 0.0
        for _ in range(n_notes):
            if t >= 4:
                break
            degree = random.randint(0, 6)
            dur = min(random.choice([0.5, 1.0, 1.5]), 4.0 - t)  # never spill past the bar
            motif.append((t, degree, dur))
            t += dur
        return motif

    @staticmethod
    def _vary_motif(motif: Motif) -> Motif:
        new = list(motif)
        idx = random.randrange(len(new))
        t, degree, dur = new[idx]
        new[idx] = (t, degree + random.choice([-1, 1]), dur)
        return new
