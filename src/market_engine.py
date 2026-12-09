"""Axelrod's machines in a pairwise and in an anonymous aggregate game, with replicator dynamics.

Pure module: no Streamlit. The pairwise scores come from the existing exact match engine (src.engine).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

from src import engine
from src.strategies import CLASSIC, C, Machine

# Axelrod's payoffs. Named so they do not clash with the number of rounds.
T = 5.0
REWARD = 3.0
PUNISHMENT = 1.0
SUCKER = 0.0
PAYOFFS = engine.Payoffs(T, REWARD, PUNISHMENT, SUCKER)

ROUNDS = 200
GENERATIONS = 100
SEEDS = tuple(range(20))
SIGNAL_THRESHOLD = 0.5
EXTINCT = 0.01
RHO_PRESERVED = 0.8
MAJORITY = 0.6

EQUAL = "Nobody (equal shares)"
COOPERATIVE = "Cooperative majority"
DEFECTIVE = "Defective majority"
PRESETS = (EQUAL, COOPERATIVE, DEFECTIVE)

MACHINES: tuple[Machine, ...] = CLASSIC
NAMES: tuple[str, ...] = tuple(m.name for m in MACHINES)


# ---------- the aggregate stage game ----------

def stage_payoff(cooperate: bool | np.ndarray, q: float | np.ndarray) -> float | np.ndarray:
    """Expected stage payoff against a crowd in which a share q cooperates."""
    defect_pay = q * T + (1 - q) * PUNISHMENT
    coop_pay = q * REWARD + (1 - q) * SUCKER
    return np.where(cooperate, coop_pay, defect_pay)


def opponent_share(c: np.ndarray, x: np.ndarray, act: np.ndarray) -> np.ndarray:
    """Cooperation share among everyone else: (c - x_i [i plays C]) / (1 - x_i); c itself when x_i = 1."""
    c = np.asarray(c, float)[..., None]
    x = np.asarray(x, float)
    alone = x >= 1.0
    q = (c - x * act) / np.where(alone, 1.0, 1.0 - x)
    return np.clip(np.where(alone, c, q), 0.0, 1.0)


def signal(c: float) -> str:
    """Public signal for the next round: C if at least half cooperated (a tie counts as C)."""
    return C if c >= SIGNAL_THRESHOLD else "D"


def replicator_step(x: np.ndarray, f: np.ndarray) -> np.ndarray:
    """x_i' = x_i f_i / sum_j x_j f_j (over the last axis)."""
    x = np.asarray(x, float)
    weighted = x * np.asarray(f, float)
    total = weighted.sum(axis=-1, keepdims=True)
    return np.where(total > 0, weighted / np.where(total > 0, total, 1.0), x)


# ---------- starting shares ----------

def first_move_coop(machine: Machine) -> float:
    """Probability that the machine's first move is C, read from its start state and outputs."""
    return float(sum(p for p, out in zip(machine.start, machine.output) if out == C))


def opens_with_c(machine: Machine) -> bool:
    return first_move_coop(machine) >= SIGNAL_THRESHOLD


def starting_shares(preset: str, machines: tuple[Machine, ...] = MACHINES) -> np.ndarray:
    n = len(machines)
    if preset == EQUAL:
        return np.full(n, 1 / n)
    if preset not in (COOPERATIVE, DEFECTIVE):
        raise ValueError(f"Unknown preset: {preset}")
    opens_c = np.array([opens_with_c(m) for m in machines])
    majority = opens_c if preset == COOPERATIVE else ~opens_c
    if majority.all() or not majority.any():
        return np.full(n, 1 / n)
    x = np.where(majority, MAJORITY / majority.sum(), (1 - MAJORITY) / (~majority).sum())
    return x / x.sum()


# ---------- A and B: pairwise ----------

def pairwise(rounds: int = ROUNDS, machines: tuple[Machine, ...] = MACHINES) -> engine.Tournament:
    """Round robin with self-play, exact expected points per round (the existing engine)."""
    return engine.run_tournament(machines, engine.Rules(horizon="rounds", rounds=rounds, payoffs=PAYOFFS))


def pairwise_replicator(scores: np.ndarray, start: np.ndarray, generations: int) -> np.ndarray:
    """B: f_i = sum_j x_j s(i, j). Returns the path, shape (generations + 1, n)."""
    x = np.asarray(start, float) / np.sum(start)
    path = [x]
    for _ in range(generations):
        x = replicator_step(x, scores @ x)
        path.append(x)
    return np.array(path)


# ---------- C: aggregate anonymous game ----------

@dataclass(frozen=True)
class Tables:
    coop: np.ndarray        # (M, S) bool: state plays C
    start_cum: np.ndarray   # (M, S) cumulative start distribution
    step_cum: np.ndarray    # (M, 2, S, S) cumulative transitions; signal index 0 = C, 1 = D


def tables(machines: tuple[Machine, ...] = MACHINES) -> Tables:
    m, s = len(machines), max(mc.size for mc in machines)
    coop = np.zeros((m, s), bool)
    start = np.ones((m, s))
    step = np.ones((m, 2, s, s))

    def cum(row) -> np.ndarray:
        out = np.ones(s)
        c = np.cumsum(np.asarray(row, float))
        c[-1] = 1.0
        out[:len(c)] = c
        return out

    for i, mc in enumerate(machines):
        coop[i, :mc.size] = [o == C for o in mc.output]
        start[i] = cum(mc.start)
        for k in range(mc.size):
            step[i, 0, k] = cum(mc.on_c[k])
            step[i, 1, k] = cum(mc.on_d[k])
    return Tables(coop, start, step)


@dataclass(frozen=True)
class Generation:
    fitness: np.ndarray   # (seeds, M)
    actions: np.ndarray   # (seeds, rounds, M) bool, True = C
    share_c: np.ndarray   # (seeds, rounds): c_t
    signals: np.ndarray   # (seeds, rounds): signal seen before round t, True = C (round 1 is C)


def aggregate_generation(tab: Tables, x: np.ndarray, rounds: int, rngs: list[np.random.Generator]) -> Generation:
    """One generation of the anonymous game for every seed at once. x has shape (seeds, M)."""
    n_seeds, m = x.shape
    rows = np.arange(m)[None, :]
    u_start = np.stack([g.random(m) for g in rngs])
    u = np.stack([g.random((rounds, m)) for g in rngs])
    state = (u_start[..., None] > tab.start_cum[None]).sum(-1)
    total = np.zeros((n_seeds, m))
    actions = np.zeros((n_seeds, rounds, m), bool)
    share_c = np.zeros((n_seeds, rounds))
    signals = np.ones((n_seeds, rounds), bool)
    for t in range(rounds):
        act = tab.coop[rows, state]
        c = (x * act).sum(axis=1)
        total += stage_payoff(act, opponent_share(c, x, act))
        actions[:, t], share_c[:, t] = act, c
        nxt = c >= SIGNAL_THRESHOLD
        if t + 1 < rounds:
            signals[:, t + 1] = nxt
        cum = tab.step_cum[rows, np.where(nxt, 0, 1)[:, None], state]
        state = (u[:, t, :, None] > cum).sum(-1)
    return Generation(total / rounds, actions, share_c, signals)


@dataclass(frozen=True)
class AggregateRun:
    paths: np.ndarray      # (seeds, generations + 1, M)
    first: Generation      # generation 1, all seeds
    last: Generation       # last generation played, all seeds

    @property
    def path(self) -> np.ndarray:
        return self.paths.mean(axis=0)


def aggregate_replicator(start: np.ndarray, generations: int, rounds: int = ROUNDS,
                         seeds: tuple[int, ...] = SEEDS, machines: tuple[Machine, ...] = MACHINES) -> AggregateRun:
    tab = tables(machines)
    rngs = [np.random.default_rng(s) for s in seeds]
    x = np.tile(np.asarray(start, float) / np.sum(start), (len(seeds), 1))
    paths = [x]
    first = last = None
    for g in range(max(generations, 1)):
        gen = aggregate_generation(tab, x, rounds, rngs)
        if first is None:
            first = gen
        last = gen
        if g < generations:
            x = replicator_step(x, gen.fitness)
            paths.append(x)
    return AggregateRun(np.stack(paths, axis=1), first, last)


def machine_moves(machine: Machine, inputs: list[str], rng: np.random.Generator | None = None) -> list[str]:
    """Moves a machine makes when it observes `inputs` one after the other (first move from its start)."""
    from src.strategies import Player
    player = Player(machine, rng if rng is not None else np.random.default_rng(0))
    moves = [player.action()]
    for seen in inputs:
        player.observe(seen)
        moves.append(player.action())
    return moves


# ---------- comparison ----------

def ranks(values: np.ndarray) -> np.ndarray:
    """Rank 1 = largest; ties share the best rank."""
    return rankdata(-np.asarray(values, float), method="min").astype(int)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    return float(spearmanr(a, b).statistic)


def top(values: np.ndarray, k: int) -> set[int]:
    return set(np.argsort(-np.asarray(values, float), kind="stable")[:k].tolist())


@dataclass(frozen=True)
class Pair:
    left: str
    right: str
    rho: float
    same_winner: bool
    top3_overlap: int

    @property
    def winner_verdict(self) -> str:
        return "Same winner" if self.same_winner else "Different winner"

    @property
    def ranking_verdict(self) -> str:
        return "Ranking preserved" if self.rho >= RHO_PRESERVED else "Ranking changed"


@dataclass(frozen=True)
class Comparison:
    names: tuple[str, ...]
    values: dict[str, np.ndarray]
    pairs: tuple[Pair, ...]

    def winner(self, key: str) -> str:
        return self.names[int(np.argmax(self.values[key]))]

    def table(self) -> pd.DataFrame:
        a, b, c = (self.values[k] for k in ("A", "B", "C"))
        out = pd.DataFrame({
            "Machine": self.names,
            "A rank": ranks(a), "A points per round": a,
            "B rank": ranks(b), "B final share": b,
            "C rank": ranks(c), "C final share": c,
        })
        return out.sort_values(["A rank", "Machine"]).reset_index(drop=True)


def compare(score_a: np.ndarray, share_b: np.ndarray, share_c: np.ndarray,
            names: tuple[str, ...] = NAMES) -> Comparison:
    values = {"A": np.asarray(score_a, float), "B": np.asarray(share_b, float), "C": np.asarray(share_c, float)}
    pairs = []
    for left, right in (("A", "C"), ("A", "B"), ("B", "C")):
        u, v = values[left], values[right]
        pairs.append(Pair(left, right, spearman(u, v), int(np.argmax(u)) == int(np.argmax(v)),
                          len(top(u, 3) & top(v, 3))))
    return Comparison(tuple(names), values, tuple(pairs))


# ---------- text ----------

def extinction_text(path: np.ndarray, names: tuple[str, ...] | list[str], generations: int) -> str:
    """The Evolution page's sentence, written from the path."""
    names = list(names)
    end = path[-1]
    gone = sorted((g, names[k]) for k, g in enumerate(engine.extinction(path, EXTINCT)) if g is not None)
    alive = [names[k] for k in np.argsort(-end, kind="stable") if end[k] >= EXTINCT]
    if not alive:
        return f"After {generations} generations, no machine holds 1 % or more."
    leader = alive[0]
    text = f"After {generations} generations, **{leader}** is the largest group with {end[names.index(leader)]:.0%}."
    if len(alive) > 1:
        text += f" {len(alive)} machines still hold at least 1 %."
    if gone:
        text += " Practically extinct (below 1 %): " + ", ".join(f"{n} (generation {g})" for g, n in gone) + "."
    return text
