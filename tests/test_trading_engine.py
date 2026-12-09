import numpy as np
import pytest

from src import trading_engine as te


def test_clearing_price_is_the_sum_of_stock_holdings():
    rng = np.random.default_rng(0)
    lam, w = rng.random((5, 7)), rng.random((5, 7))
    assert te.clearing_price(lam, w) == pytest.approx((lam * w).sum(axis=1))
    assert te.impact_price(2.0, lam, w, 1.0) == pytest.approx((lam * w).sum(axis=1))
    assert te.impact_price(2.0, lam, w, 0.0) == pytest.approx(np.full(5, 2.0))


def test_wealth_update_in_cash_earns_the_risk_free_rate():
    w = np.array([[1.0, 2.5, 0.3]])
    out = te.wealth_update(w, np.zeros_like(w), np.array([0.7]), np.array([1.3]), np.array([0.9]), te.R_F)
    assert out == pytest.approx(te.R_F * w)


def test_price_and_wealth_solve_the_blended_market():
    rng = np.random.default_rng(1)
    w, lam_old, lam_new = rng.random((4, 7)), rng.integers(0, 2, (4, 7)).astype(float), rng.random((4, 7))
    d, q_old = rng.random(4) * 1e-3, 0.5 + rng.random(4)
    for eps in (0.0, 0.1, 0.5, 0.9):
        q = te.solve_price(w, lam_old, lam_new, d, q_old, eps)
        w_new = te.wealth_update(w, lam_old, d, q, q_old)
        assert q == pytest.approx(te.impact_price(te.Q_EXO, lam_new, w_new, eps))


@pytest.mark.parametrize("eps", te.EPSILONS)
def test_zero_sum_and_market_checks_pass(eps):
    run = te.simulate(te.Config(eps=eps, paths=30, periods=40))
    v = te.validate(run)
    assert v.zero_sum.passed and v.zero_sum.value < te.TOL
    assert v.market.passed and v.market.value < te.TOL
    assert run.shares.sum(-1) == pytest.approx(np.ones(run.shares.shape[:2]))


def test_zero_sum_on_a_random_example():
    rng = np.random.default_rng(7)
    s = rng.random(9)
    s /= s.sum()
    g = rng.normal(size=9)
    gbar = s @ g
    assert abs(s @ (g - gbar)) < te.TOL


def test_tit_for_tat_equals_momentum_with_lookback_one():
    rules = (te.machine_rule("Tit for Tat"), te.momentum_rule(1), te.machine_rule("Random"))
    for eps in te.EPSILONS:
        run = te.simulate(te.Config(eps=eps, paths=50, periods=60), rules=rules)
        assert np.array_equal(run.lam[:, :, 0], run.lam[:, :, 1])
        assert run.lam[:, :, 0].min() == 0 and run.lam[:, :, 0].max() == 1   # it really moves


def test_validation_fails_on_a_broken_wealth_update():
    def broken(w, lam, dividend, q_new, q_old, r_f):
        return te.wealth_update(w, lam, dividend, q_new, q_old, 1.0)   # cash forgets the risk-free rate
    run = te.simulate(te.Config(eps=0.1, paths=20, periods=30), update=broken)
    v = te.validate(run)
    assert not v.market.passed
    assert not v.passed


def test_demo_is_seeded_and_reduced():
    a, b = te.simulate(), te.simulate()
    assert np.array_equal(a.w, b.w)
    assert a.w.shape == (te.PATHS, te.PERIODS + 1, 7) and te.PATHS == 200 and te.PERIODS == 100
