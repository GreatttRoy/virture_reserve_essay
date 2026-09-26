#!/usr/bin/env python3
"""Look for legal free versions (OpenAlex locations + arXiv search) for each paper."""
from __future__ import annotations
import csv, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "free-version-finder/1.0 (mailto:researcher@example.edu)"}


def get(url: str, timeout: int = 30):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def get_json(url: str):
    return json.loads(get(url).decode("utf-8", "replace"))


def openalex_locations(doi: str) -> list[str]:
    urls = []
    if not doi:
        return urls
    try:
        w = get_json(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}")
    except Exception:
        return urls
    for loc in [w.get("best_oa_location")] + (w.get("locations") or []):
        if not isinstance(loc, dict):
            continue
        for key in ("pdf_url", "landing_page_url"):
            u = loc.get(key)
            if u and loc.get("is_oa") and u not in urls:
                urls.append(u)
    return urls


def arxiv_search(title: str) -> list[str]:
    try:
        xml = get("http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": f'ti:"{title}"', "max_results": 3})).decode("utf-8", "replace")
    except Exception:
        return []
    out = []
    for m in re.finditer(r"<entry>(.*?)</entry>", xml, re.S):
        block = m.group(1)
        t = re.search(r"<title>(.*?)</title>", block, re.S)
        pid = re.search(r"<id>http://arxiv.org/abs/([^<]+)</id>", block)
        if not pid:
            continue
        norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
        if t and norm(t.group(1))[:60] == norm(title)[:60]:
            out.append(f"https://arxiv.org/pdf/{pid.group(1)}")
    return out


def main() -> int:
    rows = list(csv.DictReader(open(FOLDER / "papers.tsv", encoding="utf-8"), delimiter="\t"))
    report = {}
    for row in rows:
        rank = int(row["rank"])
        found = arxiv_search(row["title"]) + openalex_locations(row.get("doi", ""))
        found = list(dict.fromkeys(found))
        report[rank] = found
        print(f"[{rank:02d}] {row['title'][:52]:54s} -> {found[:2] if found else 'none'}")
        time.sleep(1.0)
    (FOLDER / "metadata" / "free_versions.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
