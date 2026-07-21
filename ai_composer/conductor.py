"""The conductor: decides song structure and chords bar-by-bar, then asks
each instrument to generate its part against that shared context.
"""

from .controls import LiveControls
from .events import NoteEvent
from .instruments.base import BarContext, Instrument
from .state import MusicalState
from .theory import diatonic_chord, scale_pitch_classes

SECTION_LENGTHS = {"intro": 4, "verse": 8, "chorus": 8, "bridge": 4}

# After the intro, cycle through this section sequence forever -- the engine
# never reaches a scripted ending, matching the "never stops playing" goal.
SECTION_CYCLE = ["verse", "verse", "chorus", "verse", "chorus", "bridge", "chorus"]

# Diatonic scale-degree progressions (0-based: 0 = I/i) per section.
PROGRESSIONS = {
    "intro": [0, 4],
    "verse": [0, 5, 3, 4],
    "chorus": [3, 4, 0, 5],
    "bridge": [1, 4],
}


class Conductor:
    def __init__(self, state: MusicalState, controls: LiveControls, instruments: list[Instrument]):
        self.state = state
        self.controls = controls
        self.instruments = instruments
        self._section_cycle_idx = 0
        self._bars_in_section = 0

    def _advance_section(self) -> None:
        s = self.state
        length = SECTION_LENGTHS.get(s.section, 8)
        if self._bars_in_section < length:
            return
        if s.section == "intro":
            self._section_cycle_idx = 0
        else:
            self._section_cycle_idx = (self._section_cycle_idx + 1) % len(SECTION_CYCLE)
        s.section = SECTION_CYCLE[self._section_cycle_idx]
        s.progression_index = 0
        self._bars_in_section = 0

    def generate_next_bar(self) -> tuple[float, list[tuple[int, NoteEvent]]]:
        s = self.state
        self._advance_section()

        progression = PROGRESSIONS[s.section]
        degree = progression[s.progression_index % len(progression)]
        s.current_chord = diatonic_chord(s.key_root_pc, s.mode, degree)
        s.progression_index += 1

        self.controls.step_all()
        control_snapshot = self.controls.snapshot()
        s.energy = control_snapshot["energy"]

        beat_duration = 60.0 / s.tempo_bpm
        bar_duration = beat_duration * 4

        ctx = BarContext(
            bar_index=s.bar_count,
            bar_duration=bar_duration,
            beat_duration=beat_duration,
            tempo_bpm=s.tempo_bpm,
            chord=s.current_chord,
            scale_pcs=scale_pitch_classes(s.key_root_pc, s.mode),
            section=s.section,
            controls=control_snapshot,
            history=s.history,
        )

        events_by_channel = {inst.channel: inst.generate(ctx) for inst in self.instruments}
        s.history.record_bar(s.bar_count, s.current_chord, s.section, events_by_channel)

        s.bar_count += 1
        self._bars_in_section += 1

        flat = [(channel, ev) for channel, evs in events_by_channel.items() for ev in evs]
        return bar_duration, flat
