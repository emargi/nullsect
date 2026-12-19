"""Estimate reading time for a post.

The frontend renders `body` as blocks, so the block array is the canonical
source of truth. A markdown string is also accepted (that is what the admin
editor holds before it is converted), so the estimate works on either form.

Counting rules:
  - Prose (p, quote, h2, list items) counts at PROSE_WPM.
  - Code (pre blocks) counts slower, at CODE_WPM: people read code line by
    line, not in a flow.
  - Headings and rules carry no reading load of their own; a heading's words
    are already short and are counted only as prose.
  - Images and other unknown block types are ignored.

The result is rounded up to a whole minute, with a floor of 1, and returned
as the display string the frontend expects, e.g. "8 min".
"""

import math
import re

# Words per minute. 200 is the common prose baseline; code is read slower.
PROSE_WPM = 200
CODE_WPM = 120

MIN_MINUTES = 1


def _word_count(text: str) -> int:
    """Count words in plain text, ignoring markdown punctuation."""
    if not text:
        return 0
    # Strip inline markdown that would otherwise attach to words.
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    return len(re.findall(r"\b[\w'’\-]+\b", text, re.UNICODE))


def _count_blocks(blocks) -> tuple[int, int]:
    """Return (prose_words, code_words) for a body block array."""
    prose = 0
    code = 0

    for block in blocks or []:
        if not isinstance(block, dict):
            continue
        kind = block.get("t")

        if kind == "pre":
            code += _word_count(block.get("v", ""))
        elif kind == "ul":
            for item in block.get("items") or []:
                prose += _word_count(str(item))
        elif kind in ("p", "quote", "h2", "h3"):
            prose += _word_count(block.get("v", ""))
        # "hr" and anything unknown add nothing.

    return prose, code


def _count_markdown(source: str) -> tuple[int, int]:
    """Return (prose_words, code_words) for a markdown string."""
    from .md_body import markdown_to_body

    return _count_blocks(markdown_to_body(source))


def estimate_minutes(source) -> int:
    """Reading time in whole minutes for a block array or markdown string."""
    if isinstance(source, str):
        prose, code = _count_markdown(source)
    else:
        prose, code = _count_blocks(source)

    total = prose / PROSE_WPM + code / CODE_WPM
    return max(MIN_MINUTES, math.ceil(total))


def format_read_time(source) -> str:
    """The display string stored in Post.read_time, e.g. '8 min'."""
    return f"{estimate_minutes(source)} min"


def word_counts(source) -> dict:
    """Diagnostics: the raw counts behind an estimate."""
    if isinstance(source, str):
        prose, code = _count_markdown(source)
    else:
        prose, code = _count_blocks(source)
    return {
        "prose_words": prose,
        "code_words": code,
        "minutes": estimate_minutes(source),
    }
