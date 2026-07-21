"""Live control knobs. Values are smoothed toward their target so a slider
move never causes an abrupt jump in the music (per-bar exponential easing).
"""

from dataclasses import dataclass, field


@dataclass
class Knob:
    value: float = 0.5
    target: float = 0.5
    smoothing: float = 0.15  # fraction of the remaining distance closed per step

    def set_target(self, v: float) -> None:
        self.target = max(0.0, min(1.0, v))

    def step(self) -> float:
        self.value += (self.target - self.value) * self.smoothing
        return self.value


@dataclass
class LiveControls:
    energy: Knob = field(default_factory=lambda: Knob(0.5, 0.5))
    complexity: Knob = field(default_factory=lambda: Knob(0.4, 0.4))
    repetition: Knob = field(default_factory=lambda: Knob(0.6, 0.6))
    surprise: Knob = field(default_factory=lambda: Knob(0.2, 0.2))
    density: Knob = field(default_factory=lambda: Knob(0.5, 0.5))

    def step_all(self) -> None:
        for knob in (self.energy, self.complexity, self.repetition, self.surprise, self.density):
            knob.step()

    def set(self, name: str, value: float) -> None:
        getattr(self, name).set_target(value)

    def snapshot(self) -> dict[str, float]:
        return {
            "energy": self.energy.value,
            "complexity": self.complexity.value,
            "repetition": self.repetition.value,
            "surprise": self.surprise.value,
            "density": self.density.value,
        }
