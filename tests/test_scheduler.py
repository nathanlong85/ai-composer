from ai_composer.conductor import Conductor
from ai_composer.controls import LiveControls
from ai_composer.instruments import BassGenerator, DrumMachine, HarmonyGenerator, MelodyGenerator
from ai_composer.midi_backend import NullBackend
from ai_composer.scheduler import LookaheadScheduler
from ai_composer.state import MusicalState


def make_scheduler():
    state = MusicalState(tempo_bpm=120.0)
    controls = LiveControls()
    instruments = [DrumMachine(), BassGenerator(), HarmonyGenerator(), MelodyGenerator()]
    conductor = Conductor(state, controls, instruments)
    backend = NullBackend()
    return LookaheadScheduler(conductor, backend), backend


def test_render_offline_dispatches_events_in_nondecreasing_time_order():
    scheduler, backend = make_scheduler()
    scheduler.render_offline(num_bars=8)
    assert backend.log, "expected at least one MIDI event"
    times = [at for (_kind, _pitch, _vel, _ch, at) in backend.log]
    assert times == sorted(times)


def test_render_offline_pairs_every_note_on_with_a_note_off():
    scheduler, backend = make_scheduler()
    scheduler.render_offline(num_bars=8)
    ons = sum(1 for e in backend.log if e[0] == "on")
    offs = sum(1 for e in backend.log if e[0] == "off")
    assert ons == offs
    assert ons > 0


def test_render_offline_note_off_always_after_matching_note_on():
    scheduler, backend = make_scheduler()
    scheduler.render_offline(num_bars=8)
    open_notes: dict[tuple[int, int], float] = {}
    for kind, pitch, _vel, channel, at in backend.log:
        key = (channel, pitch)
        if kind == "on":
            open_notes[key] = at
        else:
            assert key in open_notes
            assert at >= open_notes.pop(key)
