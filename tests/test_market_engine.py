import numpy as np
import pytest

from src import market_engine as me


@pytest.mark.parametrize("cooperate, q, expected", [
    (False, 0.0, me.PUNISHMENT),  # D against pure defectors
    (True, 0.0, me.SUCKER),       # C against pure defectors
    (False, 1.0, me.T),           # D against pure cooperators
    (True, 1.0, me.REWARD),       # C against pure cooperators
])
def test_aggregate_payoff_matches_axelrod_matrix(cooperate, q, expected):
    assert me.stage_payoff(cooperate, q) == pytest.approx(expected)
    a = "C" if cooperate else "D"
    b = "C" if q == 1.0 else "D"
    assert me.PAYOFFS.points(a, b)[0] == pytest.approx(expected)


def test_opponent_share_excludes_own_move():
    x = np.array([0.5, 0.5])
    act = np.array([True, False])
    assert me.opponent_share(np.array(0.5), x, act) == pytest.approx([0.0, 1.0])
    assert me.opponent_share(np.array(1.0), np.array([1.0]), np.array([True])) == pytest.approx([1.0])


def test_shares_sum_to_one_after_every_update():
    rng = np.random.default_rng(1)
    x = rng.random(19)
    x /= x.sum()
    for _ in range(50):
        x = me.replicator_step(x, rng.random(19) * 5)
        assert x.sum() == pytest.approx(1.0)
    run = me.aggregate_replicator(me.starting_shares(me.EQUAL), 5, rounds=20, seeds=(0, 1))
    assert run.paths.sum(axis=-1) == pytest.approx(np.ones((2, 6)))
    a = me.pairwise(20)
    path = me.pairwise_replicator(a.scores, me.starting_shares(me.DEFECTIVE), 10)
    assert path.sum(axis=1) == pytest.approx(np.ones(11))


def test_equal_fitness_leaves_shares_unchanged():
    x = me.starting_shares(me.COOPERATIVE)
    assert me.replicator_step(x, np.full(19, 2.5)) == pytest.approx(x)


def test_signal_tie_maps_to_c():
    assert me.signal(0.5) == "C"
    assert me.signal(0.4999) == "D"
    assert me.signal(1.0) == "C"


def test_spearman_known_values():
    v = np.arange(19, dtype=float)
    assert me.spearman(v, v) == pytest.approx(1.0)
    assert me.spearman(v, -v) == pytest.approx(-1.0)
    swapped = v.copy()
    swapped[[0, 1]] = swapped[[1, 0]]
    n = 19
    assert me.spearman(v, swapped) == pytest.approx(1 - 6 * 2 / (n * (n * n - 1)))


def test_starting_presets():
    eq = me.starting_shares(me.EQUAL)
    assert len(eq) == 19 and eq == pytest.approx(np.full(19, 1 / 19))
    opens_c = np.array([me.opens_with_c(m) for m in me.MACHINES])
    for preset, group in ((me.COOPERATIVE, opens_c), (me.DEFECTIVE, ~opens_c)):
        x = me.starting_shares(preset)
        assert x.sum() == pytest.approx(1.0)
        assert x[group].sum() == pytest.approx(me.MAJORITY)
        assert np.allclose(x[group], x[group][0]) and np.allclose(x[~group], x[~group][0])


def test_deterministic_machines_follow_the_signal():
    tft = me.MACHINES[me.NAMES.index("Tit for Tat")]
    assert me.machine_moves(tft, list("DDC")) == list("CDDC")
    run = me.aggregate_replicator(me.starting_shares(me.EQUAL), 1, rounds=30, seeds=(0,))
    k = me.NAMES.index("Tit for Tat")
    played = ["C" if a else "D" for a in run.first.actions[0, :, k]]
    signals = ["C" if s else "D" for s in run.first.signals[0]]
    assert played == me.machine_moves(tft, signals[1:])
