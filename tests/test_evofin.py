import numpy as np
import pytest

from src import evofin as ef

FIXED = [s for s in ef.STRATEGIES if not s.adaptive]


def test_relative_wealth_stays_a_distribution():
    path = ef.simulate(ef.STRATEGIES, [1] * len(ef.STRATEGIES), 300, seed=3)
    assert np.allclose(path.sum(axis=1), 1)
    assert (path >= 0).all()


def test_hiding_in_the_crowd_earns_nothing():
    """Law 3: the index fund keeps its share of wealth."""
    for other in FIXED:
        path = ef.simulate([ef.BY_NAME["Index (Buy & Hold)"], other], [0.3, 0.7], 400, seed=1)
        assert abs(path[-1, 0] - path[1, 0]) < 1e-9


@pytest.mark.parametrize("entrant", [s for s in FIXED if s.name != "Expected Relative Dividends"],
                         ids=lambda s: s.short)
def test_nobody_beats_the_efficient_market(entrant):
    """Law 5: in a market of lambda*, every fixed entrant shrinks."""
    path = ef.simulate([ef.BY_NAME["Expected Relative Dividends"], entrant], [0.99, 0.01], 2000, seed=2)
    assert ef.growth_rate(path)[1] < 0


@pytest.mark.parametrize("incumbent", [s for s in FIXED if s.name != "Expected Relative Dividends"],
                         ids=lambda s: s.short)
def test_lambda_star_invades_every_inefficient_market(incumbent):
    """Law 6, by lambda* itself."""
    path = ef.simulate([incumbent, ef.BY_NAME["Expected Relative Dividends"]], [0.99, 0.01], 2000, seed=2)
    assert ef.growth_rate(path)[1] > 0


def test_growth_rate_formula_matches_simulation():
    """For fixed strategies and a tiny entrant, g(lambda^i, lambda^M) from the guide predicts the growth."""
    incumbent, entrant = ef.BY_NAME["Equal Weights"], ef.BY_NAME["Safe Haven"]
    lam_m, lam_i = incumbent.rule(None), entrant.rule(None)
    d = ef.relative_dividends()
    g = ef.PROBS @ np.log(1 - ef.LAMBDA0 + ef.LAMBDA0 * (d * lam_i / lam_m).sum(axis=1))
    path = ef.simulate([incumbent, entrant], [1, 1e-12], 3000, seed=5)
    assert ef.growth_rate(path, burn=0)[1] == pytest.approx(g, abs=4e-4)


def test_every_relation_classifies():
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            name, _ = ef.classify(a, b)
            assert name in ef.RELATIONS


@pytest.mark.parametrize("name", ["Expected Relative Dividends", "Value"])
def test_crowding_a_good_strategy_is_a_prisoners_dilemma(name):
    """The impact test sets the payoffs: two managers sharing an edge face T > R > P > S and 2R > T + S."""
    g = ef.impact_curve(ef.BY_NAME[name], [ef.BY_NAME["Equal Weights"]], seeds=2)
    assert g[0] > g[-1]                                   # the edge shrinks as more follow it
    coop, nash, profit = ef.crowding_game(ef.EPS, g)
    T, R, P, S = profit(nash, coop), profit(coop, coop), profit(nash, nash), profit(coop, nash)
    assert nash > coop
    assert ef.classify_game(T, R, P, S) == "Prisoner's Dilemma" and 2 * R > T + S


def test_index_looks_like_a_stock_market():
    r = ef.index_returns(np.random.default_rng(0).choice(len(ef.PROBS), size=20000, p=ef.PROBS))
    assert 0.06 < r.mean() < 0.12 and 0.10 < r.std() < 0.20
