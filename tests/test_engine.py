import numpy as np
import pytest

from src import engine
from src.strategies import BY_NAME, CLASSIC, NAMES, deterministic, minimise, nice

M = {name: BY_NAME[name].machine for name in NAMES}
LIMIT = engine.Rules(horizon="limit")


def moves(a, b, rounds=8, **rules):
    return engine.play(M[a], M[b], rounds, engine.Rules(**rules), rng=np.random.default_rng(0))


def test_tit_for_tat_copies_the_last_move():
    assert moves("Tit for Tat", "Alternator", 6).moves_a == list("CCDCDC")


def test_grudger_never_forgives():
    assert moves("Grudger", "Suspicious Tit for Tat", 6).moves_a == list("CDDDDD")


def test_tit_for_two_tats_and_two_tits_for_tat():
    assert moves("Tit for Two Tats", "Always Defect", 5).moves_a == list("CCDDD")
    assert moves("Two Tits for Tat", "Suspicious Tit for Tat", 4).moves_a == list("CDDD")


def test_win_stay_lose_shift():
    assert moves("Win-Stay Lose-Shift", "Always Defect", 5).moves_a == list("CDCDC")


def test_every_machine_is_a_valid_probability_machine():
    for m in CLASSIC:
        for row in (*m.on_c, *m.on_d, m.start):
            assert sum(row) == pytest.approx(1)
        assert len(m.output) == len(m.labels) == m.size


def test_payoffs():
    pay = engine.Payoffs()
    assert pay.points("C", "D") == (0, 5)
    assert pay.problems() == []
    assert engine.Payoffs(T=3, R=5).problems()


@pytest.mark.parametrize("name", NAMES)
def test_tit_for_tat_never_outscores_anyone(name):
    out = engine.evaluate(M["Tit for Tat"], M[name])
    assert out.score_a <= out.score_b + 1e-12


@pytest.mark.parametrize("name", NAMES)
def test_always_defect_never_loses(name):
    out = engine.evaluate(M["Always Defect"], M[name])
    assert out.score_a >= out.score_b - 1e-12


def test_exact_matches_simulation():
    rules = engine.Rules(rounds=50, tremble=0.05, error=0.1)
    exact = engine.evaluate(M["Joss"], M["Generous Tit for Tat"], rules).score_a
    rng = np.random.default_rng(1)
    sims = [engine.play(M["Joss"], M["Generous Tit for Tat"], 50, rules, rng).points_a.mean() for _ in range(3000)]
    assert np.mean(sims) == pytest.approx(exact, abs=0.03)


def test_three_horizons_agree_in_the_limit():
    a, b = M["Win-Stay Lose-Shift"], M["Joss"]
    limit = engine.evaluate(a, b, engine.Rules(horizon="limit", error=0.05)).score_a
    long = engine.evaluate(a, b, engine.Rules(rounds=5000, error=0.05)).score_a
    patient = engine.evaluate(a, b, engine.Rules(horizon="discounted", w=0.9999, error=0.05)).score_a
    assert long == pytest.approx(limit, abs=1e-3)
    assert patient == pytest.approx(limit, abs=1e-3)


def test_discounted_against_always_defect():
    out = engine.evaluate(M["Tit for Tat"], M["Always Defect"], engine.Rules(horizon="discounted", w=0.9))
    assert out.score_a == pytest.approx(0.9 * 1)
    assert out.score_b == pytest.approx(0.1 * 5 + 0.9 * 1)


def test_tit_for_tat_echo_is_exactly_the_average():
    for eps in (0.001, 0.05, 0.3):
        out = engine.evaluate(M["Tit for Tat"], M["Tit for Tat"], engine.Rules(horizon="limit", error=eps))
        assert out.score_a == pytest.approx(2.25)
        assert out.distribution == pytest.approx([0.25] * 4)
    assert engine.evaluate(M["Tit for Tat"], M["Tit for Tat"], LIMIT).score_a == 3


def test_tit_for_tat_spectrum():
    eps = 0.1
    eig = np.sort(np.linalg.eigvals(engine.chain(M["Tit for Tat"], M["Tit for Tat"], engine.Rules(error=eps)).M).real)
    assert eig == pytest.approx(np.sort([1, 1 - 2 * eps, -(1 - 2 * eps), (1 - 2 * eps) ** 2]))


def test_grim_collapses_and_wsls_recovers():
    tiny = engine.Rules(horizon="limit", error=1e-4)
    assert engine.evaluate(M["Grudger"], M["Grudger"], tiny).score_a == pytest.approx(1)
    assert engine.evaluate(M["Win-Stay Lose-Shift"], M["Win-Stay Lose-Shift"], tiny).score_a == pytest.approx(3, abs=1e-3)


def test_chain_rows_sum_to_one():
    ch = engine.chain(M["Random"], M["Two Tits for Tat"], engine.Rules(tremble=0.1, error=0.2))
    assert ch.M.sum(axis=1) == pytest.approx(np.ones(len(ch.M)))


def test_cycle():
    assert engine.cycle(M["Tit for Tat"], M["Suspicious Tit for Tat"]) == (0, 2, [("C", "D"), ("D", "C")])
    lead, period, _ = engine.cycle(M["Win-Stay Lose-Shift"], M["Alternator"])
    assert period == 4


def test_minimise_finds_tit_for_tat_in_disguise():
    disguised = deterministic("x", ["a", "b", "c", "d"], ["C", "D", "C", "D"], [0, 0, 0, 0], [1, 1, 3, 3])
    assert minimise(disguised).size == 2
    assert minimise(disguised).output == M["Tit for Tat"].output
    unreachable = deterministic("y", ["a", "b"], ["D", "D"], [0, 0], [0, 0])
    assert minimise(unreachable).size == 1


def test_nice():
    assert nice(M["Tit for Tat"]) and nice(M["Grudger"]) and nice(M["Tit for Two Tats"])
    assert not nice(M["Suspicious Tit for Tat"]) and not nice(M["Alternator"])
    assert all(nice(m) == BY_NAME[m.name].nice for m in CLASSIC if m.deterministic)


def test_classic_tournament():
    board = engine.run_tournament(CLASSIC).ranking()
    assert board.iloc[0]["Nice"]
    path = engine.evolve(engine.run_tournament(CLASSIC).scores, 100)
    assert np.allclose(path.sum(axis=1), 1)


def test_green_porter():
    pay = engine.Payoffs()
    assert engine.grim_threshold(0, 1, pay) == pytest.approx(0.5)
    assert engine.trigger_value(0, 0.9, np.inf, pay) == pytest.approx(3)
    v = engine.trigger_value(0.1, 0.9, np.inf, pay)
    assert v == pytest.approx(3 - 0.9 * 0.1 * 2 / (0.1 + 0.09))
    w_star = engine.grim_threshold(0.1, 0.5, pay)
    assert engine.trigger_slack(0.1, 0.5, w_star, np.inf, pay) == pytest.approx(0, abs=1e-9)
    assert engine.trigger_value(0.1, 0.9, 3, pay) > engine.trigger_value(0.1, 0.9, 10, pay)


def test_grim_belief():
    b = engine.grim_belief(0.05, "C" * 100)
    assert b[1] == pytest.approx(0.05)
    assert b[-1] == pytest.approx(b[-2])
    assert engine.grim_belief(0.05, "C" * 10 + "D")[-1] > 0.4


def test_stability_threshold():
    assert engine.stability_threshold(engine.Payoffs()) == pytest.approx(2 / 3)
