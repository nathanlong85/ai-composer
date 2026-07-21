"""MIDI output backends. The scheduler doesn't know or care which one it's
talking to -- that's what lets the same engine run headless (write a .mid
file) or live (stream to a virtual MIDI port into a DAW/synth).
"""

from abc import ABC, abstractmethod
from collections import defaultdict


class MidiBackend(ABC):
    def start(self) -> None:
        pass

    @abstractmethod
    def note_on(self, pitch: int, velocity: int, channel: int, at: float | None = None) -> None: ...

    @abstractmethod
    def note_off(self, pitch: int, channel: int, at: float | None = None) -> None: ...

    def finalize(self) -> None:
        pass


class NullBackend(MidiBackend):
    """Logs events instead of sending them anywhere. Useful for tests/dry runs."""

    def __init__(self) -> None:
        self.log: list[tuple[str, int, int, int, float | None]] = []

    def note_on(self, pitch, velocity, channel, at=None):
        self.log.append(("on", pitch, velocity, channel, at))

    def note_off(self, pitch, channel, at=None):
        self.log.append(("off", pitch, 0, channel, at))


class VirtualPortBackend(MidiBackend):
    """Streams live to a virtual MIDI port for a DAW or softsynth to receive.

    Requires `mido` + `python-rtmidi`. Virtual ports are supported on Linux
    and macOS backends of rtmidi; on Windows, pass an existing port name
    (e.g. a loopMIDI port) instead via `port_name` and set `virtual=False`.
    """

    def __init__(self, port_name: str = "AI Composer", virtual: bool = True):
        try:
            import mido
        except ImportError as exc:
            raise RuntimeError(
                "Live MIDI output requires mido + python-rtmidi: "
                "pip install mido python-rtmidi"
            ) from exc
        self._mido = mido
        self.port_name = port_name
        self.virtual = virtual
        self._port = None

    def start(self) -> None:
        self._port = self._mido.open_output(self.port_name, virtual=self.virtual)

    def note_on(self, pitch, velocity, channel, at=None):
        self._port.send(self._mido.Message("note_on", note=pitch, velocity=velocity, channel=channel))

    def note_off(self, pitch, channel, at=None):
        self._port.send(self._mido.Message("note_off", note=pitch, velocity=0, channel=channel))

    def finalize(self) -> None:
        if self._port is not None:
            self._port.close()


class MidiFileBackend(MidiBackend):
    """Renders a bar stream to a standard MIDI file -- one track per channel.

    Only needs `mido` (pure Python, no native build), so it works anywhere,
    including headless/no-audio environments. This is the fastest way to
    sanity-check the conductor/instrument logic without a live MIDI setup.
    """

    def __init__(self, path: str, tempo_bpm: float = 96.0, ticks_per_beat: int = 480):
        import mido

        self._mido = mido
        self.path = path
        self.tempo_bpm = tempo_bpm
        self.ticks_per_beat = ticks_per_beat
        self._events_by_channel: dict[int, list[tuple[float, str, int, int]]] = defaultdict(list)

    def note_on(self, pitch, velocity, channel, at=None):
        self._events_by_channel[channel].append((at or 0.0, "note_on", pitch, velocity))

    def note_off(self, pitch, channel, at=None):
        self._events_by_channel[channel].append((at or 0.0, "note_off", pitch, 0))

    def finalize(self) -> None:
        mido = self._mido
        mid = mido.MidiFile(ticks_per_beat=self.ticks_per_beat)

        tempo_track = mido.MidiTrack()
        tempo_track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(self.tempo_bpm), time=0))
        mid.tracks.append(tempo_track)

        seconds_per_tick = (60.0 / self.tempo_bpm) / self.ticks_per_beat
        for channel in sorted(self._events_by_channel):
            events = sorted(self._events_by_channel[channel], key=lambda e: e[0])
            track = mido.MidiTrack()
            last_tick = 0
            for at, kind, pitch, velocity in events:
                tick = round(at / seconds_per_tick)
                delta = max(0, tick - last_tick)
                track.append(mido.Message(kind, note=pitch, velocity=velocity, channel=channel, time=delta))
                last_tick = tick
            mid.tracks.append(track)

        mid.save(self.path)
