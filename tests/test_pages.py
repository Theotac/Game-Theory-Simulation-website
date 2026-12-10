import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["app_pages/home.py", "app_pages/machines.py", "app_pages/tournament.py", "app_pages/evolution.py",
         "app_pages/theory_hub.py", "app_pages/evolutionary_finance/theory.py",
         "app_pages/evolutionary_finance/experiments.py", "app_pages/evolutionary_finance/results.py",
         "app_pages/evolutionary_finance/robustness.py", "app_pages/evolutionary_finance/baseline.py",
         "app_pages/evolutionary_finance/limitations.py"]
HUB = "app_pages/theory_hub.py"


def app():
    at = AppTest.from_file("../app.py", default_timeout=120)
    at.run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page):
    at = app()
    at.switch_page(page).run()
    assert not at.exception, at.exception


@pytest.mark.parametrize("part", ["Theory", "Imperfect monitoring", "Play"])
def test_theory_parts_render(part):
    at = app()
    at.session_state["keep_hub"] = part
    at.switch_page(HUB).run()
    assert not at.exception, at.exception


@pytest.mark.parametrize("error", [0, 20])
def test_play_a_full_game(error):
    at = app()
    at.session_state["keep_play_error"] = error
    at.session_state["keep_hub"] = "Play"
    at.switch_page(HUB).run()
    next(b for b in at.button if b.label == "New game").click().run()
    rounds = at.session_state["game"]["rounds"]
    for _ in range(rounds):
        next(b for b in at.button if b.label == "Defect").click().run()
    assert not at.exception
    assert len(at.session_state["game"]["mine"]) == rounds
    assert any("Your opponent was" in s.value for s in at.subheader)


@pytest.mark.parametrize("horizon", ["rounds", "discounted", "limit"])
def test_tournament_horizons(horizon):
    at = app()
    at.session_state["keep_horizon"] = horizon
    at.session_state["keep_error"] = 5
    at.session_state["keep_tremble"] = 2
    at.switch_page("app_pages/tournament.py").run()
    assert not at.exception, at.exception


def test_head_to_head_replay():
    at = app()
    at.session_state["h2h_speed"] = "Fast"
    at.switch_page("app_pages/tournament.py").run()
    at.selectbox(key="h2h_a").select("Win-Stay Lose-Shift").run()
    at.selectbox(key="h2h_b").select("Always Defect").run()
    next(b for b in at.button if b.label == "New run").click().run()
    next(b for b in at.button if b.label == "Play the game").click().run()
    assert not at.exception, at.exception
    assert any(m.label == "Mutual cooperation" for m in at.metric)


@pytest.mark.parametrize("eps", [0.0, 0.1, 0.5])
def test_trading_demo_runs(eps):
    at = app()
    at.session_state["keep_trd_eps"] = eps
    at.session_state["keep_trd_ran"] = True
    at.switch_page("app_pages/evolutionary_finance/experiments.py").run()
    assert not at.exception, at.exception
    assert not any("Validation failed" in e.value for e in at.error)
    at.switch_page("app_pages/evolutionary_finance/results.py").run()
    assert not at.exception, at.exception
