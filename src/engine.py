from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.strategies import BY_NAME, C, D, Machine, Player

ACTIONS = (C, D)


@dataclass(frozen=True)
class Payoffs:
    T: float = 5.0
    R: float = 3.0
    P: float = 1.0
    S: float = 0.0

    def problems(self) -> list[str]:
        out = []
        if not self.T > self.R > self.P > self.S:
            out.append("The payoffs must be ordered T > R > P > S, otherwise the game is not a Prisoner's Dilemma.")
        if 2 * self.R <= self.T + self.S:
            out.append("2R must be larger than T + S, otherwise taking turns at exploiting each other pays more "
                       "than cooperating.")
        if self.S < 0:
            out.append("All payoffs must be zero or more, so that the evolution can use them as offspring counts.")
        return out

    def points(self, a: str, b: str) -> tuple[float, float]:
        if a == C:
            return (self.R, self.R) if b == C else (self.S, self.T)
        return (self.T, self.S) if b == C else (self.P, self.P)


@dataclass(frozen=True)
class Rules:
    horizon: str = "rounds"
    rounds: int = 200
    w: float = 0.99
    tremble: float = 0.0
    error: float = 0.0
    payoffs: Payoffs = Payoffs()

    def describe(self) -> str:
        length = f"{self.rounds} rounds" if self.horizon == "rounds" else (
            f"continuation probability w = {self.w:g}" if self.horizon == "discounted" else "infinitely many rounds")
        return f"{length}, trembles {self.tremble:.0%}, monitoring error {self.error:.0%}"


def _flip(p: float) -> np.ndarray:
    return np.array([[1 - p, p], [p, 1 - p]])


def action_probs(machine: Machine, tremble: float) -> np.ndarray:
    out = np.zeros((machine.size, 2))
    for k, a in enumerate(machine.output):
        out[k] = _flip(tremble)[ACTIONS.index(a)]
    return out


def transition_tensor(machine: Machine) -> np.ndarray:
    return np.stack([np.asarray(machine.on_c, float), np.asarray(machine.on_d, float)], axis=1)


@dataclass(frozen=True)
class Chain:
    a: Machine
    b: Machine
    M: np.ndarray
    start: np.ndarray
    u_a: np.ndarray
    u_b: np.ndarray
    coop_a: np.ndarray
    coop_b: np.ndarray

    def states(self) -> list[tuple[str, str]]:
        return [(self.a.labels[i], self.b.labels[j]) for i in range(self.a.size) for j in range(self.b.size)]


def chain(a: Machine, b: Machine, rules: Rules = Rules()) -> Chain:
    pay = rules.payoffs
    pa, pb = action_probs(a, rules.tremble), action_probs(b, rules.tremble)
    ta, tb = transition_tensor(a), transition_tensor(b)
    signal = _flip(rules.error)
    U = np.array([[pay.points(x, y) for y in ACTIONS] for x in ACTIONS])
    n, m = a.size, b.size
    M = np.zeros((n * m, n * m))
    u_a, u_b = np.zeros(n * m), np.zeros(n * m)
    coop_a, coop_b = np.zeros(n * m), np.zeros(n * m)
    for i in range(n):
        for j in range(m):
            row = i * m + j
            for x in range(2):
                for y in range(2):
                    q = pa[i, x] * pb[j, y]
                    if q == 0:
                        continue
                    u_a[row] += q * U[x, y, 0]
                    u_b[row] += q * U[x, y, 1]
                    next_a = signal[y] @ ta[i]
                    next_b = signal[x] @ tb[j]
                    M[row] += q * np.outer(next_a, next_b).ravel()
            coop_a[row], coop_b[row] = pa[i, 0], pb[j, 0]
    start = np.outer(a.start, b.start).ravel()
    return Chain(a, b, M, start, u_a, u_b, coop_a, coop_b)


def cesaro(M: np.ndarray, doublings: int = 60) -> np.ndarray:
    average, power = np.eye(len(M)), M.copy()
    for _ in range(doublings):
        average = (average + average @ power) / 2
        average /= average.sum(axis=1, keepdims=True)
        power = power @ power
        power /= power.sum(axis=1, keepdims=True)
    return average


def occupation(ch: Chain, rules: Rules) -> np.ndarray:
    if rules.horizon == "rounds":
        mu, total = ch.start.copy(), np.zeros_like(ch.start)
        for _ in range(rules.rounds):
            total += mu
            mu = mu @ ch.M
        return total / rules.rounds
    if rules.horizon == "discounted":
        w = rules.w
        return (1 - w) * np.linalg.solve((np.eye(len(ch.M)) - w * ch.M).T, ch.start)
    return ch.start @ cesaro(ch.M)


@dataclass(frozen=True)
class Outcome:
    score_a: float
    score_b: float
    coop_a: float
    coop_b: float
    distribution: np.ndarray


def evaluate(a: Machine, b: Machine, rules: Rules = Rules()) -> Outcome:
    ch = chain(a, b, rules)
    nu = occupation(ch, rules)
    return Outcome(nu @ ch.u_a, nu @ ch.u_b, nu @ ch.coop_a, nu @ ch.coop_b, nu)


@dataclass(frozen=True)
class Tournament:
    names: tuple[str, ...]
    scores: np.ndarray
    cooperation: np.ndarray

    def mean_scores(self) -> np.ndarray:
        return self.scores.mean(axis=1)

    def wins(self) -> np.ndarray:
        return (self.scores > self.scores.T + 1e-9).sum(axis=1)

    def losses(self) -> np.ndarray:
        return (self.scores < self.scores.T - 1e-9).sum(axis=1)

    def ranking(self) -> pd.DataFrame:
        table = pd.DataFrame({
            "Strategy": self.names,
            "Points per round": self.mean_scores(),
            "Duels won": self.wins(),
            "Duels lost": self.losses(),
            "Cooperation": self.cooperation.mean(axis=1),
            "Nice": [BY_NAME[n].nice if n in BY_NAME else None for n in self.names],
        })
        table = table.sort_values("Points per round", ascending=False, kind="stable").reset_index(drop=True)
        table.index = pd.RangeIndex(1, len(table) + 1, name="Place")
        return table

    def place(self, name: str) -> int | None:
        table = self.ranking()
        hits = table.index[table["Strategy"] == name]
        return int(hits[0]) if len(hits) else None


def run_tournament(machines: tuple[Machine, ...], rules: Rules = Rules()) -> Tournament:
    n = len(machines)
    scores = np.zeros((n, n))
    cooperation = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            out = evaluate(machines[i], machines[j], rules)
            if i == j:
                scores[i, i] = (out.score_a + out.score_b) / 2
                cooperation[i, i] = (out.coop_a + out.coop_b) / 2
            else:
                scores[i, j], scores[j, i] = out.score_a, out.score_b
                cooperation[i, j], cooperation[j, i] = out.coop_a, out.coop_b
    return Tournament(tuple(m.name for m in machines), scores, cooperation)


@dataclass(frozen=True)
class Match:
    moves_a: list[str]
    moves_b: list[str]
    seen_a: list[str]
    seen_b: list[str]
    points_a: np.ndarray
    points_b: np.ndarray
    path_a: list[int]
    path_b: list[int]


def _noisy(move: str, p: float, rng: np.random.Generator) -> str:
    if p > 0 and rng.random() < p:
        return D if move == C else C
    return move


def play(a: Machine, b: Machine, rounds: int, rules: Rules = Rules(), rng: np.random.Generator | None = None) -> Match:
    rng = rng if rng is not None else np.random.default_rng()
    pa, pb = Player(a, rng), Player(b, rng)
    moves_a, moves_b, seen_a, seen_b = [], [], [], []
    points_a, points_b = np.empty(rounds), np.empty(rounds)
    for t in range(rounds):
        x = _noisy(pa.action(), rules.tremble, rng)
        y = _noisy(pb.action(), rules.tremble, rng)
        sx, sy = _noisy(y, rules.error, rng), _noisy(x, rules.error, rng)
        moves_a.append(x)
        moves_b.append(y)
        seen_a.append(sx)
        seen_b.append(sy)
        points_a[t], points_b[t] = rules.payoffs.points(x, y)
        pa.observe(sx)
        pb.observe(sy)
    return Match(moves_a, moves_b, seen_a, seen_b, points_a, points_b, pa.path, pb.path)


def cycle(a: Machine, b: Machine) -> tuple[int, int, list[tuple[str, str]]]:
    i, j = a.first_state, b.first_state
    seen: dict[tuple[int, int], int] = {}
    moves = []
    while (i, j) not in seen:
        seen[(i, j)] = len(moves)
        x, y = a.output[i], b.output[j]
        moves.append((x, y))
        i, j = a.next_state(i, y), b.next_state(j, x)
    start = seen[(i, j)]
    return start, len(moves) - start, moves


def evolve(scores: np.ndarray, generations: int, start: np.ndarray | None = None) -> np.ndarray:
    n = scores.shape[0]
    x = np.full(n, 1 / n) if start is None else np.asarray(start, dtype=float) / np.sum(start)
    path = [x]
    for _ in range(generations):
        fitness = scores @ x
        mean = x @ fitness
        if mean > 0:
            x = x * fitness / mean
        path.append(x)
    return np.array(path)


def extinction(path: np.ndarray, threshold: float = 0.01) -> list[int | None]:
    out = []
    for column in path.T:
        below = np.nonzero(column < threshold)[0]
        out.append(int(below[0]) if len(below) and column[-1] < threshold else None)
    return out


def against_tft_per_round(w: float, payoffs: Payoffs) -> dict[str, float]:
    T, R, P, S = payoffs.T, payoffs.R, payoffs.P, payoffs.S
    return {
        "Cooperate (like Tit for Tat)": R,
        "Always defect": (1 - w) * T + w * P,
        "Take turns: defect, cooperate, …": (T + w * S) / (1 + w),
    }


def stability_threshold(payoffs: Payoffs) -> float:
    T, R, P, S = payoffs.T, payoffs.R, payoffs.P, payoffs.S
    return max((T - R) / (T - P), (T - R) / (R - S))


def trigger_value(p: float, w: float, k: float, payoffs: Payoffs) -> float:
    R, P = payoffs.R, payoffs.P
    wk = 0.0 if np.isinf(k) else w ** k
    return ((1 - w) * R + w * p * (1 - wk) * P) / (1 - w * (1 - p) - p * w * wk)


def trigger_slack(p: float, q: float, w: float, k: float, payoffs: Payoffs) -> float:
    wk = 0.0 if np.isinf(k) else w ** k
    V = trigger_value(p, w, k, payoffs)
    return w * (q - p) * (1 - wk) * (V - payoffs.P) - (1 - w) * (payoffs.T - payoffs.R)


def grim_threshold(p: float, q: float, payoffs: Payoffs) -> float:
    T, R, P = payoffs.T, payoffs.R, payoffs.P
    denominator = (q - p) * (R - P) + (1 - p) * (T - R)
    return (T - R) / denominator if denominator > 0 else float("inf")


def grim_belief(error: float, signals: str, my_moves: str | None = None) -> np.ndarray:
    my_moves = my_moves or "C" * len(signals)
    b, beliefs = 0.0, [0.0]
    for seen, mine in zip(signals, my_moves):
        like_d = 1 - error if seen == D else error
        like_c = error if seen == D else 1 - error
        posterior = b * like_d / (b * like_d + (1 - b) * like_c)
        trigger = error if mine == C else 1 - error
        b = posterior + (1 - posterior) * trigger
        beliefs.append(b)
    return np.array(beliefs)
