#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["beautifulsoup4>=4.12,<5"]
# ///
"""Чтение публичной статьи: uv run examples/read_article.py URL

Или python3 examples/read_article.py URL с установленным beautifulsoup4.
Пример: python3 examples/read_article.py https://wikivibe.dev/ru/github/opdiff-perenosimost-operacij-pytorch/
Вывод — JSON. Код 0: получен текст статьи; 2: только фрагмент; 1: нет текста.
"""

import argparse
import json
import sys
from http.client import HTTPException
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from bs4 import BeautifulSoup


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


http = build_opener(NoRedirect)


def get_article(endpoint, url, limit):
    request = Request(endpoint, data=json.dumps({
        "jsonrpc": "2.0", "id": limit, "method": "tools/call",
        "params": {"name": "get_article", "arguments": {"url": url, "maxChars": limit}},
    }).encode(), headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with http.open(request, timeout=15) as response:
        reply = json.load(response)
    result = reply.get("result") if isinstance(reply, dict) else None
    if not isinstance(result, dict) or reply.get("error") or result.get("isError"):
        raise ValueError("Не удалось прочитать ответ get_article")
    data = result.get("structuredContent")
    if not isinstance(data, dict) or data.get("found") is not True:
        raise ValueError("get_article не вернул статью")
    article = data.get("article")
    if not isinstance(article, dict) or article.get("canonicalUrl") != url:
        raise ValueError("Не подтверждён запрошенный канонический адрес статьи")
    if (not isinstance(article.get("truncated"), bool) or not isinstance(article.get("body"), str)
            or not article["body"].strip()):
        raise ValueError("Не удалось определить полноту текста")
    print(f'maxChars={limit}: {len(article["body"])} символов, truncated={article["truncated"]}', file=sys.stderr)
    return article


def original(article, host):
    url = article.get("canonicalUrl")
    if not url:
        raise ValueError("В ответе MCP нет canonicalUrl для чтения оригинала")
    if not url.startswith(f"https://{host}/"):
        raise ValueError("Неожиданный адрес оригинала")
    with http.open(url, timeout=15) as response:
        page = BeautifulSoup(response.read().decode(), "html.parser")
    canonical = page.select_one('link[rel="canonical"]')
    modified = page.select_one('meta[property="article:modified_time"]')
    prose = page.select_one("article [data-entry-shell-prose]")
    if not canonical or canonical.get("href") != url or not modified or modified.get("content") != article["updated"]:
        raise ValueError("Не подтверждены адрес и редакция оригинала")
    if not prose or not prose.get_text(strip=True):
        raise ValueError("Текст оригинала не найден")
    for link in prose.select("a[href]"):
        link.append(f' ({link["href"]})')
    for block in prose.select("p, li, h2, h3, h4, pre, br, tr"):
        block.append("\n")
    return prose.get_text().strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Точная каноническая HTTPS-ссылка на статью WikiVibe")
    url = parser.parse_args().url
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in {"wikivibe.ru", "wikivibe.dev"}:
        parser.error("Нужна ссылка https://wikivibe.ru/… или https://wikivibe.dev/…")
    endpoint = f"https://{parsed.netloc}/mcp/"
    article = get_article(endpoint, url, 8000)
    source = "get_article"
    body = article["body"]
    boundary = "MCP вернул текст без обрезки."
    partial = False
    if article["truncated"]:
        try:
            # Повтор возвращает начало заново, а не следующую страницу.
            retry = get_article(endpoint, url, 20000)
            if not isinstance(article.get("updated"), str) or not article["updated"].strip():
                raise ValueError("Без updated нельзя подтвердить редакцию статьи")
            if retry.get("updated") != article["updated"]:
                raise ValueError("Между запросами изменилась или пропала редакция статьи (updated)")
            article = retry
            body = article["body"]
            if article["truncated"]:
                body = original(article, parsed.netloc)
                source = "canonicalUrl"
                boundary = "MCP вернул только начало. Текст взят с канонической страницы той же редакции."
        except (OSError, HTTPException, ValueError, KeyError) as error:
            partial = True
            boundary = f"Доступен только фрагмент MCP. Об остальной статье судить нельзя. Проверьте оригинал: {error}"
    print(json.dumps({"source": source, "canonicalUrl": article.get("canonicalUrl"), "updated": article.get("updated"),
                      "mcpTruncated": article["truncated"], "partial": partial, "boundary": boundary,
                      "body": body}, ensure_ascii=False))
    return 2 if partial else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, HTTPException, ValueError, KeyError) as error:
        sys.exit(f"Статью прочитать не удалось: {error}")
