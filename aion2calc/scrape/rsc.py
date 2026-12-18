"""Helpers for reading Next.js App Router pages (React Server Component payloads).

Both metabot.gg and gamers4.life ship their data inside
``self.__next_f.push([1, "..."])`` script chunks.  The payload is a list of
``<hex id>:<json>`` rows that reference each other with ``$<id>`` / ``$L<id>``.
"""
from __future__ import annotations

import json
import re

_PUSH = re.compile(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', re.S)


def flight(html: str) -> str:
    """Concatenate and unescape all flight chunks of a page."""
    return "".join(json.loads('"' + c + '"') for c in _PUSH.findall(html))


def rows(data: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for r in re.split(r"\n(?=[0-9a-f]+:)", data):
        k, _, v = r.partition(":")
        out[k] = v
    return out


def extract_object(s: str, start: int) -> str:
    """Return the balanced ``{...}`` JSON object that starts at ``start``."""
    depth = 0
    in_str = esc = False
    for k in range(start, len(s)):
        c = s[k]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[start:k + 1]
    raise ValueError("unbalanced object")


def find_object(data: str, marker: str) -> dict:
    """Find the first JSON object beginning with ``marker`` (e.g. '{"boards":[')."""
    i = data.find(marker)
    if i < 0:
        raise KeyError(marker)
    return json.loads(extract_object(data, i))


_REF = re.compile(r"\$[0-9a-f]+")


def text_row(data: str, ref: str) -> str | None:
    """The text of row ``ref`` (``<id>:T<length>,<text>``), or None when it is no text row. A text row ends where
    its length (hexadecimal, in UTF-8 bytes) says, with no line end: the next row follows right after it."""
    m = re.search(rf"(?:^|\n){re.escape(ref)}:T([0-9a-f]+),", data) or re.search(rf"{re.escape(ref)}:T([0-9a-f]+),", data)
    if not m:
        return None
    size = int(m.group(1), 16)
    raw = data[m.end():m.end() + size].encode("utf-8")[:size]
    return raw.decode("utf-8", errors="ignore")


def resolve_text_refs(value, data: str):
    """``value`` (a JSON object read from a payload) with every ``"$<id>"`` string that points at a text row replaced
    by the row's text. A page names a long string by such a row: metabot.gg's class build pages give the most common
    build's Daevanion nodes that way since the 16 December 2026 update, and the class data kept the reference
    ("$157") in their place, so the typical top build had no Daevanion nodes (0.2.520). A string of the page's own
    that starts with "$" comes escaped as "$$", so it never reads as a reference."""
    if isinstance(value, dict):
        return {key: resolve_text_refs(item, data) for key, item in value.items()}
    if isinstance(value, list):
        return [resolve_text_refs(item, data) for item in value]
    if isinstance(value, str) and _REF.fullmatch(value):
        text = text_row(data, value[1:])
        return value if text is None else text
    return value


def _parse_row(v: str):
    if v.startswith("T"):
        m = re.match(r"T[0-9a-f]+,(.*)", v, re.S)
        return m.group(1) if m else v
    if v.startswith("I["):
        return None
    try:
        return json.loads(v)
    except Exception:
        return None


def text_lines(data: str) -> list[str]:
    """Resolve row references and return all visible text in document order.

    Besides ``$<id>`` and ``$L<id>`` a payload can point at a row as ``$@<id>`` (a chunk), ``$W<id>`` (a set) or
    ``$Q<id>`` (a map, whose values alone render). Next.js 16 pages (metabot.gg since late October 2026) reach their
    content through such maps, the router tree's ``"c":"$Q.."``, and keep each segment's rendered node under
    ``"d":{"r":...}``: a walk that followed only ``$``/``$L`` and skipped every ``d`` key (meant for SVG path data)
    read nothing past the page's root, and every metabot page came back as its URL segments."""
    rs = rows(data)
    cache: dict[str, object] = {}
    out: list[str] = []
    seen: set[str] = set()
    skip = {"className", "style", "href", "src", "d", "viewBox", "icon"}

    def walk(node, depth=0):
        if depth > 400:
            return
        if isinstance(node, str):
            m = re.fullmatch(r"\$([LQW@]?)([0-9a-f]+)", node)
            if m and m.group(2) in rs:
                k = m.group(2)
                if k in seen:
                    return
                seen.add(k)
                if k not in cache:
                    cache[k] = _parse_row(rs[k])
                value = cache[k]
                if m.group(1) == "Q" and isinstance(value, list):     # a map: [[key, value], ...]
                    value = [pair[1] for pair in value if isinstance(pair, list) and len(pair) == 2]
                walk(value, depth + 1)
            elif not node.startswith("$"):
                out.append(node)
            return
        if isinstance(node, list):
            if len(node) == 4 and node[0] == "$" and isinstance(node[3], dict):
                props = node[3]
                if "children" in props:
                    walk(props["children"], depth + 1)
                for kk, vv in props.items():
                    if kk != "children" and kk not in skip and isinstance(vv, (list, dict)):
                        walk(vv, depth + 1)
                return
            for x in node:
                walk(x, depth + 1)
        elif isinstance(node, dict):
            for kk, vv in node.items():
                if kk not in skip or isinstance(vv, dict):          # a segment's {"r": node}, not a path
                    walk(vv, depth + 1)

    walk(_parse_row(rs.get("0", "null")))
    return out
