from __future__ import annotations

import streamlit as st

from src import engine
from src.strategies import BY_NAME, NAMES, Machine

KEEP = "keep_"
PICK = KEEP + "pick_"
HORIZONS = {"rounds": "Fixed number of rounds", "discounted": "Random end (continuation w)",
            "limit": "Infinitely long (limit of means)"}

DEFAULTS = {
    KEEP + "horizon": "rounds",
    KEEP + "rounds": 200,
    KEEP + "w": 0.99,
    KEEP + "tremble": 0,
    KEEP + "error": 0,
    KEEP + "T": 5.0,
    KEEP + "R": 3.0,
    KEEP + "P": 1.0,
    KEEP + "S": 0.0,
    KEEP + "generations": 100,
    KEEP + "majority": "Nobody (equal shares)",
    KEEP + "majority_share": 90,
}


def init() -> None:
    for key in list(st.session_state):
        if isinstance(key, str) and key.startswith(KEEP):
            st.session_state[key] = st.session_state[key]
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)
    for name in NAMES:
        st.session_state.setdefault(PICK + name, True)


def lineup() -> tuple[Machine, ...]:
    return tuple(BY_NAME[name].machine for name in NAMES if st.session_state.get(PICK + name))


def payoffs() -> engine.Payoffs:
    s = st.session_state
    return engine.Payoffs(float(s[KEEP + "T"]), float(s[KEEP + "R"]), float(s[KEEP + "P"]), float(s[KEEP + "S"]))


def rules() -> engine.Rules:
    s = st.session_state
    return engine.Rules(
        horizon=s[KEEP + "horizon"], rounds=int(s[KEEP + "rounds"]), w=float(s[KEEP + "w"]),
        tremble=s[KEEP + "tremble"] / 100, error=s[KEEP + "error"] / 100, payoffs=payoffs(),
    )


@st.cache_data(show_spinner=False, max_entries=64)
def tournament(machines: tuple[Machine, ...], rules: engine.Rules = engine.Rules()) -> engine.Tournament:
    return engine.run_tournament(machines, rules)


def current_tournament() -> engine.Tournament:
    return tournament(lineup(), rules())


# ---------- Evolutionary finance: pairwise vs aggregate (src/market_engine.py) ----------

@st.cache_data(show_spinner=False, max_entries=8)
def market_pairwise(rounds: int) -> engine.Tournament:
    from src import market_engine as me
    return me.pairwise(rounds)


@st.cache_data(show_spinner=False, max_entries=16)
def market_runs(preset: str, generations: int, rounds: int):
    """Returns (A scores, B path, C run) for one setting. Every argument is part of the cache key."""
    from src import market_engine as me
    start = me.starting_shares(preset)
    a = market_pairwise(rounds)
    b = me.pairwise_replicator(a.scores, start, generations)
    c = me.aggregate_replicator(start, generations, rounds)
    return a.mean_scores(), b, c


# ---------- Evolutionary finance: trading demo (src/trading_engine.py) ----------

@st.cache_data(show_spinner=False, max_entries=64)
def trading_run(eps: float, sigma: float, lookback: int, composition: str, paths: int, periods: int, seed: int):
    """One seeded demo run. Every parameter is part of the cache key."""
    from src import trading_engine as te
    return te.simulate(te.Config(eps, sigma, lookback, composition, paths, periods, seed))


def trading_demo(eps: float, sigma: float | None = None, lookback: int | None = None, composition: str | None = None):
    from src import trading_engine as te
    return trading_run(float(eps), float(te.SIGMA if sigma is None else sigma),
                       int(te.LOOKBACK if lookback is None else lookback), composition or te.EQUAL,
                       te.PATHS, te.PERIODS, te.SEED)
