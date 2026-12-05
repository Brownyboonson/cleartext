"""Read text and print it with identifiers masked.

    python -m cleartext note.txt
    python -m cleartext < note.txt
    python -m cleartext --counts note.txt
"""

from __future__ import annotations

import sys

from .redact import counts, redact


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    show_counts = False
    if "--counts" in args:
        show_counts = True
        args.remove("--counts")
    if len(args) > 1:
        print("Usage: python -m cleartext [--counts] [file]", file=sys.stderr)
        return 2

    if len(args) == 1:
        with open(args[0], encoding="utf-8") as handle:
            text = handle.read()
    else:
        text = sys.stdin.read()

    sys.stdout.write(redact(text))
    if text and not text.endswith("\n"):
        sys.stdout.write("\n")
    if show_counts:
        tally = counts(text)
        parts = [f"{kind} {tally[kind]}" for kind in ("email", "phone", "pan", "aadhaar", "card") if tally[kind]]
        print("masked: " + (", ".join(parts) if parts else "nothing"), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
