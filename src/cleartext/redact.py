"""Find and mask structured identifiers.

Covered on purpose, and nothing else:

- email addresses
- Indian mobile numbers, with an optional +91 or a leading 0
- PAN (five letters, four digits, one letter)
- Aadhaar only when it is written as four-four-four with spaces or hyphens
- payment card numbers of 13 to 19 digits that pass the Luhn check

A bare 12-digit string is left alone. Those collide with other ids, and a
spaced Aadhaar is the form people actually paste.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
PHONE = re.compile(r"(?<!\d)(?:\+91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
PAN = re.compile(r"\b[A-Za-z]{5}[0-9]{4}[A-Za-z]\b")
# A 4-4-4 group that is part of a longer card number is not an Aadhaar.
AADHAAR = re.compile(r"(?<!\d)(?<!\d[ -])[2-9]\d{3}[ -]\d{4}[ -]\d{4}(?![ -]\d)")
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")

# Higher priority wins when two hits cover the same characters.
PRIORITY = {"pan": 50, "email": 40, "card": 30, "aadhaar": 20, "phone": 10}


@dataclass(frozen=True)
class Hit:
    start: int
    end: int
    kind: str

    @property
    def priority(self) -> int:
        return PRIORITY[self.kind]


def luhn_ok(raw: str) -> bool:
    digits = [int(char) for char in raw if char.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    double = False
    for digit in reversed(digits):
        if double:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
        double = not double
    return total % 10 == 0


def find_hits(text: str) -> list[Hit]:
    found: list[Hit] = []
    for pattern, kind in (
        (EMAIL, "email"),
        (PAN, "pan"),
        (AADHAAR, "aadhaar"),
        (PHONE, "phone"),
    ):
        for match in pattern.finditer(text):
            found.append(Hit(match.start(), match.end(), kind))
    for match in CARD.finditer(text):
        if luhn_ok(match.group()):
            found.append(Hit(match.start(), match.end(), "card"))
    return _resolve(found)


def _resolve(hits: list[Hit]) -> list[Hit]:
    """Drop overlaps. Prefer the higher-priority hit, then the longer one."""
    ordered = sorted(hits, key=lambda hit: (-hit.priority, -(hit.end - hit.start), hit.start))
    kept: list[Hit] = []
    spans: list[tuple[int, int]] = []
    for hit in ordered:
        if any(hit.start < end and hit.end > start for start, end in spans):
            continue
        kept.append(hit)
        spans.append((hit.start, hit.end))
    kept.sort(key=lambda hit: hit.start)
    return kept


def redact(text: str) -> str:
    pieces: list[str] = []
    cursor = 0
    for hit in find_hits(text):
        pieces.append(text[cursor : hit.start])
        pieces.append(f"[{hit.kind}]")
        cursor = hit.end
    pieces.append(text[cursor:])
    return "".join(pieces)


def counts(text: str) -> dict[str, int]:
    tally = {kind: 0 for kind in PRIORITY}
    for hit in find_hits(text):
        tally[hit.kind] += 1
    return tally
