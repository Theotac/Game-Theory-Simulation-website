from __future__ import annotations

import numpy as np

from src.collusion.learning import Friction

C, D = 1, 0
WARMUP, HORIZON = 10, 30
DESIGNED = ["Tit for Tat", "Generous Tit for Tat", "Contrite Tit for Tat", "Win-Stay Lose-Shift", "Grudger"]


class Agent:
    def __init__(self, kind: str, rng: np.random.Generator) -> None:
        self.kind = kind
        self.rng = rng
        self.last = C
        self.grudge = False
        self.good_me = True
        self.good_other = True

    def move(self, seen: int) -> int:
        k = self.kind
        if k == "Tit for Tat":
            return seen
        if k == "Generous Tit for Tat":
            return C if seen == C or self.rng.random() < 1 / 3 else D
        if k == "Win-Stay Lose-Shift":
            return self.last if seen == C else 1 - self.last
        if k == "Grudger":
            self.grudge = self.grudge or seen == D
            return D if self.grudge else C
        if k == "Contrite Tit for Tat":
            return C if (not self.good_me) or self.good_other else D
        raise ValueError(k)

    def update(self, mine: int, seen: int) -> None:
        if self.kind == "Contrite Tit for Tat":
            me, other = self.good_me, self.good_other
            self.good_me = mine == C or (me and not other)
            self.good_other = seen == C or (other and not me)
        self.last = mine


def episode(kind: str, friction: Friction, rng: np.random.Generator) -> np.ndarray:
    agents = [Agent(kind, rng), Agent(kind, rng)]
    queue = [[C] * (friction.delay + 1), [C] * (friction.delay + 1)]
    view = [C, C]
    moves = []
    for t in range(WARMUP + HORIZON + 1):
        acts = [agents[i].move(view[i]) for i in range(2)]
        if t == WARMUP:
            acts[0] = D
        for i in range(2):
            queue[i].insert(0, acts[i])
            queue[i].pop()
        new_view = []
        for i in range(2):
            rival_seen = queue[1 - i][friction.delay]
            observed = friction.rho >= 1 or rng.random() < friction.rho
            new_view.append(rival_seen if observed else view[i])
        for i in range(2):
            agents[i].update(acts[i], new_view[i])
        view = new_view
        moves.append(acts)
    return np.array(moves[WARMUP:])


def war_lengths(kind: str, friction: Friction, reps: int = 400, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for r in range(reps):
        moves = episode(kind, friction, rng)
        out[r] = (moves[1:].min(axis=1) == D).sum()
    return out


def path(kind: str, friction: Friction, reps: int = 400, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.mean([episode(kind, friction, rng) for _ in range(reps)], axis=0)
