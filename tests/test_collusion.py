import numpy as np
import pytest

from src.collusion.analysis import evaluate
from src.collusion.designed import DESIGNED, war_lengths
from src.collusion.learning import Friction, Observer, Params, initial_q, train
from src.collusion.market import Market

M = Market()


def test_benchmark_prices_match_calvano():
    assert M.nash == pytest.approx(1.4729, abs=1e-4)
    assert M.monopoly == pytest.approx(1.9250, abs=1e-4)
    assert M.gain(M.pi_nash) == pytest.approx(0)
    assert M.gain(M.pi_monopoly) == pytest.approx(1)


def test_nash_is_a_best_reply():
    p = np.linspace(1.0, 3.0, 20001)
    best = p[np.argmax(M.profit(p, M.nash))]
    assert best == pytest.approx(M.nash, abs=1e-3)


def test_grid():
    span = M.monopoly - M.nash
    assert M.grid[0] == pytest.approx(M.nash - 0.1 * span)
    assert M.grid[-1] == pytest.approx(M.monopoly + 0.1 * span)
    assert len(M.grid) == 15


def test_initial_q_is_the_value_against_a_random_rival():
    q0 = initial_q(M, 0.95)
    assert q0 == pytest.approx(M.profits.mean(axis=1) / 0.05)


def test_observer_delay_and_staleness():
    hist = np.zeros((1, 2, 3), dtype=int)
    obs = Observer(Friction(delay=2), hist, np.zeros((1, 2), dtype=int), np.random.default_rng(0))
    seen = [obs.push(np.array([[t, 10 + t]]))[0].tolist() for t in range(1, 5)]
    assert seen == [[0, 0], [0, 0], [11, 1], [12, 2]]
    obs = Observer(Friction(rho=0.0), np.zeros((1, 2, 1), dtype=int), np.array([[7, 8]]), np.random.default_rng(0))
    assert obs.push(np.array([[1, 2]]))[0].tolist() == [7, 8]


def test_training_runs_and_evaluates():
    s = train(M, Friction(delay=1, rho=0.5), Params(beta=1e-3, stable=500, max_periods=20_000), 4, seed=1)
    assert s.Q.shape == (4, 2, 225, 15)
    out = evaluate(s, draws=3)
    assert out.gain.shape == (4,) and out.war.shape == (4,)
    assert np.all((out.war >= 0) & (out.war <= 30))
    assert s.trace is not None and len(s.trace) >= 1


def test_designed_strategies():
    perfect = Friction()
    assert war_lengths("Contrite Tit for Tat", perfect, 20).mean() == 1
    assert war_lengths("Win-Stay Lose-Shift", perfect, 20).mean() == 1
    assert war_lengths("Tit for Tat", perfect, 20).mean() == 30
    assert war_lengths("Grudger", perfect, 20).mean() == 30
    assert war_lengths("Contrite Tit for Tat", Friction(delay=1), 20).mean() > 1
    for kind in DESIGNED:
        assert 0 <= war_lengths(kind, Friction(rho=0.5), 20).mean() <= 30
