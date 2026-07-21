from ai_composer.controls import Knob, LiveControls


def test_knob_step_moves_toward_target():
    knob = Knob(value=0.0, target=1.0, smoothing=0.5)
    v1 = knob.step()
    v2 = knob.step()
    assert 0.0 < v1 < v2 < 1.0


def test_knob_never_reaches_target_instantly():
    knob = Knob(value=0.0, target=1.0, smoothing=0.5)
    knob.step()
    assert knob.value != 1.0


def test_set_target_clamps_to_unit_range():
    knob = Knob()
    knob.set_target(5.0)
    assert knob.target == 1.0
    knob.set_target(-5.0)
    assert knob.target == 0.0


def test_live_controls_snapshot_has_all_knobs():
    controls = LiveControls()
    snap = controls.snapshot()
    assert set(snap) == {"energy", "complexity", "repetition", "surprise", "density"}
    assert all(0.0 <= v <= 1.0 for v in snap.values())


def test_live_controls_set_by_name():
    controls = LiveControls()
    controls.set("energy", 0.9)
    assert controls.energy.target == 0.9
