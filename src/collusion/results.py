from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "collusion_experiment.json"


@st.cache_data(show_spinner=False)
def load(stamp: float) -> dict | None:
    if not DATA.exists():
        return None
    return json.loads(DATA.read_text())


def experiment() -> dict | None:
    return load(DATA.stat().st_mtime if DATA.exists() else 0.0)


def mean_ci(x, reps: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    boots = rng.choice(x, size=(reps, len(x))).mean(axis=1)
    return float(x.mean()), float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))


def diff_ci(x, y, reps: int = 4000, seed: int = 0) -> tuple[float, float, float]:
    x, y = np.asarray(x, float), np.asarray(y, float)
    rng = np.random.default_rng(seed)
    boots = rng.choice(x, (reps, len(x))).mean(axis=1) - rng.choice(y, (reps, len(y))).mean(axis=1)
    return float(x.mean() - y.mean()), float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))


def short(t: dict) -> str:
    if t["delay"] == 0 and t["rho"] == 1:
        return "baseline"
    return f"d = {t['delay']}" if t["delay"] else f"ρ = {t['rho']:.0%}"
