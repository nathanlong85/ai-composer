import mido

from ai_composer.midi_backend import MidiFileBackend


def test_render_offline_writes_a_loadable_midi_file(tmp_path):
    from ai_composer.conductor import Conductor
    from ai_composer.controls import LiveControls
    from ai_composer.instruments import BassGenerator, DrumMachine, HarmonyGenerator, MelodyGenerator
    from ai_composer.scheduler import LookaheadScheduler
    from ai_composer.state import MusicalState

    out = tmp_path / "demo.mid"
    state = MusicalState(tempo_bpm=110.0)
    conductor = Conductor(
        state,
        LiveControls(),
        [DrumMachine(), BassGenerator(), HarmonyGenerator(), MelodyGenerator()],
    )
    backend = MidiFileBackend(str(out), tempo_bpm=110.0)
    scheduler = LookaheadScheduler(conductor, backend)
    scheduler.render_offline(num_bars=16)

    assert out.exists()
    mid = mido.MidiFile(str(out))
    assert len(mid.tracks) >= 2  # tempo track + at least one instrument track

    note_ons = sum(1 for track in mid.tracks for msg in track if msg.type == "note_on")
    note_offs = sum(1 for track in mid.tracks for msg in track if msg.type == "note_off")
    assert note_ons > 0
    assert note_ons == note_offs


def test_finalize_with_no_events_writes_only_tempo_track(tmp_path):
    out = tmp_path / "empty.mid"
    backend = MidiFileBackend(str(out), tempo_bpm=100.0)
    backend.start()
    backend.finalize()

    mid = mido.MidiFile(str(out))
    assert len(mid.tracks) == 1
