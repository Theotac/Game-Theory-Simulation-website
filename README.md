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

A second sidebar group (`app_pages/evolutionary_finance/`, model in `src/evofin.py`) simulates the
Evans–Hens–Schenk-Hoppé market of the Financial Economics course: strategies split their wealth over three
firms, prices clear the market (q = Σ λⁱ wⁱ) and wealth grows with dividends and prices. Market selection
also shows $100 in each strategy next to a market index with S&P 500-like returns (about 9 % a year, 15 % volatility).

| Page | What it shows |
|---|---|
| **The market** | Firms, states and dividends; the model's formulas; the nine strategies; the six laws of the market. |
| **Market selection** | Let any strategies trade for up to 2000 periods: wealth shares, growth rates, and whether the market portfolio converges to the expected relative dividends λ*. |
| **Interactions** | Every pair of strategies classified like species: mutualism (Symbiose), competition (Konkurrenz), predator–prey (Räuber–Beute), commensalism, amensalism, neutralism. As a matrix, a food web and a pair-by-pair simulation. |
| **Investment dilemma** | Axelrod's round robin with fund managers. Picking *which* strategy is no dilemma (the best dominates); *how much* money to put behind it is: two managers sharing an edge face a Prisoner's Dilemma (stay small = C, go big = D), and repetition with w ≥ (T−R)/(T−P) sustains cooperation. |
| **Impact test** | The guide's g(λⁱ, q + ελⁱ): how a strategy's growth falls as a share ε of the market copies it, and whether publishing it costs its edge. |

The effect of j on i is the change in i's growth rate when j enters a market of passive equal-weight
investors alongside i, averaged over 6 random histories; effects under half a basis point count as 0. The
tests check the laws of the guide (the index keeps its share, no fixed strategy beats a λ* market, λ* invades
every other, the growth-rate formula matches the simulation).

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
