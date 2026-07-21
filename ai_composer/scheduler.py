"""The real-time core: a lookahead scheduler that always keeps a buffer of
already-generated events ahead of the playback clock, so generation latency
never causes an audible gap. Classic "stay ahead of now" scheduling pattern.
"""

import heapq
import itertools
import time
from threading import Event

from .conductor import Conductor
from .midi_backend import MidiBackend


class LookaheadScheduler:
    def __init__(
        self,
        conductor: Conductor,
        backend: MidiBackend,
        lookahead_seconds: float = 0.5,
        tick_interval: float = 0.01,
    ):
        self.conductor = conductor
        self.backend = backend
        self.lookahead = lookahead_seconds
        self.tick_interval = tick_interval
        self._heap: list[tuple[float, int, str, int, int, int]] = []
        self._counter = itertools.count()
        self._stop = Event()

    def _queue_bar(self, bar_start_abs: float) -> float:
        bar_duration, events = self.conductor.generate_next_bar()
        for channel, ev in events:
            if ev.pitch is None:
                continue
            on_t = bar_start_abs + ev.offset
            off_t = on_t + ev.duration
            heapq.heappush(self._heap, (on_t, next(self._counter), "on", channel, ev.pitch, ev.velocity))
            heapq.heappush(self._heap, (off_t, next(self._counter), "off", channel, ev.pitch, 0))
        return bar_duration

    def run_realtime(self, max_bars: int | None = None) -> None:
        """Stream events live, generating just far enough ahead of playback."""
        self._stop.clear()
        self.backend.start()
        next_bar_start = time.monotonic()
        bars = 0
        try:
            while not self._stop.is_set():
                now = time.monotonic()
                while next_bar_start < now + self.lookahead:
                    next_bar_start += self._queue_bar(next_bar_start)
                    bars += 1
                    if max_bars and bars >= max_bars:
                        self._stop.set()
                        break

                now = time.monotonic()
                while self._heap and self._heap[0][0] <= now:
                    _, _, kind, channel, pitch, velocity = heapq.heappop(self._heap)
                    if kind == "on":
                        self.backend.note_on(pitch, velocity, channel)
                    else:
                        self.backend.note_off(pitch, channel)

                if self._stop.is_set() and not self._heap:
                    break
                time.sleep(self.tick_interval)
        finally:
            self.backend.finalize()

    def stop(self) -> None:
        self._stop.set()

    def render_offline(self, num_bars: int) -> None:
        """Generate a fixed number of bars immediately (no wall-clock waiting)
        and hand every event to the backend with its absolute time -- used
        for the file-writing backend."""
        self.backend.start()
        bar_start = 0.0
        for _ in range(num_bars):
            bar_start += self._queue_bar(bar_start)

        while self._heap:
            t, _, kind, channel, pitch, velocity = heapq.heappop(self._heap)
            if kind == "on":
                self.backend.note_on(pitch, velocity, channel, at=t)
            else:
                self.backend.note_off(pitch, channel, at=t)
        self.backend.finalize()
