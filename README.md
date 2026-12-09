# Axelrod meets Evolutionary Finance

By **Theodor Tichy**. A Streamlit app about Robert Axelrod's Prisoner's Dilemma
tournaments, in the same style as [Can you beat the market?](https://beatthemarket.streamlit.app).

**Live:** [https://axelrodcompetition.streamlit.app](https://axelrodcompetition.streamlit.app) ·
**Running locally:** [http://localhost:8501](http://localhost:8501)

A GitHub Action (`.github/workflows/keep-awake.yml`) opens the live app in a headless browser every hour so
Streamlit Community Cloud never puts it to sleep. If the app is asleep anyway it presses the wake-up button,
and if the app still does not load the run fails and GitHub sends an email. The action also re-enables itself
on every run, because GitHub switches off scheduled workflows after 60 days without commits.

In 1980 Robert Axelrod invited game theorists to send in programs that would play
the repeated Prisoner's Dilemma against each other. The shortest one, Tit for Tat,
won, although it never scores more than the player it faces. The app replays such a
tournament, lets you watch any two strategies play, play against them yourself and watch them evolve.

Every number is computed when the page opens: nothing is copied from the original
tournaments, and every sentence that states a result is written from the computed values.

## The pages

| Page | What it shows |
|---|---|
| **The tournament** (Home) | Tit for Tat against Always Defect, the payoff matrix, strategies as machines, the replayed tournament, the winners' traits, evolution, and a teaser for noisy signals. |
| **The machines** | 19 strategies drawn as Moore machines, in three groups: Axelrod's original entries that are exactly finite machines (Tit for Tat, Friedman's Grudger, Joss, Grofman, Davis, Random; Tit for Two Tats and Tester from the second tournament), textbook classics, and new ones made for this site (Handshake, Escalator, Contrarian, Mood Swing). Plus the eventual cycle of any two deterministic machines. |
| **Run a tournament** | Pick machines; set the game length, trembles, misread signals and payoffs. Leaderboard, a **head to head** of any two machines (every round as a C/D tape with a slow round-by-round replay, the CC/CD/DC/DD mix and the running score), and the heat map of every duel. |
| **Evolution** | Axelrod's ecological tournament (replicator dynamics) with the machines and rules of the tournament page. |
| **Theory and imperfect monitoring** | Three parts. *Theory*: the dilemma, backward induction, the shadow of the future, the folk theorem, machine complexity, replicator dynamics. *Imperfect monitoring*: the joint-state Markov chain, Tit for Tat's echo, tournaments under noise, Green–Porter trigger strategies, Grim's beliefs under private signals. *Play*: play a hidden machine yourself. |

## Evolutionary finance

A second sidebar group (`app_pages/evolutionary_finance/`) follows the thesis proposal: a trading framework in
which Axelrod's machines become trading rules. **It is an illustrative demo, not the thesis simulation**: 7 rules,
200 seeded paths (seed 42) of 100 periods, and every page says so.

Market model (Financial Economics Guide, UZH FS 2026, pp. 1 and 2): one stock with supply 1 and cash with gross
return R_f. The price blends an exogenous price with the crowd's clearing price,
q_t = (1 − ε) q^exo + ε Σ λⁱ wⁱ (a modelling choice), and is solved together with the wealths each period. The
market's "move" is u_t = 1[R_t ≥ R_f]; a machine's C means in the stock. Model logic is in `src/trading_engine.py`
(pure, no Streamlit), shared page pieces in `src/trading_ui.py`.

| Page | What it shows |
|---|---|
| **Theory** | Proposal sections 1 to 4: market model, zero-sum relative wealth, price impact, efficient benchmark, the machine-to-rule mapping, the momentum family (L = 1 is Tit for Tat) and the simulation design. |
| **Experiments** | Choose ε ∈ {0, 0.1, 0.5} and run: validation panel, mean growth per rule relative to the market with standard errors, and H1 and H2 judged by a 2-standard-error rule. |
| **Results** | Wealth shares over time and a table of final shares and growth. Hidden if validation fails. |
| **Robustness** | Starting composition, momentum lookback L ∈ {1, 3, 12} and dividend volatility σ ∈ {0.05, 0.1, 0.2}. |
| **Baseline** | The pairwise tournament (A) against the anonymous aggregate game (C, `src/market_engine.py`): Spearman ρ over all 19 machines. |
| **Limitations** | What the demo leaves out. |

Validation on every run: the zero-sum identity |Σ sᵢ αᵢ| < 1e-9, the market portfolio's growth
|g(λ^M, λ^M)| < 1e-9, and the number of rules that beat the market by more than 2 standard errors at ε = 0
(reported, not hidden).

## How to run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The site then opens at [http://localhost:8501](http://localhost:8501).

Tests: `pip install -r requirements-dev.txt`, then `pytest`.

## How it works

- `src/strategies.py`: a `Machine` is a Moore machine (states, the move each state plays, transitions
  after seeing C or D, starting distribution). Transitions may be random (Generous Tit for Tat, Joss,
  Random). Also: minimisation, recognising classics, the state-diagram (Graphviz DOT) of a machine.
- `src/engine.py`: no dice for the scores. Two machines under trembles η and misread signals ε form a
  Markov chain on Q₁ × Q₂ (`chain`); the expected points per round follow exactly for a fixed number of
  rounds, for a random end ((1 − w) μ₀ (I − wM)⁻¹ u) and for infinitely long games (Cesàro limit,
  computed by doubling). `play` simulates single games for the Play page. Also: the tournament, the
  replicator dynamics, the eventual cycle of two deterministic machines, the Green–Porter formulas and
  the Bayesian belief of Grim.
- `src/state.py`: the settings shared by the pages, the machine builder, the cached tournament, the cached
  aggregate-game runs and the cached trading demo runs.
- `src/style.py`, `src/charts.py`, `src/layout.py`, `.streamlit/config.toml`: the retro look: printout
  paper and ink in light mode, a green-phosphor terminal in dark mode, IBM Plex Mono and VT323 fonts,
  square corners and hard shadows.

Neither `strategies.py` nor `engine.py` depends on Streamlit. The tests (`pytest`) check the machines
move by move, that the exact values agree with simulated games, Tit for Tat's echo and spectrum, the
Green–Porter formulas, minimisation, and that every page renders.

## Deploying (Streamlit Community Cloud)

At share.streamlit.io: **Create app → Deploy a public app from GitHub**, choose this
repository, branch `main`, main file `app.py`, Python 3.13. No secrets are needed.

## Sources

Monitoring and machines: Green and Porter (1984); Rubinstein (1986); Abreu and Rubinstein (1988);
Abreu, Pearce and Stacchetti (1990); Fudenberg, Levine and Maskin (1994); Sekiguchi (1997);
Piccione (2002); Ely and Välimäki (2002); Bhaskar and Obara (2002); Kandori (2002); Mailath and
Samuelson, *Repeated Games and Reputations* (2006).


Robert Axelrod, "Effective Choice in the Prisoner's Dilemma" and "More Effective Choice
in the Prisoner's Dilemma", *Journal of Conflict Resolution* 24 (1980); Robert Axelrod,
*The Evolution of Cooperation* (1984); Nowak and Sigmund, *Nature* 355 (1992) and 364 (1993).
