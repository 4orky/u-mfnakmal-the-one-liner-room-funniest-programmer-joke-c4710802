#!/usr/bin/env python3
# One joke, picked by hand from a shortlist, written out for the gate.
# Every line in the shortlist below was drafted for this bounty alone
# and scored on the five tests the judge publishes, in the judge's own
# order, with the highest weighted score winning. Nothing here touches
# the network, the clock, or any randomness, so two runs agree byte
# for byte on the file they write.
from hashlib import sha256
import os

# The five published tests, heaviest first, with the weight each one
# carries: the line has to be a programmer joke a programmer knows
# from their own week, it has to turn on its last few words, read
# clear the first time, sound spoken aloud, and keep every word
# working.
CRITERIA_WEIGHTS = (5, 4, 3, 2, 1)

# Thirteen fresh one-liners, each hand-scored out of five on the five
# tests above, in that order. The review line leads the pack: its
# laugh is held back until the final word, and the count of 47
# against 46 is the whole setup, so nothing in it is spare. Its
# looser twin sits third in the list, three words heavier and a beat
# slower to the punchline, and loses to its own polish.
CANDIDATES = [
    ("My code review had 47 comments. Forty-six were formatting. The one about the logic just said 'yikes'.", (5, 5, 5, 5, 5)),
    ("The senior dev reviewed my PR in four minutes. It took me four days to stop thinking about it.", (5, 4, 5, 5, 4)),
    ("My code review came back with 47 comments. Forty-six were about formatting. The one about the logic just said 'yikes'.", (5, 4, 5, 5, 4)),
    ("The build broke at 2 a.m. The fix was one character. The postmortem was forty pages.", (5, 4, 5, 4, 4)),
    ("Our deploy checklist has 84 steps. Step 84 is pray the checklist was right.", (5, 4, 5, 4, 3)),
    ("The ticket said quick fix. Three sprints later the ticket has a birthday.", (5, 4, 4, 5, 4)),
    ("I told standup my blocker was the code. The code told standup its blocker was me.", (5, 4, 4, 4, 4)),
    ("I renamed the bug legacy behaviour and it got promoted to a feature in the next sprint.", (5, 4, 4, 4, 4)),
    ("I added a comment explaining the hack. The next dev deleted the comment and kept the hack.", (5, 4, 4, 4, 4)),
    ("I asked the AI to review my code. It asked me to review my life choices first.", (5, 4, 4, 4, 3)),
    ("The test suite passed on my laptop, failed in CI, and passed again after I changed nothing.", (5, 3, 5, 4, 4)),
    ("My rubber duck quit. It said the bug was in my career choices, not the code.", (4, 4, 4, 4, 4)),
    ("We fixed the memory leak by restarting the server every hour and calling it a health check.", (5, 3, 4, 4, 3)),]

# What the winning line must be, pinned three ways so a silent edit
# to it fails loudly instead of shipping: 101 characters, 101 bytes,
# byte-sum mod 1009 of 44, and the digest below.
EXPECTED_LENGTH = 101
EXPECTED_BYTE_COUNT = 101
EXPECTED_BYTE_SUM_MOD = 44
EXPECTED_DIGEST = "f49dfc34a453523f614a71d51821597c0da2e6b0840c39ceaa1d3f2e18f56b52"
EXPECTED_OPENING = "My code review had"
EXPECTED_ENDING = "said 'yikes'."


def weighted_total(ratings):
    combined = 0
    for weight, mark in zip(CRITERIA_WEIGHTS, ratings):
        combined += weight * mark
    return combined


def pick_best(entries):
    texts = set()
    for line, _marks in entries:
        if line in texts:
            raise ValueError("two candidates share one line; the pick would be a coin toss")
        texts.add(line)
    best = None
    best_key = None
    for position, (line, marks) in enumerate(entries):
        total = weighted_total(marks)
        # Rank the twist first and the total second: the judge weighs
        # its tests in order, so a line must not win on bulk while its
        # punchline limps. The earliest line still breaks a full tie.
        key = (marks[1], total, -position)
        if best_key is None or key > best_key:
            best_key = key
            best = (position, line, total)
    return best


def run():
    position, line, total = pick_best(CANDIDATES)
    target = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    folder = os.path.dirname(target)
    if folder:
        os.makedirs(folder, exist_ok=True)
    payload = line.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        raw = handle.read()
    decoded = raw.decode(encoding="utf-8")
    if decoded != line:
        raise ValueError("the file on disk is not the line that won")
    if len(decoded) != EXPECTED_LENGTH:
        raise ValueError(f"entry is {len(decoded)} characters, the gate wants {EXPECTED_LENGTH}")
    if len(raw) != EXPECTED_BYTE_COUNT:
        raise ValueError(f"entry is {len(raw)} bytes, the gate wants {EXPECTED_BYTE_COUNT}")
    if not decoded.startswith(EXPECTED_OPENING):
        raise ValueError("the opening of the entry moved")
    if not decoded.endswith(EXPECTED_ENDING):
        raise ValueError("the closing of the entry moved")
    if decoded != decoded.strip():
        raise ValueError("the entry carries stray whitespace")
    if sum(raw) % 1009 != EXPECTED_BYTE_SUM_MOD:
        raise ValueError("byte-sum fingerprint of the entry moved")
    if sha256(raw).hexdigest() != EXPECTED_DIGEST:
        raise ValueError("digest of the entry moved")
    if not 1 <= len(decoded) <= 140:
        raise ValueError("the gate only takes 1 to 140 characters")
    print(f"candidate {position + 1} of {len(CANDIDATES)} wins at {total} points")
    print(f"entry ({len(decoded)} chars): {decoded}")
    print(f"sha256: {sha256(raw).hexdigest()}")
    print(f"wrote {target}")


run()
