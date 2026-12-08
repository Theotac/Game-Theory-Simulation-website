from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from src.collusion.market import Market


@dataclass(frozen=True)
class Friction:
    delay: int = 0
    rho: float = 1.0

    def label(self) -> str:
        parts = []
        if self.delay:
            parts.append(f"delay {self.delay}")
        if self.rho < 1:
            parts.append(f"seen {self.rho:.0%} of the time")
        return ", ".join(parts) or "perfect observation"


@dataclass(frozen=True)
class Params:
    alpha: float = 0.15
    delta: float = 0.95
    beta: float = 4e-6
    stable: int = 100_000
    max_periods: int = 3_000_000


@dataclass
class Sessions:
    market: Market
    friction: Friction
    params: Params
    Q: np.ndarray
    own: np.ndarray
    view: np.ndarray
    history: np.ndarray
    periods: np.ndarray
    converged: np.ndarray
    trace: np.ndarray | None = None

    @property
    def size(self) -> int:
        return self.Q.shape[0]

    def state(self) -> np.ndarray:
        return self.own * self.market.m + self.view

    def policy(self) -> np.ndarray:
        return self.Q.argmax(axis=3)


class Observer:
    def __init__(self, friction: Friction, history: np.ndarray, view: np.ndarray, rng: np.random.Generator):
        self.friction = friction
        self.history = history
        self.view = view
        self.rng = rng

    def push(self, actions: np.ndarray) -> np.ndarray:
        d = self.friction.delay
        if d:
            self.history[:, :, 1:] = self.history[:, :, :-1]
            self.history[:, :, 0] = actions
            rival_seen = self.history[:, ::-1, d]
        else:
            rival_seen = actions[:, ::-1]
        if self.friction.rho < 1:
            seen = self.rng.random(rival_seen.shape) < self.friction.rho
            self.view = np.where(seen, rival_seen, self.view)
        else:
            self.view = rival_seen.copy()
        return self.view


def initial_q(market: Market, delta: float) -> np.ndarray:
    return market.profits.mean(axis=1) / (1 - delta)


def train(market: Market, friction: Friction, params: Params, sessions: int, seed: int = 0,
          progress=None, trace_every: int = 10_000) -> Sessions:
    rng = np.random.default_rng(seed)
    m, S = market.m, sessions
    q0 = initial_q(market, params.delta)
    Q = np.broadcast_to(q0, (S, 2, m * m, m)).copy()
    own = rng.integers(0, m, size=(S, 2))
    history = np.broadcast_to(own[:, :, None], (S, 2, friction.delay + 1)).copy()
    observer = Observer(friction, history, own[:, ::-1].copy(), rng)
    profits = market.profits
    agents = np.arange(2)[None, :]
    rows = np.arange(S)[:, None]
    stable = np.zeros((S, 2), dtype=np.int64)
    converged = np.zeros(S, dtype=bool)
    periods = np.zeros(S, dtype=np.int64)
    alpha, delta = params.alpha, params.delta
    state = own * m + observer.view
    trace, window = [], np.zeros(2)
    t = 0
    while t < params.max_periods and not converged.all():
        eps = np.exp(-params.beta * t)
        q_now = Q[rows, agents, state]
        greedy = q_now.argmax(axis=2)
        explore = rng.random((S, 2)) < eps
        action = np.where(explore, rng.integers(0, m, size=(S, 2)), greedy)
        reward = np.stack([profits[action[:, 0], action[:, 1]], profits[action[:, 1], action[:, 0]]], axis=1)
        view = observer.push(action)
        nxt = action * m + view
        target = reward + delta * Q[rows, agents, nxt].max(axis=2)
        old = Q[rows, agents, state, action]
        active = ~converged[:, None]
        Q[rows, agents, state, action] = np.where(active, old + alpha * (target - old), old)
        changed = Q[rows, agents, state].argmax(axis=2) != greedy
        stable = np.where(changed, 0, stable + 1)
        newly = (stable >= params.stable).all(axis=1) & ~converged
        periods[newly] = t + 1
        converged |= newly
        state = nxt
        t += 1
        window += (market.grid[action].mean(), reward.mean())
        if t % trace_every == 0:
            trace.append((t, *(window / trace_every), eps, converged.mean()))
            window[:] = 0
        if progress is not None and t % 20_000 == 0:
            progress(t, converged.mean())
    periods[~converged] = t
    return Sessions(market, friction, params, Q, state // m, state % m, observer.history, periods, converged,
                    np.array(trace))


@dataclass(frozen=True)
class Play:
    prices: np.ndarray
    profits: np.ndarray


def play_greedy(s: Sessions, periods: int, rng: np.random.Generator, force: dict[int, np.ndarray] | None = None,
                start: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None) -> tuple[Play, tuple]:
    m = s.market.m
    own, view, history = start if start is not None else (s.own.copy(), s.view.copy(), s.history.copy())
    observer = Observer(s.friction, history.copy(), view.copy(), rng)
    policy = s.policy()
    S = policy.shape[0]
    rows = np.arange(S)[:, None]
    agents = np.arange(2)[None, :]
    state = own * m + observer.view
    actions = np.empty((periods, S, 2), dtype=np.int64)
    for t in range(periods):
        a = policy[rows, agents, state]
        if force and t in force:
            a = a.copy()
            a[:, 0] = force[t](a)
        actions[t] = a
        view = observer.push(a)
        state = a * m + view
    profits = np.stack([s.market.profits[actions[..., 0], actions[..., 1]],
                        s.market.profits[actions[..., 1], actions[..., 0]]], axis=-1)
    end = (state // m, observer.view.copy(), observer.history.copy())
    return Play(s.market.grid[actions], profits), end


def replicate(s: Sessions, times: int) -> Sessions:
    rep = lambda x: np.repeat(x, times, axis=0)
    return Sessions(s.market, s.friction, s.params, rep(s.Q), rep(s.own), rep(s.view), rep(s.history),
                    rep(s.periods), rep(s.converged), s.trace)
