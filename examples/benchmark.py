"""Run the approved v1 public benchmark once. Redirect stdout to a new JSON file."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPException
from itertools import count
import json
import sys
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from benchmark_cases import cases
from benchmark_score import _CARD, _url, score


ENDPOINT = "https://wikivibe.dev/mcp/"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class RequestFailed(Exception):
    pass


class Client:
    def __init__(self):
        self.http = build_opener(NoRedirect)
        self.ids = count(1)
        self.calls = Counter()
        self.errors = Counter()

    def rpc(self, method, params):
        number = next(self.ids)
        data = {"jsonrpc": "2.0", "id": number, "method": method, "params": params}
        request = Request(ENDPOINT, json.dumps(data).encode(), headers={
            "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
        try:
            with self.http.open(request, timeout=15) as response:
                reply = json.load(response)
        except HTTPError as error:
            raise RequestFailed(f"HTTP {error.code}") from error
        except (OSError, HTTPException) as error:
            raise RequestFailed(type(error).__name__) from error
        except ValueError as error:
            raise RequestFailed("invalid JSON") from error
        if not isinstance(reply, dict) or reply.get("id") != number or reply.get("error"):
            raise RequestFailed("JSON-RPC")
        result = reply.get("result")
        if not isinstance(result, dict):
            raise RequestFailed("invalid result")
        if result.get("isError"):
            raise RequestFailed("isError")
        return result

    def call(self, name, args):
        self.calls[name] += 1
        result = self.rpc("tools/call", {"name": name, "arguments": args})
        try:
            obj = json.loads(result["content"][0]["text"])
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise RequestFailed("invalid content") from error
        if not isinstance(obj, dict):
            raise RequestFailed("invalid object")
        return obj

    def measure(self, case, names):
        search, get = case["search"], case["get"]
        row = {"id": case["id"], "args": case["args"], "evaluated": False}
        if search not in names or get not in names:
            return {**row, "error": "tool unavailable"}
        try:
            result = self.call(search, case["args"])
            items = result.get(case["field"])
            if not isinstance(items, list):
                raise RequestFailed("invalid list")
            urls = [_url(item, _CARD[get]) for item in items[:3]]
        except (RequestFailed, ValueError) as error:
            self.errors[search] += 1
            return {**row, "error": str(error)}
        opened, errors = [], {}
        for pos, url in enumerate(urls):
            try:
                obj = self.call(get, {"locale": "ru", "url": url})
                if obj.get("found") is not False:
                    if obj.get("found") is not True or _url(obj.get(_CARD[get]), _CARD[get]) != url:
                        raise RequestFailed("invalid card")
            except (RequestFailed, ValueError) as error:
                self.errors[get] += 1
                errors[pos] = str(error)
                obj = None
            opened.append(obj)
        row.update(score(case, result, opened))
        for pos, error in errors.items():
            row["positions"][pos]["error"] = error
        return row


def summarize(rows):
    groups = {}
    for row in rows:
        keys = row["id"].split(".")
        for key in keys:
            group = groups.setdefault(key, Counter())
            group["planned"] += 1
            group["available"] += row.get("available", 0)
            group["returned"] += row.get("returned", 0)
            if row["evaluated"]:
                if row["false_positive"] is None:
                    group["positive"] += 1
                    group["hits"] += row["rank"] is not None
                else:
                    group["negative"] += 1
                    group["false_positive"] += row["false_positive"]
    return groups


def main():
    inputs = cases()
    digest = sha256(json.dumps(inputs, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
    client = Client()
    report = {"utc": datetime.now(timezone.utc).isoformat(), "endpoint": ENDPOINT,
              "cases_sha256": digest.hexdigest(), "corpus": None}
    init = client.rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                     "clientInfo": {"name": "wikivibe-search-benchmark", "version": "1"}})
    report["server"] = init["serverInfo"]
    report["tools"] = client.rpc("tools/list", {})["tools"]
    names = {item["name"] for item in report["tools"]}
    report["rows"] = [client.measure(case, names) for case in inputs]
    report["groups"] = summarize(report["rows"])
    report["calls"], report["errors"] = client.calls, client.errors
    json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return int(bool(client.errors) or any(not row["evaluated"] for row in report["rows"]))


if __name__ == "__main__":
    sys.exit(main())
