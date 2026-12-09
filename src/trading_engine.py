"""Illustrative trading demo: Axelrod machines as trading rules in a one-stock market with cash.

Pure module (no Streamlit). Market model after the Financial Economics Guide, UZH FS 2026, pp. 1-2:
one risky stock with supply 1, a riskless asset with gross return R_f, and a price that blends an
exogenous price with the crowd's clearing price (the impact blend, a modelling choice).

Timing. At date t every rule chooses lambda_t, its share of wealth in the stock, from the returns
R_0, ..., R_{t-1} (R_0 := R_f, so the first signal is "up", like the C that opens a match). The price
q_t and the wealths w_t then solve the clearing condition together (a linear fixed point), and
R_t = (D_t + q_t) / q_{t-1} becomes known. Rules cannot react to R_t at date t because R_t depends on
their own choice at date t through q_t.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

from src import market_engine
from src.strategies import BY_NAME, C, Machine

BANNER = "Illustrative demo. Not the thesis simulation. Parameters are reduced for speed."

# ---------- demo parameters ----------
SEED = 42
PATHS = 200
PERIODS = 100
R_F = 1.0002              # gross risk-free return per period (daily-equivalent)
D_BAR = 0.0002            # dividend scale: D_t = D_BAR * exp(sigma * z_t)
SIGMA = 0.10
Q_EXO = D_BAR / (R_F - 1.0)   # exogenous price: the Gordon price of the dividend D_BAR (= 1)
EPSILONS = (0.0, 0.1, 0.5)
LOOKBACK = 3              # the demo's momentum rule
LOOKBACKS = (1, 3, 12)
SIGMAS = (0.05, 0.10, 0.20)
GRUDGER_LOSS = 0.05       # cumulative excess log return that sends Grudger to cash for good
TOL = 1e-9
SE_MULT = 2.0

EQUAL = "Equal"
STOCK_HEAVY = "60 % in stock"
CASH_HEAVY = "60 % in cash"
COMPOSITIONS = (EQUAL, STOCK_HEAVY, CASH_HEAVY)
MAJORITY = 0.6

BUY_AND_HOLD = "Always Cooperate"
MOMENTUM_RULES = ("Tit for Tat", "momentum")


# ---------- rules ----------

@dataclass(frozen=True)
class Rule:
    name: str
    kind: str                       # "machine", "momentum" or "grudger"
    machine: Machine | None = None
    lookback: int = 1
    loss: float = GRUDGER_LOSS

    @property
    def first_in(self) -> float:
        """Probability that the rule starts in the stock."""
        if self.kind == "machine":
            return market_engine.first_move_coop(self.machine)
        return 1.0


def machine_rule(name: str) -> Rule:
    return Rule(name, "machine", BY_NAME[name].machine)


def momentum_rule(lookback: int) -> Rule:
    return Rule(f"Momentum (L = {lookback})", "momentum", lookback=lookback)


def demo_rules(lookback: int = LOOKBACK) -> tuple[Rule, ...]:
    return (
        machine_rule("Always Cooperate"),
        machine_rule("Always Defect"),
        machine_rule("Tit for Tat"),
        machine_rule("Tit for Two Tats"),
        Rule("Grudger", "grudger"),
        machine_rule("Random"),
        momentum_rule(lookback),
    )


MAPPING = [
    ("Always Cooperate", "Buy and hold: always in the stock", ""),
    ("Always Defect", "Always in cash", ""),
    ("Tit for Tat", "In if last period's return was at least R_f", "The momentum rule with L = 1."),
    ("Tit for Two Tats", "Out only after two consecutive down periods", ""),
    ("Grudger", "In until the cumulative loss crosses a threshold, then cash for good",
     f"Threshold: cumulative excess log return of {-GRUDGER_LOSS:.0%}. Axelrod's Grudger leaves after the "
     "first defection; the trading version waits for a larger loss."),
    ("Random", "In with probability 0.5 each period, seeded", f"Seed {SEED}."),
]
UNMAPPED = ["Joss", "Tester", "Davis", "Escalator", "Handshake", "Mood Swing", "Alternator", "Contrarian",
            "Win-Stay Lose-Shift", "Generous Tit for Tat", "Suspicious Tit for Tat", "Grofman", "Two Tits for Tat"]


def starting_shares(rules: tuple[Rule, ...], composition: str = EQUAL) -> np.ndarray:
    n = len(rules)
    if composition == EQUAL:
        return np.full(n, 1 / n)
    starts_in = np.array([r.first_in >= 0.5 for r in rules])
    group = starts_in if composition == STOCK_HEAVY else ~starts_in
    if composition not in (STOCK_HEAVY, CASH_HEAVY):
        raise ValueError(composition)
    if group.all() or not group.any():
        return np.full(n, 1 / n)
    x = np.where(group, MAJORITY / group.sum(), (1 - MAJORITY) / (~group).sum())
    return x / x.sum()


def momentum_signal(excess: np.ndarray, lookback: int) -> np.ndarray:
    """1 if the sum of the last L excess returns is at least 0. `excess` has shape (paths, history)."""
    return (excess[:, -lookback:].sum(axis=1) >= 0).astype(float)


# ---------- market formulas ----------

def clearing_price(lam: np.ndarray, w: np.ndarray) -> np.ndarray:
    """q = sum_i lambda^i w^i (supply 1)."""
    return np.sum(np.asarray(lam) * np.asarray(w), axis=-1)


def impact_price(q_exo: float, lam: np.ndarray, w: np.ndarray, eps: float) -> np.ndarray:
    """q = (1 - eps) q_exo + eps sum_i lambda^i w^i."""
    return (1 - eps) * q_exo + eps * clearing_price(lam, w)


def wealth_update(w: np.ndarray, lam: np.ndarray, dividend, q_new, q_old, r_f: float = R_F) -> np.ndarray:
    """w' = R_f (1 - lambda) w + (D' + q') / q * lambda w."""
    d, qn, qo = (np.asarray(v, float)[..., None] for v in (dividend, q_new, q_old))
    return r_f * (1 - lam) * w + (d + qn) / qo * lam * w


def portfolio_return(lam, stock_return, r_f: float = R_F):
    return r_f * (1 - np.asarray(lam)) + np.asarray(lam) * stock_return


def solve_price(w_old, lam_old, lam_new, dividend, q_old, eps: float, q_exo: float = Q_EXO, r_f: float = R_F):
    """Price q_t that clears the blended market together with the wealths it creates.

    q = (1 - eps) q_exo + eps sum_i lam_new_i w_i(q), and w_i(q) is linear in q, so
    q = ((1 - eps) q_exo + eps a) / (1 - eps b).
    """
    held = lam_old * w_old
    a = np.sum(lam_new * (r_f * (1 - lam_old) * w_old + dividend[:, None] / q_old[:, None] * held), axis=-1)
    b = np.sum(lam_new * held, axis=-1) / q_old
    return ((1 - eps) * q_exo + eps * a) / (1 - eps * b)


# ---------- simulation ----------

@dataclass(frozen=True)
class Config:
    eps: float = 0.0
    sigma: float = SIGMA
    lookback: int = LOOKBACK
    composition: str = EQUAL
    paths: int = PATHS
    periods: int = PERIODS
    seed: int = SEED


@dataclass(frozen=True)
class Run:
    config: Config
    names: tuple[str, ...]
    lam: np.ndarray      # (P, T+1, N) share in the stock chosen at each date
    w: np.ndarray        # (P, T+1, N) wealth
    q: np.ndarray        # (P, T+1) price
    R: np.ndarray        # (P, T+1) gross stock return, R[:, 0] = R_f
    D: np.ndarray        # (P, T+1) dividends, D[:, 0] unused

    @property
    def shares(self) -> np.ndarray:
        return self.w / self.w.sum(axis=-1, keepdims=True)


Update = Callable[..., np.ndarray]


def simulate(config: Config = Config(), rules: tuple[Rule, ...] | None = None,
             update: Update = wealth_update) -> Run:
    rules = rules if rules is not None else demo_rules(config.lookback)
    P, T, N = config.paths, config.periods, len(rules)
    rng = np.random.default_rng(config.seed)
    z = rng.standard_normal((P, T + 1))
    coins = rng.random((P, T + 1, N))
    D = D_BAR * np.exp(config.sigma * z)

    machines = [i for i, r in enumerate(rules) if r.kind == "machine"]
    tab = market_engine.tables(tuple(rules[i].machine for i in machines)) if machines else None
    mrows = np.arange(len(machines))[None, :]

    lam = np.zeros((P, T + 1, N))
    w = np.zeros((P, T + 1, N))
    q = np.zeros((P, T + 1))
    R = np.full((P, T + 1), R_F)
    gone = np.zeros((P, N), bool)          # Grudger in cash for good
    state = None

    def decide(t: int) -> np.ndarray:
        nonlocal state
        out = np.zeros((P, N))
        excess = R[:, :t] - R_F            # R_0 .. R_{t-1}, arithmetic excess as in the momentum formula
        if machines:
            u = coins[:, t, machines]
            if t == 0:
                state = (u[..., None] > tab.start_cum[None]).sum(-1)
            else:
                up = R[:, t - 1] >= R_F
                cum = tab.step_cum[mrows, np.where(up, 0, 1)[:, None], state]
                state = (u[..., None] > cum).sum(-1)
            out[:, machines] = tab.coop[mrows, state]
        for i, r in enumerate(rules):
            if r.kind == "momentum":
                out[:, i] = 1.0 if t == 0 else momentum_signal(excess, r.lookback)
            elif r.kind == "grudger":
                if t > 0:
                    gone[:, i] |= np.log(R[:, :t] / R_F).sum(axis=1) <= -r.loss
                out[:, i] = (~gone[:, i]).astype(float)
        return out

    w[:, 0] = starting_shares(rules, config.composition) * Q_EXO
    lam[:, 0] = decide(0)
    q[:, 0] = impact_price(Q_EXO, lam[:, 0], w[:, 0], config.eps)
    for t in range(1, T + 1):
        lam[:, t] = decide(t)
        q[:, t] = solve_price(w[:, t - 1], lam[:, t - 1], lam[:, t], D[:, t], q[:, t - 1], config.eps)
        w[:, t] = update(w[:, t - 1], lam[:, t - 1], D[:, t], q[:, t], q[:, t - 1], R_F)
        R[:, t] = (D[:, t] + q[:, t]) / q[:, t - 1]
    return Run(config, tuple(r.name for r in rules), lam, w, q, R, D)


# ---------- growth rates and validation ----------

@dataclass(frozen=True)
class Growth:
    names: tuple[str, ...]
    per_path: np.ndarray     # (P, N): mean over time of ln(R^i_t / R^M_t)

    @property
    def mean(self) -> np.ndarray:
        return self.per_path.mean(axis=0)

    @property
    def se(self) -> np.ndarray:
        return self.per_path.std(axis=0, ddof=1) / np.sqrt(self.per_path.shape[0])

    def index(self, name: str) -> int:
        return self.names.index(name)


def growth(run: Run) -> Growth:
    """g(lambda^i, lambda^M): average log growth of each rule's wealth relative to total wealth."""
    gross = run.w[:, 1:] / run.w[:, :-1]
    market = run.w[:, 1:].sum(-1) / run.w[:, :-1].sum(-1)
    return Growth(run.names, np.log(gross / market[..., None]).mean(axis=1))


def market_growth(run: Run) -> np.ndarray:
    """g(lambda^M, lambda^M) per path: the market portfolio's formula return against realized total wealth."""
    s = run.shares[:, :-1]
    lam_m = (s * run.lam[:, :-1]).sum(-1)
    stock = (run.D[:, 1:] + run.q[:, 1:]) / run.q[:, :-1]
    formula = portfolio_return(lam_m, stock)
    realized = run.w[:, 1:].sum(-1) / run.w[:, :-1].sum(-1)
    return np.log(formula / realized).mean(axis=1)


@dataclass(frozen=True)
class Check:
    name: str
    value: float
    passed: bool
    note: str


@dataclass(frozen=True)
class Validation:
    zero_sum: Check
    market: Check
    efficient: Check | None = None

    @property
    def passed(self) -> bool:
        return self.zero_sum.passed and self.market.passed


def zero_sum_check(run: Run, g: Growth) -> Check:
    s = run.shares.mean(axis=(0, 1))
    finite = bool(np.isfinite(run.w).all() and np.isfinite(g.per_path).all())
    normed = bool(np.allclose(run.shares.sum(-1), 1.0, atol=TOL))
    gbar = s @ g.mean
    value = float(abs(s @ (g.mean - gbar))) if finite else float("nan")
    ok = finite and normed and value < TOL
    return Check("Zero-sum", value, ok, "|Σ s_i α_i| with α_i = g_i − ḡ, ḡ = Σ s_j g_j")


def market_check(run: Run) -> Check:
    gm = market_growth(run)
    value = float(np.max(np.abs(gm))) if np.isfinite(gm).all() else float("nan")
    return Check("Market-portfolio growth", value, bool(value < TOL),
                 "max over paths of |g(λ^M, λ^M)|")


def efficient_check(run0: Run) -> Check:
    g = growth(run0)
    above = int(np.sum(g.mean > SE_MULT * g.se))
    return Check("Efficient benchmark (ε = 0)", float(above), above == 0,
                 f"rules with mean growth more than {SE_MULT:g} standard errors above zero")


def validate(run: Run, run_eps0: Run | None = None) -> Validation:
    g = growth(run)
    return Validation(zero_sum_check(run, g), market_check(run),
                      efficient_check(run_eps0 if run_eps0 is not None else run) if (
                          run_eps0 is not None or run.config.eps == 0) else None)


# ---------- hypotheses ----------

def h1(run0: Run) -> tuple[bool, int]:
    """H1: with no impact, no rule has positive mean growth beyond sampling error."""
    g = growth(run0)
    above = int(np.sum(g.mean > SE_MULT * g.se))
    return above == 0, above


def h2(run: Run) -> list[tuple[str, float, float, bool]]:
    """H2: with impact, momentum rules grow faster than buy and hold. Paired difference across paths."""
    g = growth(run)
    bh = g.per_path[:, g.index(BUY_AND_HOLD)]
    out = []
    for i, name in enumerate(g.names):
        if name == "Tit for Tat" or name.startswith("Momentum"):
            diff = g.per_path[:, i] - bh
            mean, se = diff.mean(), diff.std(ddof=1) / np.sqrt(len(diff))
            out.append((name, float(mean), float(se), bool(mean > SE_MULT * se)))
    return out
