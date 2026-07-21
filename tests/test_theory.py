from ai_composer.theory import Chord, diatonic_chord, scale_pitch_classes


def test_scale_pitch_classes_c_major():
    assert scale_pitch_classes(0, "major") == [0, 2, 4, 5, 7, 9, 11]


def test_diatonic_chord_c_major_tonic_is_cmaj7():
    chord = diatonic_chord(0, "major", 0)
    assert chord == Chord(root_pc=0, quality="maj7")


def test_diatonic_chord_c_major_dominant_is_g_dom7():
    chord = diatonic_chord(0, "major", 4)
    assert chord.root_pc == 7
    assert chord.quality == "dom7"


def test_chord_tones_are_valid_midi_and_correct_intervals():
    chord = Chord(root_pc=0, quality="maj7")
    tones = chord.tones(octave_base=4)
    assert all(0 <= t <= 127 for t in tones)
    assert [t - tones[0] for t in tones] == [0, 4, 7, 11]
