"""Evolutionary finance: the Evans-Hens-Schenk-Hoppé market model.

Strategies split their wealth over K assets (portfolio weights lambda^i, a share lambda0 is consumed).
Prices clear the market,   q_k,t = sum_i lambda^i_k,t w^i_t,
and wealth grows with dividends and prices,
   w^i_t+1 = sum_k (D_k,t+1 + q_k,t+1) * lambda^i_k,t w^i_t / q_k,t.
Since q_t+1 depends on w_t+1, each step solves the linear system (I - Theta Lambda) w = Theta D,
with Theta the share of every firm each strategy holds.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np

ASSETS = ["Steady", "Cyclical", "Moonshot"]
# Dividends per state (rows: states, columns: assets). The total is the same in every state,
# so only relative dividends matter, as in the lecture.
STATES = np.array([
    [1.0, 1.6, 0.4],   # boom
    [1.0, 1.0, 1.0],   # normal
    [1.0, 0.4, 1.6],   # breakthrough
    [1.2, 0.8, 1.0],   # recession
])
PROBS = np.array([0.3, 0.3, 0.1, 0.3])
LAMBDA0 = 0.1
# Growth of the total dividend per state. Relative wealth does not depend on it (the model is homogeneous
# in D), it only sets the level of the market: an index with roughly S&P 500-like annual returns.
GROWTH = np.array([1.10, 1.00, 1.15, 0.80])


def relative_dividends() -> np.ndarray:
    return STATES / STATES.sum(axis=1, keepdims=True)


def expected_relative_dividends() -> np.ndarray:
    return PROBS @ relative_dividends()


@dataclass
class Market:
    q: np.ndarray          # current prices (market capitalisations)
    q_prev: np.ndarray     # last period's prices
    d_last: np.ndarray     # last relative dividends
    t: int = 0


Rule = Callable[[Market], np.ndarray]


@dataclass(frozen=True)
class Strategy:
    name: str
    short: str
    tagline: str
    rule: Rule = field(compare=False)
    adaptive: bool = False


def _fixed(weights) -> Rule:
    w = np.asarray(weights, float)
    w = w / w.sum()
    return lambda m: w


def _market(m: Market) -> np.ndarray:
    return m.q / m.q.sum()


def _momentum(m: Market) -> np.ndarray:
    growth = m.q / m.q_prev
    w = (m.q / m.q.sum()) * growth ** 4
    return w / w.sum()


def _value(m: Market) -> np.ndarray:
    # buys what is cheap relative to its expected dividend
    w = expected_relative_dividends() * (expected_relative_dividends() / (m.q / m.q.sum())) ** 2
    return w / w.sum()


def _contrarian(m: Market) -> np.ndarray:
    w = (m.q / m.q.sum()) * (m.q_prev / m.q) ** 6
    return w / w.sum()


def _hype(m: Market) -> np.ndarray:
    # piles into whatever paid the highest dividend last period
    w = (m.q / m.q.sum()) * np.exp(8 * (m.d_last - m.d_last.mean()))
    return w / w.sum()


ERD = expected_relative_dividends()
STRATEGIES = [
    Strategy("Expected Relative Dividends", "λ*", "Invests in proportion to expected relative dividends",
             _fixed(ERD)),
    Strategy("Equal Weights", "1/N", "Splits its wealth equally", _fixed(np.ones(len(ASSETS)))),
    Strategy("Index (Buy & Hold)", "MKT", "Holds the market portfolio", _market, adaptive=True),
    Strategy("Momentum", "MOM", "Buys what just went up", _momentum, adaptive=True),
    Strategy("Contrarian", "CON", "Buys what just went down", _contrarian, adaptive=True),
    Strategy("Value", "VAL", "Buys what is cheap relative to its dividends", _value, adaptive=True),
    Strategy("Hype", "HYPE", "Piles into last period's dividend winner", _hype, adaptive=True),
    Strategy("Moonshot Gambler", "YOLO", "Bets most of its wealth on the Moonshot", _fixed([0.1, 0.1, 0.8])),
    Strategy("Safe Haven", "SAFE", "Hides in the Steady firm", _fixed([0.8, 0.1, 0.1])),
]
BY_NAME = {s.name: s for s in STRATEGIES}
NAMES = [s.name for s in STRATEGIES]


def simulate(strategies: list[Strategy], shares, periods: int, seed: int = 0,
             states: np.ndarray | None = None, market: list | None = None, hold: bool = False) -> np.ndarray:
    """Relative wealth of every strategy, shape (periods + 1, I). If `market` is a list, the market
    portfolio q / sum(q) of every period is appended to it. With `hold`, wealth shares are reset to
    `shares` after every period (the impact test: the strategy keeps a fixed weight in the market), and
    row t + 1 holds the shares reached from the reset shares in period t."""
    rng = np.random.default_rng(seed)
    if states is None:
        states = rng.choice(len(PROBS), size=periods, p=PROBS)
    I, K = len(strategies), len(ASSETS)
    total_div = STATES.sum(axis=1)[0]
    w = np.asarray(shares, float)
    w = w / w.sum() * total_div / LAMBDA0
    m = Market(q=np.ones(K), q_prev=np.ones(K), d_last=ERD.copy())
    lam = np.column_stack([s.rule(m) for s in strategies]) * (1 - LAMBDA0)   # K x I
    m.q = lam @ w
    m.q_prev = m.q.copy()
    index = np.array([st.rule is _market for st in strategies])
    path = np.empty((periods + 1, I))
    path[0] = w / w.sum()
    if market is not None:
        market.append(m.q / m.q.sum())
    for t, s in enumerate(states):
        theta = lam * w / m.q[:, None]                     # K x I: share of firm k held by strategy i
        D = STATES[s]
        lam_next = np.column_stack([st.rule(m) for st in strategies]) * (1 - LAMBDA0)
        w = np.linalg.solve(np.eye(I) - theta.T @ lam_next, theta.T @ D)
        if index.any() and not index.all():
            # buy and hold: the index holds today's market portfolio, a fixed point with today's prices
            for _ in range(60):
                others = lam_next[:, ~index] @ w[~index] / w[~index].sum()
                lam_next[:, index] = others[:, None]
                w_new = np.linalg.solve(np.eye(I) - theta.T @ lam_next, theta.T @ D)
                done = np.abs(w_new - w).max() < 1e-13 * w.sum()
                w = w_new
                if done:
                    break
        w = np.maximum(w, 1e-300)
        m.q_prev, m.q, m.d_last, m.t = m.q, lam_next @ w, D / D.sum(), t + 1
        lam = lam_next
        path[t + 1] = w / w.sum()
        if hold:
            w = path[0] * w.sum()
            m.q = lam @ w
        if market is not None:
            market.append(m.q / m.q.sum())
    return path


def index_returns(states: np.ndarray) -> np.ndarray:
    """Total return of the whole market (prices plus dividends) in each period."""
    return GROWTH[states] / (1 - LAMBDA0) - 1


def strategy_returns(path: np.ndarray, states: np.ndarray) -> np.ndarray:
    """Total return of every strategy per period: its relative growth times the market's return."""
    return path[1:] / path[:-1] * (1 + index_returns(states))[:, None] - 1


def held_growth(path: np.ndarray, burn: int = 30) -> np.ndarray:
    """Average one-period log growth of relative wealth when shares are held fixed (simulate(hold=True))."""
    return np.log(np.maximum(path[1 + burn:], 1e-300) / path[0]).mean(axis=0)


def growth_rate(path: np.ndarray, burn: int = 50) -> np.ndarray:
    """Average log growth of relative wealth per period, after a burn-in."""
    logs = np.log(np.maximum(path, 1e-300))
    return (logs[-1] - logs[burn]) / (len(path) - 1 - burn)


# ---------------------------------------------------------------- interactions between strategies
RELATIONS = {
    # (effect of j on i, effect of i on j) -> name
    "Mutualism": ("Symbiose", "+ / +", "Both grow faster when the other is in the market."),
    "Competition": ("Konkurrenz", "− / −", "Each slows the other down."),
    "Predator–prey": ("Räuber–Beute", "+ / −", "One feeds on the other: it gains, the other loses."),
    "Commensalism": ("Kommensalismus", "+ / 0", "One gains, the other does not notice."),
    "Amensalism": ("Amensalismus", "− / 0", "One is hurt, the other does not notice."),
    "Neutralism": ("Neutralismus", "0 / 0", "Neither affects the other."),
}
THRESHOLD = 0.5e-4   # effects below half a basis point per period count as 0


BACKGROUND = "Equal Weights"


def effects(strategies: list[Strategy], periods: int = 300, seeds: int = 6, share: float = 0.25) -> np.ndarray:
    """E[s, i, j]: how much strategy j changes strategy i's growth rate, in random history s.

    Both enter a market of passive equal-weight investors (wealth 1) with wealth `share` each; i's growth
    rate is compared with the market where i enters alone."""
    bg = BY_NAME[BACKGROUND]
    n = len(strategies)
    out = np.zeros((seeds, n, n))
    for s in range(seeds):
        states = np.random.default_rng(1000 + s).choice(len(PROBS), size=periods, p=PROBS)
        alone = [growth_rate(simulate([bg, x], [1, share], periods, states=states), 30)[1] for x in strategies]
        for i in range(n):
            for j in range(n):
                if i != j:
                    g = growth_rate(simulate([bg, strategies[i], strategies[j]], [1, share, share], periods,
                                             states=states), 30)
                    out[s, i, j] = g[1] - alone[i]
    return out


def sign(effect: np.ndarray) -> np.ndarray:
    """Sign of the mean effect; 0 when it is small or the histories disagree."""
    mean = effect.mean(axis=0)
    agree = (np.sign(effect) == np.sign(mean)).mean(axis=0)
    return np.where((np.abs(mean) < THRESHOLD) | (agree < 0.8), 0, np.sign(mean)).astype(int)


def classify(a: int, b: int) -> tuple[str, int]:
    """Relation between i and j from (effect of j on i, effect of i on j). The int says who benefits
    (+1: i, -1: j, 0: symmetric)."""
    if a > 0 and b > 0:
        return "Mutualism", 0
    if a < 0 and b < 0:
        return "Competition", 0
    if a * b < 0:
        return "Predator–prey", 1 if a > 0 else -1
    if a == b == 0:
        return "Neutralism", 0
    if a > 0 or b > 0:
        return "Commensalism", 1 if a > 0 else -1
    return "Amensalism", -1 if a < 0 else 1


# ---------------------------------------------------------------- impact test and the crowding dilemma
EPS = np.array([0.002, 0.01, 0.02, 0.04, 0.06, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5])
MARKETS = {"Passive investors (1/N)": ["Equal Weights"], "Everyone": None}


def impact_curve(strategy: Strategy, market: list[Strategy], eps=EPS, periods: int = 300,
                 seeds: int = 4) -> np.ndarray:
    """g(lambda^i, q + eps lambda^i): growth rate of the strategy when it holds a fixed share eps of all
    wealth, the rest split equally over `market`. eps -> 0 is the back-test."""
    out = np.zeros((seeds, len(eps)))
    for s in range(seeds):
        states = np.random.default_rng(2000 + s).choice(len(PROBS), size=periods, p=PROBS)
        for k, e in enumerate(eps):
            shares = [(1 - e) / len(market)] * len(market) + [e]
            path = simulate(list(market) + [strategy], shares, periods, states=states, hold=True)
            out[s, k] = held_growth(path)[-1]
    return out.mean(axis=0)


def crowding_game(eps: np.ndarray, g: np.ndarray, grid: int = 400):
    """Two managers run the same strategy with sizes x, y and earn x * g(x + y). Returns the sizes of the
    cooperative outcome (half the joint optimum) and of the Nash equilibrium, and the payoff function."""
    xs = np.linspace(0, eps[-1] / 2, grid)      # two managers together stay on the measured curve
    gi = lambda total: np.interp(total, np.r_[0, eps], np.r_[g[0], g])
    profit = lambda x, y: x * gi(x + y)
    totals = np.linspace(0, eps[-1], grid)
    joint = totals[np.argmax(totals * gi(totals))]
    coop = joint / 2
    y = coop
    for _ in range(200):                      # best-response iteration to the symmetric equilibrium
        best = xs[np.argmax(profit(xs, y))]
        if abs(best - y) < 1e-9:
            break
        y = 0.5 * y + 0.5 * best
    return coop, y, profit


def classify_game(T: float, R: float, P: float, S: float) -> str:
    if T > R > P > S:
        return "Prisoner's Dilemma"
    if T > R > S > P:
        return "Chicken"
    if R > T and P > S:
        return "Stag Hunt"
    if R > T and S > P:
        return "Harmony"
    if T > P > R:
        return "Deadlock"
    return "Other"


def round_robin(strategies: list[Strategy], periods: int = 300, seeds: int = 6, share: float = 0.25) -> np.ndarray:
    """U[i, j]: growth rate of a manager running i against a manager running j, both with `share` of the
    wealth of a market of passive equal-weight investors. Axelrod's duels, in a market."""
    bg = BY_NAME[BACKGROUND]
    n = len(strategies)
    out = np.zeros((seeds, n, n))
    for s in range(seeds):
        states = np.random.default_rng(1000 + s).choice(len(PROBS), size=periods, p=PROBS)
        for i in range(n):
            for j in range(n):
                g = growth_rate(simulate([bg, strategies[i], strategies[j]], [1, share, share], periods,
                                         states=states), 30)
                out[s, i, j] = g[1]
    return out.mean(axis=0)
