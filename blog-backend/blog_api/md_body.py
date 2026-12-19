"""Convert a Markdown draft into the frontend's body-block format.

The blog-ui PostPage.jsx renders body blocks of these shapes:
  {"t": "p"|"h2"|"quote"|"pre", "v": str}
  {"t": "ul", "items": [str, ...]}
  {"t": "hr"}

Mapping from Markdown:
  # / ## ...   -> h2        (every heading level becomes h2; the frontend only styles h2)
  paragraph    -> p
  - / * list   -> ul (consecutive lines grouped into one block)
  ``` fence    -> pre       (fenced code, language tag dropped)
  > quote      -> quote     (consecutive lines merged)
  --- ***      -> hr
"""

import re


def _clean_inline(text: str) -> str:
    """Strip inline markdown the frontend renders as plain text.

    Replacements use a function, not a template string: a backreference like
    r"\\1" is safe, but the captured text itself can contain backslashes that
    re.sub would interpret (e.g. "```bash" -> "\\bash" -> backspace + "ash").
    """

    def sub(pattern, repl, s):
        return re.sub(pattern, lambda m: repl(m), s)

    # `code` -> code (keep text). Only single backticks: a ``` fence is a
    # block marker handled by the caller, never inline code.
    text = sub(r"(?<!`)`([^`\n]+)`(?!`)", lambda m: m.group(1), text)
    # **bold** / *italic* / _italic_ -> plain
    text = sub(r"\*\*([^*]+)\*\*", lambda m: m.group(1), text)
    text = sub(r"\*([^*]+)\*", lambda m: m.group(1), text)
    text = sub(r"(?<!\w)_([^_]+)_(?!\w)", lambda m: m.group(1), text)
    # [label](url) -> label
    text = sub(r"\[([^\]]+)\]\([^)]*\)", lambda m: m.group(1), text)
    return text.strip()


def markdown_to_body(source: str):
    """Parse markdown text into a list of body blocks."""
    blocks = []
    lines = source.replace("\r\n", "\n").split("\n")
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # fenced code block
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing fence
            blocks.append({"t": "pre", "v": "\n".join(code_lines)})
            continue

        # horizontal rule
        if stripped in ("---", "***", "___"):
            blocks.append({"t": "hr"})
            i += 1
            continue

        # heading -> h2 (any level)
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            text = _clean_inline(m.group(2))
            if text:
                blocks.append({"t": "h2", "v": text})
            i += 1
            continue

        # blockquote
        if stripped.startswith(">"):
            quote_lines = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            text = " ".join(x.strip() for x in quote_lines if x.strip())
            if text:
                blocks.append({"t": "quote", "v": text})
            continue

        # unordered list
        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append(_clean_inline(re.sub(r"^\s*[-*+]\s+", "", lines[i])))
                i += 1
            if items:
                blocks.append({"t": "ul", "items": items})
            continue

        # blank line
        if not stripped:
            i += 1
            continue

        # paragraph: gather until blank line or a new block start
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("```")
                or nxt.startswith(">")
                or re.match(r"^#{1,6}\s+", nxt)
                or re.match(r"^\s*[-*+]\s+", lines[i])
                or nxt in ("---", "***", "___")
            ):
                break
            para_lines.append(nxt)
            i += 1
        text = _clean_inline(" ".join(para_lines))
        if text:
            blocks.append({"t": "p", "v": text})

    return blocks


def body_to_markdown(blocks) -> str:
    """Reverse mapping: body blocks back into editable markdown.

    Used to pre-fill the editor when editing an existing post.
    """
    out = []
    for b in blocks or []:
        t = b.get("t")
        if t == "h2":
            out.append(f"## {b.get('v', '')}")
        elif t == "p":
            out.append(b.get("v", ""))
        elif t == "quote":
            out.append(f"> {b.get('v', '')}")
        elif t == "pre":
            out.append("```\n" + b.get("v", "") + "\n```")
        elif t == "ul":
            for item in b.get("items", []):
                out.append(f"- {item}")
        elif t == "hr":
            out.append("---")
        out.append("")  # blank line between blocks
    return "\n".join(out).strip() + "\n"