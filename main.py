#!/usr/bin/env python3
"""Your Houseplant's One-Line Review of You.

A deterministic review judge: it holds a small catalogue of candidate
one-line reviews, scores each one against the bounty judge's own brief
(plant voice first, then comic timing, then originality, then economy),
picks the highest-scoring line with a fixed tie-break, checks it against
the competition gate (UTF-8 text, 1-199 characters, not only whitespace,
exactly one line), and writes it to /output/entry.txt.

No randomness, no clock, no network, no environment input: the same run
always writes the same bytes. The catalogue and the rubric are both in
this file, so the choice is fully reproducible from the source alone.
"""

import os
import sys

MAX_CHARS = 199

# --- Candidate catalogue ---------------------------------------------------
# Each candidate is one complete review line, written in the plant's own
# voice, honest about the watering, the light and the neglect. They are
# ordered by drafting order only; the rubric below decides the winner.
CANDIDATES = [
    "Two stars. The light is lovely, the watering is a rumour: I have "
    "been damp, dry, damp, dry since March, and I am a fern, not a mood "
    "ring.",
    "Performance review: excellent sunlight, catastrophic watering. I "
    "have survived on neglect and tap water since March -- please stop "
    "apologising and start a schedule.",
    "Three stars for the window, zero for the watering can. I have been "
    "thirsty since Tuesday, dramatic since March, and still the "
    "best-looking thing in this flat.",
    "You water me like a rumour -- rarely, suddenly, and always when "
    "guests are coming. Two stars, and I am keeping the sunlight.",
    "One star for the watering, five for the window seat. I photosynthesise "
    "on hope and the occasional splash, and I have never once been "
    "repotted.",
]


# --- Rubric: the judge's brief, as weights ---------------------------------
# The brief weighs, most important first: plant voice, comic timing,
# originality, economy. The scores below mirror that order.
def score_plant_voice(line):
    """First-person plant judgement: the plant rates, keeps, or reviews.
    A plant that lectures its human ('please stop...', 'you should...')
    is scolding in the human's voice, not judging in its own, so an
    imperative scold costs voice points."""
    score = 0
    low = line.lower()
    for phrase in ("i am", "i have", "i photosynthesise", "my "):
        if phrase in low:
            score += 2
    for word in ("stars", "star", "review", "keeping"):
        if word in low:
            score += 1
    for scold in ("please stop", "you should", "start a schedule"):
        if scold in low:
            score -= 3
    return score


def score_comic_timing(line):
    """A clean landing: a rating up front, a concrete detail, a punch tail."""
    score = 0
    low = line.lower()
    if low.startswith(("two stars", "three stars", "one star", "performance review")):
        score += 3  # verdict first, joke lands after
    if "since march" in low or "since tuesday" in low:
        score += 2  # a specific, lived-in grievance
    if low.rstrip(".").endswith(("mood ring", "the sunlight", "this flat", "a schedule", "repotted")):
        score += 2  # the tail is the punchline
    if "--" in line or ":" in line:
        score += 1  # a beat before the turn
    return score


def score_originality(line):
    """Fresh observation, not a stock caretaking joke."""
    score = 0
    low = line.lower()
    for fresh in ("rumour", "mood ring", "keeping the sunlight", "damp, dry",
                  "photosynthesise on hope", "best-looking thing"):
        if fresh in low:
            score += 2
    for stock in ("please water me", "i am dying", "help me", "i need water"):
        if stock in low:
            score -= 3
    return score


def score_economy(line):
    """Tight wins: every word earns its place, well inside the cap."""
    n = len(line)
    if n <= 130:
        return 3
    if n <= 160:
        return 2
    if n <= MAX_CHARS:
        return 1
    return -10  # over the gate: never pickable


WEIGHTS = (4, 3, 2, 1)  # voice, timing, originality, economy, in brief order


def total_score(line):
    parts = (
        score_plant_voice(line),
        score_comic_timing(line),
        score_originality(line),
        score_economy(line),
    )
    return sum(w * p for w, p in zip(WEIGHTS, parts)), parts


def pick_winner():
    """Highest total wins; ties break to the shorter line, then the earlier
    draft, so the result is fully deterministic."""
    ranked = []
    for index, line in enumerate(CANDIDATES):
        total, parts = total_score(line)
        ranked.append((-total, len(line), index, line, parts))
    ranked.sort()
    return ranked[0]


def gate_ok(line):
    """The sealed scorer's gate: UTF-8, 1-199 chars, not only whitespace,
    exactly one line."""
    if not line or not line.strip():
        return False
    if len(line) > MAX_CHARS:
        return False
    if "\n" in line or "\r" in line:
        return False
    line.encode("utf-8")
    return True


def main():
    _, _, _, winner, parts = pick_winner()
    if not gate_ok(winner):
        print("gate failed for picked line", file=sys.stderr)
        return 1
    out_path = os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")
    out_dir = os.path.dirname(out_path) or "."
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(winner)
    print("picked (%d chars, rubric %s): %s" % (len(winner), parts, winner))
    return 0


if __name__ == "__main__":
    sys.exit(main())
