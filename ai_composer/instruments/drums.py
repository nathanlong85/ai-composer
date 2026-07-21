"""Procedural drum groove: four-on-the-floor kick/snare skeleton with
density-driven hi-hats and a fill every 8 bars.
"""

import random

from ..events import NoteEvent
from .base import BarContext, Instrument

KICK = 36
SNARE = 38
HIHAT_CLOSED = 42
HIHAT_OPEN = 46
TOM_LOW, TOM_MID, TOM_HIGH = 45, 47, 50


class DrumMachine(Instrument):
    channel = 9  # GM percussion channel

    def generate(self, ctx: BarContext) -> list[NoteEvent]:
        density = ctx.controls["density"]
        energy = ctx.controls["energy"]
        step_dur = ctx.beat_duration / 4  # sixteenth notes, 16 steps/bar
        events: list[NoteEvent] = []

        for step in range(16):
            t = step * step_dur
            if step % 4 == 0:
                events.append(NoteEvent(t, step_dur * 0.9, KICK, velocity=int(80 + energy * 40)))
            if step % 8 == 4:
                events.append(NoteEvent(t, step_dur * 0.9, SNARE, velocity=int(85 + energy * 35)))
            if random.random() < (0.3 + density * 0.7):
                pitch = HIHAT_OPEN if (step % 4 == 2 and density > 0.7) else HIHAT_CLOSED
                events.append(NoteEvent(t, step_dur * 0.5, pitch, velocity=int(50 + energy * 30)))

        if ctx.bar_index % 8 == 7:
            beat = ctx.beat_duration
            for i, tom in enumerate((TOM_LOW, TOM_MID, TOM_HIGH, TOM_HIGH)):
                events.append(NoteEvent(3 * beat + i * step_dur, step_dur * 0.9, tom, velocity=100))

        return events
