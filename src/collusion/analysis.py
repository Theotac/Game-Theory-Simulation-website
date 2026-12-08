from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from src.collusion.learning import Sessions, play_greedy, replicate

BURN, WINDOW, HORIZON = 200, 100, 30


@dataclass(frozen=True)
class Outcome:
    gain: np.ndarray
    price: np.ndarray
    converged: np.ndarray
    periods: np.ndarray
    response: np.ndarray
    pre: np.ndarray
    war: np.ndarray
    recovered: np.ndarray
    deviation_gain: np.ndarray
    draws: int

    def summary(self) -> dict:
        return {
            "gain": float(self.gain.mean()),
            "gain_sd": float(self.gain.std(ddof=1)) if len(self.gain) > 1 else 0.0,
            "price": float(self.price.mean()),
            "converged": float(self.converged.mean()),
            "periods": float(self.periods.mean()),
            "war": float(self.war.mean()),
            "war_sd": float(self.war.std(ddof=1)) if len(self.war) > 1 else 0.0,
            "recovered": float(self.recovered.mean()),
            "deviation_gain": float(self.deviation_gain.mean()),
            "unprofitable": float((self.deviation_gain < 0).mean()),
        }


def evaluate(s: Sessions, draws: int = 20, seed: int = 1) -> Outcome:
    rng = np.random.default_rng(seed)
    market = s.market
    big = replicate(s, draws)
    _, start = play_greedy(big, BURN, rng)
    base, start = play_greedy(big, WINDOW, rng, start=start)
    pre_price = base.prices.mean(axis=(0, 2))
    pre_profit = base.profits.mean(axis=0)
    gain = market.gain(base.profits.mean(axis=(0, 2)))

    def deviate(a):
        return market.best_response(a[:, 1])

    shock, _ = play_greedy(big, HORIZON + 1, rng, force={0: deviate}, start=start)
    prices = shock.prices.mean(axis=2)
    step = market.grid[1] - market.grid[0]
    depressed = prices[1:] < pre_price[None, :] - step / 2
    war = depressed.sum(axis=0)
    recovered = ~depressed[-5:].any(axis=0)
    discount = market_delta(s) ** np.arange(HORIZON + 1)
    deviation_gain = ((shock.profits[:, :, 0] - pre_profit[None, :, 0]) * discount[:, None]).sum(axis=0)

    def per_session(x):
        return x.reshape(s.size, draws).mean(axis=1)

    response = shock.prices.reshape(HORIZON + 1, s.size, draws, 2).mean(axis=2)
    pre = base.prices.mean(axis=0).reshape(s.size, draws, 2).mean(axis=1)
    return Outcome(per_session(gain), per_session(pre_price), s.converged, s.periods, response, pre,
                   per_session(war), per_session(recovered.astype(float)), per_session(deviation_gain), draws)


def market_delta(s: Sessions) -> float:
    return s.params.delta
