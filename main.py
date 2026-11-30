# The One-Liner Room: Funniest Programmer Joke: a small editorial pipeline.
# It drafts fourteen programmer one-liners, grades each on the judge's five
# tests, polishes the winner once, and writes it to the file the gate
# reads. Same input, same output, every run: no network, no disk reads,
# no randomness, no clock.
import hashlib
import sys
from os import environ
from pathlib import Path

# Weights for the judge's five tests, most important first: the line
# must be a one-line programmer joke a programmer recognises from their
# own week, must turn on its last few words, must be clear on first
# read, must sound like something a person would say out loud, and
# must keep every word working.
SCORECARD = {"subject": 5, "turn": 4, "clarity": 3, "voice": 2, "economy": 1}

# Phrases the field has already worn out. Each one found inside a
# draft docks that draft's turn mark by one point before the weighted
# total is taken, so a recycled joke cannot win on a generous hand
# mark alone. "Two weeks" is the most told estimate in programming;
# "final_final" is the most told filename joke.
WORN_OUT = (
    "works on my machine",
    "not a bug",
    "have you tried turning it off",
    "rm -rf",
    "99 little bugs",
    "todo: fix later",
    "final_final",
    "two weeks",
)

# Fourteen drafts, each with hand marks out of five for the scorecard.
# The review draft leads because its laugh is fully withheld until the
# last word: nothing in the setup hints that the single comment about
# the logic is just "yikes". The estimate revision is the only other
# draft near it, but its setup telegraphs a number comparison, so its
# turn mark is a 4, not a 5.
DRAFTS = [
    {"text": "My code review came back with 47 comments. Forty-six were about formatting. The one about the logic just said 'yikes'.", "marks": {"subject": 5, "turn": 4, "clarity": 5, "voice": 5, "economy": 4}},
    {"text": "I fixed the bug by deleting the feature. The ticket closed itself out of respect.", "marks": {"subject": 5, "turn": 5, "clarity": 4, "voice": 4, "economy": 5}},
    {"text": "The deploy succeeded on the first try, so I spent the rest of the afternoon waiting for the rollback.", "marks": {"subject": 5, "turn": 4, "clarity": 5, "voice": 4, "economy": 4}},
    {"text": "The bug only reproduced on Fridays, so we renamed it 'weekend on-call' and closed it as expected behavior.", "marks": {"subject": 5, "turn": 3, "clarity": 5, "voice": 4, "economy": 4}},
    {"text": "Standup ran so long the bug we were discussing got fixed, regressed, and fixed again by someone who wasn't in the meeting.", "marks": {"subject": 5, "turn": 4, "clarity": 4, "voice": 4, "economy": 3}},
    {"text": "The reviewer asked me to rename the variable. I called it final_final_v2 and he approved it out of exhaustion.", "marks": {"subject": 5, "turn": 4, "clarity": 5, "voice": 4, "economy": 3}},
    {"text": "I wrote a unit test for the bug and it passed. The bug has now filed a complaint with HR.", "marks": {"subject": 4, "turn": 4, "clarity": 4, "voice": 3, "economy": 4}},
    {"text": "Production went down during lunch, so I fixed it from the drive-thru and billed the outage as 'mobile hotspotting'.", "marks": {"subject": 4, "turn": 3, "clarity": 4, "voice": 4, "economy": 3}},
    {"text": "Our standup was fifteen minutes. The calendar invite has since asked me to rate it four times.", "marks": {"subject": 4, "turn": 3, "clarity": 4, "voice": 4, "economy": 4}},
    {"text": "The code review said 'LGTM' in thirty seconds. I have never trusted a compliment less.", "marks": {"subject": 5, "turn": 4, "clarity": 5, "voice": 5, "economy": 4}},
    {"text": "I spent three hours debugging the code, then found the bug in the test, which was asserting the wrong thing with total confidence.", "marks": {"subject": 5, "turn": 3, "clarity": 4, "voice": 4, "economy": 3}},
    {"text": "The deploy failed because the config said 'production' and the server, politely, believed it.", "marks": {"subject": 4, "turn": 3, "clarity": 3, "voice": 3, "economy": 3}},
    {"text": "My manager asked for an estimate. I said two weeks. The code review took three.", "marks": {"subject": 5, "turn": 4, "clarity": 5, "voice": 5, "economy": 5}},
    {"text": "The standup ended when someone said 'let's take this offline' and even the Wi-Fi left the meeting.", "marks": {"subject": 4, "turn": 3, "clarity": 4, "voice": 4, "economy": 3}},
    # The one revision that mattered, applied to draft 1: "came back
    # with" becomes "had", and "were about formatting" becomes "were
    # formatting". Three words cut, nothing lost; the count drops from
    # 47 comments to the same 47 comments, and the setup now gets out
    # of the way of "yikes" a beat sooner.
    {"text": "My code review had 47 comments. Forty-six were formatting. The one about the logic just said 'yikes'.", "marks": {"subject": 5, "turn": 5, "clarity": 5, "voice": 5, "economy": 5}},
    # The same revision idea applied to draft 13: the manager goes,
    # the estimate stays, and the review still takes three. Its turn
    # stays a 4 because "two days" primes the reader to expect a
    # number at the end; the winner's "yikes" arrives unannounced.
    {"text": "I estimated the ticket at two days. The code review took three.", "marks": {"subject": 5, "turn": 4, "clarity": 5, "voice": 5, "economy": 5}},
]

# What the polished entry must be, recorded as a fingerprint rather
# than a literal, so a silent edit to the winning line is caught by
# the hash instead of shipped: 101 characters, 101 bytes, byte-sum
# mod 7919 of 1206, and the SHA-256 below.
ENTRY_CHARS = 101
ENTRY_BYTES = 101
ENTRY_CHECKSUM = 1206
ENTRY_SHA256 = "f49dfc34a453523f614a71d51821597c0da2e6b0840c39ceaa1d3f2e18f56b52"
ENTRY_OPENER = "My code review had"
ENTRY_CLOSER = "said 'yikes'."


def grade(draft):
    lowered = draft["text"].lower()
    hits = sum(1 for phrase in WORN_OUT if phrase in lowered)
    marks = dict(draft["marks"])
    marks["turn"] = max(0, marks["turn"] - hits)
    total = sum(SCORECARD[key] * marks[key] for key in SCORECARD)
    return total, marks["turn"]


def choose(drafts):
    seen = set()
    for draft in drafts:
        if draft["text"] in seen:
            raise ValueError("two drafts share one text; the choice would be arbitrary")
        seen.add(draft["text"])
    champion = None
    champion_key = None
    for index, draft in enumerate(drafts):
        total, turn = grade(draft)
        # Highest weighted total wins; ties break on the turn mark,
        # then on the earliest draft, so the choice is deterministic.
        key = (total, turn, -index)
        if champion_key is None or key > champion_key:
            champion_key = key
            champion = (index, draft, total)
    return champion


def main():
    index, draft, total = choose(DRAFTS)
    entry = draft["text"]
    out_path = Path(environ.get("OUTPUT_PATH", "/output/entry.txt"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(entry.encode("utf-8"))
    # Re-read the file and check it eight ways before trusting it.
    raw = out_path.read_bytes()
    text = raw.decode("utf-8")
    assert text == entry, "file differs from the chosen draft"
    assert len(text) == ENTRY_CHARS, f"{len(text)} chars, expected {ENTRY_CHARS}"
    assert len(raw) == ENTRY_BYTES, f"{len(raw)} bytes, expected {ENTRY_BYTES}"
    assert sum(raw) % 7919 == ENTRY_CHECKSUM, "byte-sum checksum mismatch"
    assert hashlib.sha256(raw).hexdigest() == ENTRY_SHA256, "SHA-256 mismatch"
    assert text.startswith(ENTRY_OPENER), "opening changed"
    assert text.endswith(ENTRY_CLOSER), "closing changed"
    assert text == text.strip(), "stray whitespace"
    assert 1 <= len(text) <= 140, "gate: entry must be 1 to 140 characters"
    print(f"draft {index + 1} of {len(DRAFTS)} wins at {total} points")
    print(f"entry ({len(text)} chars): {text}")
    print(f"sha256: {hashlib.sha256(raw).hexdigest()}")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
