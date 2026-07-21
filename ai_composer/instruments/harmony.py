"""Sustained chord-tone pad, occasionally revoiced based on the surprise knob."""

import random

from ..events import NoteEvent
from .base import BarContext, Instrument


class HarmonyGenerator(Instrument):
    channel = 2

    def generate(self, ctx: BarContext) -> list[NoteEvent]:
        tones = ctx.chord.tones(octave_base=4)
        if random.random() < ctx.controls["surprise"] * 0.3:
            tones = tones[1:] + tones[:1]  # simple inversion

        velocity = int(50 + ctx.controls["energy"] * 30)
        return [NoteEvent(0, ctx.bar_duration * 0.98, p, velocity=velocity) for p in tones]
