import pytest

from ai_composer.instruments import BassGenerator, DrumMachine, HarmonyGenerator, MelodyGenerator
from ai_composer.instruments.base import BarContext
from ai_composer.state import HistoryBuffer
from ai_composer.theory import Chord, scale_pitch_classes

INSTRUMENTS = [DrumMachine(), BassGenerator(), HarmonyGenerator(), MelodyGenerator()]


def make_ctx(bar_index=0, **control_overrides):
    controls = {"energy": 0.5, "complexity": 0.5, "repetition": 0.5, "surprise": 0.2, "density": 0.5}
    controls.update(control_overrides)
    return BarContext(
        bar_index=bar_index,
        bar_duration=2.5,
        beat_duration=0.625,
        tempo_bpm=96.0,
        chord=Chord(root_pc=0, quality="maj7"),
        scale_pcs=scale_pitch_classes(0, "major"),
        section="verse",
        controls=controls,
        history=HistoryBuffer(),
    )


@pytest.mark.parametrize("instrument", INSTRUMENTS)
def test_events_have_valid_midi_pitches_and_positive_durations(instrument):
    ctx = make_ctx()
    for ev in instrument.generate(ctx):
        assert ev.pitch is None or 0 <= ev.pitch <= 127
        assert ev.duration > 0
        assert 0 <= ev.offset < ctx.bar_duration + 1e-9


@pytest.mark.parametrize("instrument", INSTRUMENTS)
def test_events_have_valid_velocity(instrument):
    ctx = make_ctx()
    for ev in instrument.generate(ctx):
        assert 0 <= ev.velocity <= 127


def test_drum_fill_appears_every_eighth_bar():
    drums = DrumMachine()
    fill_bar = make_ctx(bar_index=7)
    non_fill_bar = make_ctx(bar_index=0)
    fill_pitches = {ev.pitch for ev in drums.generate(fill_bar)}
    non_fill_pitches = {ev.pitch for ev in drums.generate(non_fill_bar)}
    assert 45 in fill_pitches  # low tom fill note
    assert 45 not in non_fill_pitches


def test_bass_sustains_root_at_low_density():
    bass = BassGenerator()
    ctx = make_ctx(density=0.1)
    events = bass.generate(ctx)
    assert len(events) == 1
    assert events[0].pitch % 12 == ctx.chord.root_pc


def test_melody_motif_persists_across_bars_when_repetition_is_high():
    melody = MelodyGenerator()
    ctx = make_ctx(repetition=1.0, surprise=0.0)
    first = melody.generate(ctx)
    second = melody.generate(ctx)
    assert [e.pitch for e in first] == [e.pitch for e in second]
