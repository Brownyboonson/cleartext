"""Mask a few structured identifiers in plain text."""

from .redact import find_hits, redact

__all__ = ["find_hits", "redact"]
