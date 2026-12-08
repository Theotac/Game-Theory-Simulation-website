from __future__ import annotations

import streamlit as st

from src.style import palette

AUTHORS = "Theodor Tichy"
SOURCE = (
    "Sources: Robert Axelrod, “Effective Choice in the Prisoner's Dilemma” and “More Effective Choice in the "
    "Prisoner's Dilemma”, Journal of Conflict Resolution 24 (1980); Robert Axelrod, The Evolution of Cooperation "
    "(1984). The tournaments on this site are new, exact computations with the machines listed, not the original "
    "entries."
)


class PageEnd(Exception):
    pass


def end_page() -> None:
    raise PageEnd


def ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def pct(x: float, decimals: int = 0) -> str:
    return f"{100 * x:.{decimals}f} %"


def initials(letters: str, color: str, size: int = 132) -> str:
    p = palette()
    font = 44 if len(letters) <= 3 else 34
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 132 132">'
        f'<rect x="8" y="8" width="124" height="124" fill="{p["border"]}"/>'
        f'<rect x="0" y="0" width="124" height="124" fill="{color}" stroke="{p["border"]}" stroke-width="4"/>'
        '<text x="62" y="62" dy="0.35em" text-anchor="middle" font-family="Courier New, Courier, monospace" '
        f'font-weight="700" font-size="{font}" fill="#fff8e8">{letters}</text></svg>'
    )


def hero(title: str, kicker: str = "") -> None:
    p = palette()
    with st.container(key="hero_title"):
        if kicker:
            st.caption(kicker, text_alignment="center")
        st.title(title, text_alignment="center", anchor=False)
    st.html(
        "<style>.st-key-hero_title h1 { font-size: 6rem; line-height: 1; letter-spacing: 0.04em; "
        f"padding: 0 0 0.6rem; color: {p['ink']}; text-shadow: 4px 4px 0 {p['accent']}; }}"
        ".st-key-hero_title h1::after { content: '_'; animation: blink 1.1s steps(1) infinite; "
        f"color: {p['accent']}; text-shadow: none; }}"
        "@keyframes blink { 50% { opacity: 0; } }"
        "@media (max-width: 640px) { .st-key-hero_title h1 { font-size: 3.6rem; } }"
        ".st-key-hero_title [data-testid='stCaptionContainer'] { letter-spacing: 0.3em; text-transform: uppercase; }"
        ".stMainBlockContainer { padding-top: 3.5rem; }</style>"
    )


def section(number: str, title: str, anchor: str | None = None) -> None:
    st.subheader(f"{number} {title}" if number else title, anchor=anchor)


FOOTER_LINKS = [("legal", "Legal & privacy")]


def footer(pages: dict) -> None:
    st.divider()
    st.caption(
        "**University project – UZH.** For learning purposes only. *Axelrod tournament:* after Robert Axelrod's "
        "computer tournaments of 1980 and *The Evolution of Cooperation* (1984); every strategy is a Moore "
        "machine and every score is computed exactly, nothing is copied from the original tournaments. "
        "*Algorithmic collusion:* Q-learning simulations after Calvano, Calzolari, Denicolò and Pastorello "
        "(2020), extended with delayed and partial observation. Nothing you enter is saved."
    )
    st.caption(f"© 2026 {AUTHORS}. All rights reserved.")
    with st.container(horizontal=True, gap="small"):
        for path, label in FOOTER_LINKS:
            if path in pages:
                st.page_link(pages[path], label=label)
