"""Offline scoring of one public search-benchmark-v1 response."""

import re
from urllib.parse import urlsplit


_CARD = {
    "get_article": "article",
    "get_design_template": "template",
    "get_repository": "repository",
    "get_skill": "skill",
    "get_tool": "tool",
}


def _url(item, kind):
    if not isinstance(item, dict):
        raise ValueError("expected a result object")
    url = item.get("url")
    if kind == "article":
        url = item.get("canonicalUrl", url)
    if not isinstance(url, str) or re.search(r"\s", url):
        raise ValueError("invalid result URL")
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("expected an absolute result URL")
    return url


def _card(result, kind, url):
    if not isinstance(result, dict) or result.get("found") is not True:
        return None
    card = result.get(kind)
    try:
        return card if _url(card, kind) == url else None
    except ValueError:
        # A bad read affects availability, not the validity of the search.
        return None


def _text(value):
    if isinstance(value, str):
        yield re.sub(r"https?://\S+", "", value, flags=re.I)
    elif isinstance(value, list):
        for item in value:
            yield from _text(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _text(item)


def _matches_project(card):
    fields = ("stacks", "stack", "techStack", "description", "shortDescription", "summary")
    text = " ".join(part for key in fields for part in _text(card.get(key)))
    return all(re.search(pattern, text, re.I) for pattern in (r"\bpython\b", r"\brag\b"))


def _general(result):
    label = result.get("label")
    return (
        result.get("personalized") is False
        or result.get("mode") == "general"
        or (isinstance(label, str) and label.strip().casefold() == "общая подборка")
    )


def score(case, response, opened):
    """Keep positions intact; only an unreadable eligible skill can obscure rank."""
    field = case["field"]
    if not isinstance(response, dict) or not isinstance(response.get(field), list):
        raise ValueError(f"expected a {field} array")
    items = response[field][:3]
    if not isinstance(opened, list) or len(opened) != len(items):
        raise ValueError("expected one read outcome per top-three position")

    kind = _CARD[case["get"]]
    expected = case["expected"]
    available = 0
    evaluated = True
    rank = None
    positions = []
    for position, (item, result) in enumerate(zip(items, opened), 1):
        url = _url(item, kind)
        card = _card(result, kind, url)
        available += card is not None
        entry = {"url": url, "available": card is not None}
        if field == "recommended" and card is not None:
            entry["python_and_rag"] = _matches_project(card)
        positions.append(entry)
        if rank is not None or not evaluated or url not in expected:
            continue
        if field == "recommended":
            if card is None:
                evaluated = False
                continue
            if not entry["python_and_rag"]:
                continue
        rank = position

    false_positive = None
    if not expected:
        false_positive = bool(items)
        if case["id"] == "P3" and items:
            false_positive = not _general(response) and not all(map(_general, items))

    return {
        "rank": rank,
        "evaluated": evaluated,
        "false_positive": false_positive,
        "available": available,
        "returned": len(items),
        "positions": positions,
    }
