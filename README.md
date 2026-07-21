# ai-composer

A continuous, real-time music streaming engine — not a prompt-in/song-out
generator. Musical state (tempo, key, chord, section, energy) persists
across time, a conductor decides structure and chords bar-by-bar, and
modular instrument generators (drums, bass, harmony, melody) each produce
their part against that shared context. A lookahead scheduler keeps
generation running ahead of playback so the stream never stalls.

Currently implements **Phase 0** (procedural, rule-based generation — no
AI yet) and **Phase 1** (the real-time MIDI engine itself). Later phases
swap individual instrument generators for learned models one at a time.

## Architecture

```
Live controls (energy, complexity, repetition, surprise, density)
        |
Musical state (tempo, key, chord, section, history/motifs)
        |
Conductor (decides next chord + section, invokes instruments)
        |
Instrument generators -> drums / bass / harmony / melody
        |
Lookahead scheduler (heap of absolute-time note on/off events)
        |
MIDI backend -> virtual port (DAW/synth) | .mid file | null (dry run)
```

The scheduler is the core real-time piece: it keeps a rolling buffer of
already-generated events ahead of the playback clock (`lookahead_seconds`,
default 0.5s), so a slow generation step never causes an audible gap.

## Install

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt   # add python-rtmidi too if you want --backend virtual
```

## Run

Render straight to a MIDI file (works anywhere, no audio hardware needed):

```bash
python -m ai_composer.main --backend file --bars 32 --out demo.mid --tempo 100 --key C --mode major
```

Stream live to a virtual MIDI port for a DAW or softsynth to receive
(requires `pip install python-rtmidi`; virtual ports work on Linux/macOS):

```bash
python -m ai_composer.main --backend virtual --bars 0 --tempo 96
```

While a virtual run is live, type `<knob> <0-1>` + Enter on stdin to nudge
a control, e.g. `energy 0.9`. Changes ease in gradually rather than jumping.

## Test

```bash
python -m pytest
```

## Roadmap

- **Phase 2**: replace one instrument (melody or drums) with a learned model, keep the rest procedural
- **Phase 3**: separate learned models per instrument
- **Phase 4**: richer conductor state machine / phrase-level planning
- **Phase 5**: live control UI (the stdin control thread is the placeholder for this)
