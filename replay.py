"""Replay synthetic detector output. No camera, weights or network required."""

from dataclasses import dataclass

from detection_rules import filter_boxes


@dataclass
class Rule:
    """One event per episode. Timestamps are integer milliseconds."""

    dwell: int
    tolerance: int = 0
    start: int | None = None
    missing_since: int | None = None
    previous: int | None = None
    fired: bool = False

    def update(self, ms: int, detected: bool) -> bool:
        if ms < 0 or (self.previous is not None and ms <= self.previous):
            raise ValueError("Use nonnegative, strictly increasing timestamps")
        self.previous = ms
        if not detected and self.missing_since is None:
            self.missing_since = ms

        if self.missing_since is not None and (
            self.tolerance == 0 or ms - self.missing_since > self.tolerance
        ):
            self.start = None
            self.fired = False

        if not detected:
            return False
        self.missing_since = None
        if self.start is None:
            self.start = ms
        if not self.fired and ms - self.start >= self.dwell:
            self.fired = True
            return True
        return False


def replay(frames, phone_gap=0):
    """Filter overlaps, then apply a separate timer to each label."""
    rules = {
        "eyeclose": Rule(1500),
        "phone": Rule(1000, phone_gap),
        "smoke": Rule(0),
        "yawn": Rule(0),
    }
    events = []
    for ms, boxes in frames:
        labels = {box["name"] for box in filter_boxes(boxes)}
        for label, timer in rules.items():
            if timer.update(ms, label in labels):
                events.append((ms, label))
    return events


def sequence(pattern):
    """A point is a sampled frame with no phone detection. Each tick is 100 ms."""
    box = {"name": "phone", "conf": 0.72, "xyxy": (10, 20, 40, 100)}
    for i, tick in enumerate(pattern):
        yield i * 100, [box] if tick == "+" else []


if __name__ == "__main__":
    print("Each + represents a phone detection. Each . is a miss. Ticks are 100 ms.")
    cases = [
        ("Steady phone", "+++++++++++"),
        ("Intermittent phone", "++++....+++"),
        ("Cup mistaken for phone", "++.....++++"),
        ("Two separate glimpses", "++.......++"),
    ]
    for name, pattern in cases:
        outputs = []
        for gap in (0, 600):
            events = replay(sequence(pattern), gap)
            outputs.append(f"{events[0][0]} ms" if events else "no alert")
        print(f"{name:24} {pattern}   strict: {outputs[0]:9}   600 ms: {outputs[1]}")
