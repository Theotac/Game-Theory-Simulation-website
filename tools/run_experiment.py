from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.collusion.analysis import evaluate
from src.collusion.learning import Friction, Params, train
from src.collusion.market import Market

SESSIONS = 100
PARAMS = Params(alpha=0.15, delta=0.95, beta=4e-6, stable=100_000, max_periods=4_000_000)
TREATMENTS = [Friction(0, 1.0), Friction(1, 1.0), Friction(2, 1.0), Friction(3, 1.0),
              Friction(0, 0.75), Friction(0, 0.5), Friction(0, 0.25)]
OUT = Path(__file__).resolve().parents[1] / "data" / "collusion_experiment.json"


def run(index: int) -> dict:
    friction = TREATMENTS[index]
    start = time.time()
    sessions = train(Market(), friction, PARAMS, SESSIONS, seed=100 + index)
    outcome = evaluate(sessions, draws=20, seed=7)
    print(f"{friction.label()}: {time.time() - start:.0f} s", flush=True)
    return {
        "delay": friction.delay,
        "rho": friction.rho,
        "label": friction.label(),
        "summary": outcome.summary(),
        "gain": outcome.gain.round(5).tolist(),
        "war": outcome.war.round(4).tolist(),
        "deviation_gain": outcome.deviation_gain.round(6).tolist(),
        "periods": outcome.periods.tolist(),
        "converged": outcome.converged.tolist(),
        "response": (outcome.response - outcome.pre[None]).mean(axis=1).round(5).tolist(),
        "response_level": outcome.response.mean(axis=1).round(5).tolist(),
        "pre": outcome.pre.mean(axis=0).round(5).tolist(),
        "seconds": round(time.time() - start),
    }


if __name__ == "__main__":
    with Pool(len(TREATMENTS)) as pool:
        results = pool.map(run, range(len(TREATMENTS)))
    m = Market()
    OUT.write_text(json.dumps({
        "params": {"alpha": PARAMS.alpha, "delta": PARAMS.delta, "beta": PARAMS.beta, "stable": PARAMS.stable,
                   "max_periods": PARAMS.max_periods, "sessions": SESSIONS, "m": m.m, "xi": m.xi, "mu": m.mu},
        "nash": m.nash, "monopoly": m.monopoly,
        "treatments": results,
    }, indent=1))
    print("saved", OUT)
