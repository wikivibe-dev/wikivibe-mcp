"""Load the v1 client benchmark from its Markdown specification, not the results table."""

import json
import re
from pathlib import Path


_SPEC = Path(__file__).resolve().parents[1] / "docs" / "search-benchmark-v1.md"
_GROUPS = tuple("ADSTR")
_KINDS = ("name", "task", "ambiguous", "negative")
_PATH = r"/ru/(?:[a-z0-9-]+/)+"


def _table(block, header, ids):
    lines = block.splitlines()
    width = header.count("|") - 1
    if len(lines) != len(ids) + 2 or lines[:2] != [header, "|---" * width + "|"]:
        raise ValueError(f"{_SPEC.name}: expected v1 table {header} with {len(ids)} rows")
    rows = {}
    for key, line in zip(ids, lines[2:]):
        cells = [cell.strip() for cell in line.split("|")]
        if (len(cells) != width + 2 or cells[0] or cells[-1]
                or cells[1] != key or not all(cells[1:-1])):
            raise ValueError(f"{_SPEC.name}: invalid row for {key} in {header}")
        rows[key] = cells[2:-1]
    return rows


def cases() -> list[dict]:
    """Return 20 search cases and three project profiles in specification order."""
    text = _SPEC.read_text(encoding="utf-8")
    _, start, rest = text.partition("\n## Входы и эталоны\n")
    inputs, end, rules = rest.partition("\n## Как измерять\n")
    blocks = inputs.strip().split("\n\n")
    if not start or not end or len(blocks) != 6 or '`{"locale":"ru","limit":3}`' not in rules:
        raise ValueError(f"{_SPEC.name}: expected v1 inputs and measurement rules")
    intro, queries, paths, methods, profile_rules, profiles = blocks
    if ", ".join(f"`{kind}`" for kind in _KINDS) not in intro:
        raise ValueError(f"{_SPEC.name}: unexpected query order")
    origin = re.match(r"К путям ниже добавляется `(https://wikivibe\.dev)`", paths)
    extra = re.search(rf"Для P1/P2 допустимы S и `({_PATH})`\.", profile_rules)
    if not origin or not extra or "`recommend_skills_for_project`" not in profile_rules:
        raise ValueError(f"{_SPEC.name}: invalid origin or recommendation rules")
    base = origin[1]
    queries = _table(queries, "| ID | Точное имя | Задача | Неоднозначность | Нет результата |", _GROUPS)
    methods = _table(methods, "| ID | Поиск → массив → чтение | Допустимый путь | Не засчитывать |", _GROUPS)
    profiles = _table(profiles, "| ID | Сигнал | Аргументы | Ожидание |", ("P1", "P2", "P3"))

    common = {"locale": "ru", "limit": 3}
    result = []
    targets = {}
    for group, values in queries.items():
        route, path, _ = methods[group]
        match = re.fullmatch(r"`(search_[a-z_]+)` → `([a-z_]+)` → `(get_[a-z_]+)`", route)
        if not match or not re.fullmatch(rf"`{_PATH}`", path):
            raise ValueError(f"{_SPEC.name}: invalid route or path for {group}")
        search, field, get = match.groups()
        targets[group] = base + path[1:-1]
        for kind, query in zip(_KINDS, values):
            result.append({
                "id": f"{group}.{kind}", "search": search, "get": get, "field": field,
                "args": {**common, "query": query},
                "expected": [] if kind == "negative" else [targets[group]],
            })

    for key, (_, raw, _) in profiles.items():
        if not re.fullmatch(r"`\{[^`]*\}`", raw):
            raise ValueError(f"{_SPEC.name}: expected JSON object for {key}")
        args = json.loads(raw[1:-1])
        fields = {"P1": {"goal", "frameworks", "dependencies", "files"}, "P2": {"goal"}, "P3": set()}
        if args.keys() != fields[key]:
            raise ValueError(f"{_SPEC.name}: unexpected profile arguments for {key}")
        result.append({
            "id": key, "search": "recommend_skills_for_project", "get": "get_skill",
            "field": "recommended", "args": {**common, **args},
            "expected": [] if key == "P3" else [targets["S"], base + extra[1]],
        })
    return result
