# Game Theory

By **Theodor Tichy**. A Streamlit app about Robert Axelrod's Prisoner's Dilemma
tournaments, in the same style as [Can you beat the market?](https://beatthemarket.streamlit.app).

**Running locally:** [http://localhost:8501](http://localhost:8501)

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
| **The machines** | All 12 strategies drawn as Moore machines, and the eventual cycle of any two deterministic machines. |
| **Run a tournament** | Pick machines; set the game length, trembles, misread signals and payoffs. Leaderboard, a **head to head** of any two machines (every round as a C/D tape with a slow round-by-round replay, the CC/CD/DC/DD mix and the running score), and the heat map of every duel. |
| **Evolution** | Axelrod's ecological tournament (replicator dynamics) with the machines and rules of the tournament page. |
| **Theory and imperfect monitoring** | Three parts. *Theory*: the dilemma, backward induction, the shadow of the future, the folk theorem, machine complexity, replicator dynamics. *Imperfect monitoring*: the joint-state Markov chain, Tit for Tat's echo, tournaments under noise, Green–Porter trigger strategies, Grim's beliefs under private signals. *Play*: play a hidden machine yourself. |

## Algorithmic collusion

A second section of the site (its own sidebar group, code in `app_pages/algorithmic_collusion/` and
`src/collusion/`) studies a thesis question: **how does delayed or incomplete observation of rivals'
prices change the punishments that learning pricing algorithms develop, and does cooperation stay stable?**

| Page | What it shows |
|---|---|
| **The question** | Research question, approach, hypothesis (a stale price keeps a punishment going longer than it should), policy relevance, headline results. |
| **Market and learning** | Calvano et al. (2020): logit demand, Bertrand–Nash and monopoly prices, the 15-price grid, Q-learning with decaying exploration, the two frictions, and how punishments are measured. |
| **Simulation lab** | Train 10–40 pairs of algorithms live with a chosen delay d and observation probability ρ: learning curve, impulse response, profit gain, price-war length, one learned strategy as a map. |
| **Experiment** | Precomputed: 100 sessions for each of 7 treatments (baseline; d = 1, 2, 3; ρ = 75 %, 50 %, 25 %) with Calvano et al.'s parameters. Profit gains, price-war lengths and deviation gains with bootstrap 95 % intervals, impulse responses, caveats. |
| **Learned vs designed** | Tit for Tat, Generous and Contrite Tit for Tat, Win-Stay Lose-Shift and Grudger under the same frictions, next to the learned algorithms; Axelrod's norms and metanorms. |

The model: firm i's state is (own last price, rival's price as last seen), where the rival's price arrives
d periods late and is seen only with probability ρ per period (otherwise the last view is kept). With
d = 0 and ρ = 1 it is exactly Calvano et al.'s model. `src/collusion/learning.py` trains many sessions
at once with NumPy (about 55 µs per period for 100 sessions).

To recreate the experiment data (`data/collusion_experiment.json`):

```bash
python tools/run_experiment.py     # 7 treatments in parallel
```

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
- `src/state.py`: the settings shared by the pages, the machine builder, and the cached tournament.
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
