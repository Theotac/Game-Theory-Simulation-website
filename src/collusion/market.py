from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property

import numpy as np


@dataclass(frozen=True)
class Market:
    c: float = 1.0
    a: float = 2.0
    a0: float = 0.0
    mu: float = 0.25
    m: int = 15
    xi: float = 0.1

    def demand(self, p_own, p_rival):
        own = np.exp((self.a - np.asarray(p_own, float)) / self.mu)
        rival = np.exp((self.a - np.asarray(p_rival, float)) / self.mu)
        return own / (own + rival + np.exp(self.a0 / self.mu))

    def profit(self, p_own, p_rival):
        return (np.asarray(p_own, float) - self.c) * self.demand(p_own, p_rival)

    @cached_property
    def nash(self) -> float:
        p = self.c + self.mu
        for _ in range(10_000):
            q = self.demand(p, p)
            new = self.c + self.mu / (1 - q)
            if abs(new - p) < 1e-14:
                break
            p = new
        return float(p)

    @cached_property
    def monopoly(self) -> float:
        lo, hi = self.c, self.c + 10 * self.mu + abs(self.a - self.c) * 2
        for _ in range(200):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if self.profit(m1, m1) < self.profit(m2, m2):
                lo = m1
            else:
                hi = m2
        return float((lo + hi) / 2)

    @cached_property
    def pi_nash(self) -> float:
        return float(self.profit(self.nash, self.nash))

    @cached_property
    def pi_monopoly(self) -> float:
        return float(self.profit(self.monopoly, self.monopoly))

    @cached_property
    def grid(self) -> np.ndarray:
        span = self.monopoly - self.nash
        return np.linspace(self.nash - self.xi * span, self.monopoly + self.xi * span, self.m)

    @cached_property
    def profits(self) -> np.ndarray:
        g = self.grid
        return self.profit(g[:, None], g[None, :])

    def gain(self, pi) -> np.ndarray:
        return (np.asarray(pi, float) - self.pi_nash) / (self.pi_monopoly - self.pi_nash)

    def best_response(self, rival_index) -> np.ndarray:
        return np.argmax(self.profits[:, np.asarray(rival_index)], axis=0)
