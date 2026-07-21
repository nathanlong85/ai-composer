"""Chord-root-driven bass: sustains the root at low density, walks between
chord tones as density rises.
"""

from ..events import NoteEvent
from .base import BarContext, Instrument


class BassGenerator(Instrument):
    channel = 1

    def generate(self, ctx: BarContext) -> list[NoteEvent]:
        energy = ctx.controls["energy"]
        density = ctx.controls["density"]
        velocity = int(70 + energy * 30)

        if density < 0.4:
            root = ctx.chord.tones(octave_base=2)[0]
            return [NoteEvent(0, ctx.bar_duration * 0.95, root, velocity=velocity)]

        tones = ctx.chord.tones(octave_base=2)
        pattern = [tones[0], tones[0], tones[2 % len(tones)], tones[0]]
        beat = ctx.beat_duration
        return [NoteEvent(i * beat, beat * 0.85, p, velocity=velocity) for i, p in enumerate(pattern)]
