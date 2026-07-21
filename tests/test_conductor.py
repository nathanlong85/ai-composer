from ai_composer.conductor import SECTION_CYCLE, SECTION_LENGTHS, Conductor
from ai_composer.controls import LiveControls
from ai_composer.instruments import BassGenerator, DrumMachine, HarmonyGenerator, MelodyGenerator
from ai_composer.state import MusicalState


def make_conductor():
    state = MusicalState()
    controls = LiveControls()
    instruments = [DrumMachine(), BassGenerator(), HarmonyGenerator(), MelodyGenerator()]
    return Conductor(state, controls, instruments), state


def test_bar_count_increments_each_call():
    conductor, state = make_conductor()
    for expected in range(5):
        assert state.bar_count == expected
        conductor.generate_next_bar()


def test_section_transitions_out_of_intro_after_intro_length():
    conductor, state = make_conductor()
    intro_len = SECTION_LENGTHS["intro"]
    for _ in range(intro_len):
        assert state.section == "intro"
        conductor.generate_next_bar()
    conductor.generate_next_bar()
    assert state.section == SECTION_CYCLE[0]


def test_never_reaches_a_terminal_state_over_many_bars():
    conductor, state = make_conductor()
    for _ in range(200):
        conductor.generate_next_bar()
    assert state.section in {"intro", *SECTION_CYCLE}


def test_generate_next_bar_returns_events_for_every_instrument_channel():
    conductor, state = make_conductor()
    bar_duration, flat_events = conductor.generate_next_bar()
    assert bar_duration > 0
    channels = {ch for ch, _ in flat_events}
    assert channels == {9, 1, 2, 3}
