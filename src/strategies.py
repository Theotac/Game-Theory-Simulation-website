from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

import numpy as np

C, D = "C", "D"


@dataclass(frozen=True)
class Machine:
    name: str
    labels: tuple[str, ...]
    output: tuple[str, ...]
    on_c: tuple[tuple[float, ...], ...]
    on_d: tuple[tuple[float, ...], ...]
    start: tuple[float, ...]

    @property
    def size(self) -> int:
        return len(self.output)

    def step(self, state: int, signal: str) -> tuple[float, ...]:
        return self.on_c[state] if signal == C else self.on_d[state]

    @property
    def deterministic(self) -> bool:
        rows = (*self.on_c, *self.on_d, self.start)
        return all(max(row) == 1 for row in rows)

    def next_state(self, state: int, signal: str) -> int | None:
        row = self.step(state, signal)
        return row.index(1.0) if max(row) == 1 else None

    @property
    def first_state(self) -> int | None:
        return self.start.index(1.0) if max(self.start) == 1 else None


def _unit(n: int, k: int) -> tuple[float, ...]:
    return tuple(1.0 if i == k else 0.0 for i in range(n))


def _mix(n: int, weights: dict[int, float]) -> tuple[float, ...]:
    return tuple(float(weights.get(i, 0.0)) for i in range(n))


def deterministic(name: str, labels, output, on_c, on_d, start: int = 0) -> Machine:
    n = len(labels)
    return Machine(name, tuple(labels), tuple(output), tuple(_unit(n, k) for k in on_c),
                   tuple(_unit(n, k) for k in on_d), _unit(n, start))


def stochastic(name: str, labels, output, on_c, on_d, start) -> Machine:
    n = len(labels)
    return Machine(name, tuple(labels), tuple(output), tuple(_mix(n, w) for w in on_c),
                   tuple(_mix(n, w) for w in on_d), _mix(n, start))


def reachable(machine: Machine) -> list[int]:
    seen = [k for k, p in enumerate(machine.start) if p > 0]
    queue = list(seen)
    while queue:
        state = queue.pop(0)
        for row in (machine.on_c[state], machine.on_d[state]):
            for k, p in enumerate(row):
                if p > 0 and k not in seen:
                    seen.append(k)
                    queue.append(k)
    return seen


def minimise(machine: Machine) -> Machine:
    if not machine.deterministic:
        return machine
    states = reachable(machine)
    block = {s: machine.output[s] for s in states}
    while True:
        key = {s: (block[s], block[machine.next_state(s, C)], block[machine.next_state(s, D)]) for s in states}
        names = {k: i for i, k in enumerate(dict.fromkeys(key[s] for s in states))}
        refined = {s: names[key[s]] for s in states}
        if len(set(refined.values())) == len(set(block.values())):
            block = refined
            break
        block = refined
    order: list[int] = []
    queue = [block[machine.first_state]]
    representative = {}
    for s in states:
        representative.setdefault(block[s], s)
    while queue:
        b = queue.pop(0)
        if b in order:
            continue
        order.append(b)
        s = representative[b]
        queue += [block[machine.next_state(s, C)], block[machine.next_state(s, D)]]
    index = {b: i for i, b in enumerate(order)}
    reps = [representative[b] for b in order]
    return deterministic(
        machine.name,
        [machine.labels[s] for s in reps],
        [machine.output[s] for s in reps],
        [index[block[machine.next_state(s, C)]] for s in reps],
        [index[block[machine.next_state(s, D)]] for s in reps],
        0,
    )


FIRST, SECOND, CLASSIC_KIND, NEW = "1st tournament", "2nd tournament", "Classic", "New"
ORIGINS = [FIRST, SECOND, CLASSIC_KIND, NEW]


@dataclass(frozen=True)
class Info:
    name: str
    short: str
    tagline: str
    description: str
    nice: bool
    machine: Machine
    origin: str = CLASSIC_KIND


def _info(short, tagline, description, nice, machine, origin=CLASSIC_KIND) -> Info:
    return Info(machine.name, short, tagline, description, nice, machine, origin)


def _davis() -> Machine:
    """Cooperate for 10 rounds while remembering any defection, then Grim."""
    labels = [f"c{k}" for k in range(10)] + [f"t{k}" for k in range(10)] + ["c", "d"]
    C_, D_ = 20, 21
    on_c, on_d = [], []
    for k in range(10):
        on_c.append(k + 1 if k < 9 else C_)
        on_d.append(10 + k + 1 if k < 9 else D_)
    for k in range(10):
        nxt = 10 + k + 1 if k < 9 else D_
        on_c.append(nxt)
        on_d.append(nxt)
    on_c += [C_, D_]
    on_d += [D_, D_]
    return minimise(deterministic("Davis", labels, [C] * 20 + [C, D], on_c, on_d))


STRATEGIES = [
    # Entries of Axelrod's tournaments that are exactly finite machines
    _info("TFT", "Cooperates first, then copies you",
          "Two states: it moves to whatever the other player just did. Anatol Rapoport's entry, winner of "
          "both tournaments.", True,
          deterministic("Tit for Tat", ["c", "d"], [C, D], [0, 0], [1, 1]), FIRST),
    _info("FRDM", "Cooperates until betrayed, then never again",
          "James Friedman's entry, also known as Grim Trigger: the defecting state is a trap with no way out.",
          True, deterministic("Grudger", ["c", "d"], [C, D], [0, 1], [1, 1]), FIRST),
    _info("JOSS", "Tit for Tat with a sneaky streak",
          "Johann Joss's entry: Tit for Tat, but after a cooperation it still defects one time in ten.", False,
          stochastic("Joss", ["c", "d"], [C, D], [{0: 0.9, 1: 0.1}, {0: 0.9, 1: 0.1}], [{1: 1}, {1: 1}], {0: 1}),
          FIRST),
    _info("GROF", "Cooperates after agreement, rarely after disagreement",
          "Bernard Grofman's entry: if both made the same move last round it cooperates; if not, it "
          "cooperates with probability 2/7.", True,
          stochastic("Grofman", ["c", "d"], [C, D], [{0: 1}, {0: 2 / 7, 1: 5 / 7}],
                     [{0: 2 / 7, 1: 5 / 7}, {0: 1}], {0: 1}), FIRST),
    _info("DAVS", "Ten rounds of trust, then Grim",
          "Morton Davis's entry: cooperates for the first ten rounds no matter what, but remembers. After "
          "that, any defection so far means defection for ever. 22 states.", True, _davis(), FIRST),
    _info("RAND", "Cooperates or defects at random",
          "Every transition is a coin flip. Axelrod added it to the first tournament as a baseline.", False,
          stochastic("Random", ["c", "d"], [C, D], [{0: .5, 1: .5}] * 2, [{0: .5, 1: .5}] * 2, {0: .5, 1: .5}),
          FIRST),
    _info("TF2T", "Hits back only after two defections",
          "John Maynard Smith's entry in the second tournament: a single defection only puts it on alert.",
          True, deterministic("Tit for Two Tats", ["c", "w", "d"], [C, C, D], [0, 0, 0], [1, 2, 2]), SECOND),
    _info("TEST", "Opens with a defection to see if you hit back",
          "David Gladstein's Tester, second tournament. It defects first. If you ever hit back, it apologises "
          "and plays Tit for Tat; if you never do, it cooperates twice and then defects every other round.",
          False, minimise(deterministic("Tester", ["probe", "c1", "c2", "x:d", "x:c", "tft:c", "tft:d"],
                               [D, C, C, D, C, C, D], [1, 2, 3, 4, 3, 5, 5], [5, 5, 5, 5, 5, 6, 6])), SECOND),
    # Textbook strategies
    _info("2TFT", "Hits back twice for every defection",
          "A defection sends it into two defecting states in a row before it forgives.", True,
          deterministic("Two Tits for Tat", ["c", "d1", "d2"], [C, D, D], [0, 2, 0], [1, 1, 1])),
    _info("GTFT", "Tit for Tat that forgives one time in three",
          "After a defection it moves to the defecting state only with probability 2/3 (Nowak and Sigmund, "
          "1992).", True,
          stochastic("Generous Tit for Tat", ["c", "d"], [C, D], [{0: 1}, {0: 1}],
                     [{0: 1 / 3, 1: 2 / 3}, {0: 1 / 3, 1: 2 / 3}], {0: 1})),
    _info("WSLS", "Keeps its move when it did well, switches when not",
          "A cooperation by the other keeps it where it is, a defection flips it. Also called Pavlov (Nowak "
          "and Sigmund, 1993).", True,
          deterministic("Win-Stay Lose-Shift", ["c", "d"], [C, D], [0, 1], [1, 0])),
    _info("ALLC", "Cooperates every round", "One state, which cooperates.", True,
          deterministic("Always Cooperate", ["c"], [C], [0], [0])),
    _info("ALLD", "Defects every round", "One state, which defects.", False,
          deterministic("Always Defect", ["d"], [D], [0], [0])),
    _info("STFT", "Tit for Tat that starts with a defection",
          "The same two states as Tit for Tat, but it starts in the defecting one.", False,
          deterministic("Suspicious Tit for Tat", ["c", "d"], [C, D], [0, 0], [1, 1], start=1)),
    _info("ALT", "Cooperates and defects in turn", "Two states that swap every round, whatever happens.", False,
          deterministic("Alternator", ["c", "d"], [C, D], [1, 0], [1, 0])),
    # New, made for this site
    _info("SHAKE", "Secret handshake: D then C, or war",
          "Opens with the code D, C. If you answer with the same code, it cooperates with you for ever; any "
          "other reply, or a later betrayal, means defection for ever. Two Handshakes find each other and "
          "collude, everyone else gets exploited.", False,
          deterministic("Handshake", ["code", "friend", "war"], [D, C, D], [2, 1, 2], [1, 2, 2]), NEW),
    _info("ESC", "Punishes longer every time: 1, 2, then 3 rounds",
          "Forgives, but keeps count. The first defection costs you one round of punishment, the second two, "
          "every later one three.", True,
          deterministic("Escalator", ["c1", "p1", "c2", "pa", "pb", "c3", "p3"],
                        [C, D, C, D, D, C, D], [0, 2, 2, 4, 5, 5, 3], [1, 2, 3, 4, 5, 6, 3]),
          NEW),
    _info("CONT", "Does the opposite of what you just did",
          "Anti Tit for Tat: your cooperation makes it defect and your defection makes it cooperate. A "
          "gift to Always Defect, a disaster against Tit for Tat.", False,
          deterministic("Contrarian", ["c", "d"], [C, D], [1, 1], [0, 0]), NEW),
    _info("MOOD", "Calm or grumpy, and moody either way",
          "Two moods. Calm cooperates, but turns grumpy after any defection and one time in ten for no "
          "reason. Grumpy defects and calms down half the time after a cooperation, one time in five "
          "after a defection.", False,
          stochastic("Mood Swing", ["calm", "grumpy"], [C, D], [{0: 0.9, 1: 0.1}, {0: 0.5, 1: 0.5}],
                     [{1: 1}, {0: 0.2, 1: 0.8}], {0: 1}), NEW),
]
BY_NAME = {info.name: info for info in STRATEGIES}
NAMES = [info.name for info in STRATEGIES]
NICE = [info.name for info in STRATEGIES if info.nice]
ORIGINAL = [info.name for info in STRATEGIES if info.origin in (FIRST, SECOND)]
FRESH = [info.name for info in STRATEGIES if info.origin == NEW]
CLASSIC: tuple[Machine, ...] = tuple(info.machine for info in STRATEGIES)
DETERMINISTIC = [info.name for info in STRATEGIES if info.machine.deterministic]


class Player:
    def __init__(self, machine: Machine, rng: np.random.Generator) -> None:
        self.machine = machine
        self.rng = rng
        self.state = self._draw(machine.start)
        self.path = [self.state]

    def _draw(self, row: tuple[float, ...]) -> int:
        if max(row) == 1:
            return row.index(1.0)
        return int(self.rng.choice(len(row), p=np.asarray(row) / sum(row)))

    def action(self) -> str:
        return self.machine.output[self.state]

    def observe(self, signal: str) -> None:
        self.state = self._draw(self.machine.step(self.state, signal))
        self.path.append(self.state)


def nice(machine: Machine) -> bool:
    if not machine.deterministic:
        return False
    state, seen = machine.first_state, set()
    while state not in seen:
        if machine.output[state] == D:
            return False
        seen.add(state)
        state = machine.next_state(state, C)
    return True


def fraction(p: float) -> str:
    f = Fraction(p).limit_denominator(12)
    return str(f) if abs(float(f) - p) < 1e-9 else f"{p:.2f}"


def dot(machine: Machine, ink: str, paper: str, coop: str, defect: str, highlight: int | None = None) -> str:
    lines = [
        "digraph {",
        (f'  graph [rankdir=LR, bgcolor="transparent", pad=0.2, nodesep=0.5, ranksep=0.9];' if machine.size <= 4 else
         f'  graph [layout=circo, bgcolor="transparent", pad=0.2, mindist=0.6];'),
        f'  node [shape=box, style="filled", fontname="IBM Plex Mono", fontsize=12, penwidth=2, color="{ink}", '
        f'fontcolor="#ffffff", width=0.9, height=0.55];',
        f'  edge [fontname="IBM Plex Mono", fontsize=11, color="{ink}", fontcolor="{ink}", penwidth=1.4, '
        f'arrowsize=0.7];',
        f'  start [shape=point, width=0.12, color="{ink}"];',
    ]
    for k, label in enumerate(machine.labels):
        fill = coop if machine.output[k] == C else defect
        width = 4 if k == highlight else 2
        lines.append(f'  s{k} [label="{label} : {machine.output[k]}", fillcolor="{fill}", penwidth={width}];')
    for k, p in enumerate(machine.start):
        if p > 0:
            lines.append(f'  start -> s{k} [label="{"" if p == 1 else fraction(p)}", style=dashed];')
    for k in range(machine.size):
        edges: dict[int, list[str]] = {}
        for signal, row in ((C, machine.on_c[k]), (D, machine.on_d[k])):
            for j, p in enumerate(row):
                if p > 0:
                    edges.setdefault(j, []).append(signal if p == 1 else f"{signal} {fraction(p)}")
        for j, labels in edges.items():
            lines.append(f'  s{k} -> s{j} [label=" {", ".join(labels)} "];')
    lines.append("}")
    return "\n".join(lines)
