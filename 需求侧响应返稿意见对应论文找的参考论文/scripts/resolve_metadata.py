#!/usr/bin/env python3
"""Resolve DOIs and OA locations for rows in papers.tsv via Crossref + OpenAlex."""
from __future__ import annotations

import csv
import difflib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
PAPERS = FOLDER / "papers.tsv"
META = FOLDER / "metadata"
UA = "paper-metadata-resolver/1.0 (mailto:researcher@example.edu)"


def get_json(url: str, timeout: int = 30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def sim(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def crossref_by_title(title: str):
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(
        {"query.bibliographic": title, "rows": 5, "select": "DOI,title,container-title,issued,type,URL,author"}
    )
    try:
        data = get_json(url)
    except Exception as exc:  # noqa: BLE001
        return None, f"crossref error: {exc}"
    best, best_score = None, 0.0
    for item in data.get("message", {}).get("items", []):
        cand = (item.get("title") or [""])[0]
        score = sim(title, cand)
        if score > best_score:
            best, best_score = item, score
    if best is None or best_score < 0.72:
        return None, f"crossref no confident match (best={best_score:.2f})"
    return {"item": best, "score": best_score}, ""


def crossref_by_doi(doi: str):
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"
    try:
        data = get_json(url)
    except Exception as exc:  # noqa: BLE001
        return None, f"crossref doi error: {exc}"
    return {"item": data.get("message", {}), "score": 1.0}, ""


def openalex_by_doi(doi: str):
    url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}"
    try:
        return get_json(url), ""
    except Exception as exc:  # noqa: BLE001
        return None, f"openalex error: {exc}"


def openalex_by_title(title: str):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": title, "per-page": 5, "select": "id,doi,title,publication_year,open_access,best_oa_location,primary_location,locations"}
    )
    try:
        data = get_json(url)
    except Exception as exc:  # noqa: BLE001
        return None, f"openalex search error: {exc}"
    best, best_score = None, 0.0
    for item in data.get("results", []):
        score = sim(title, item.get("title") or "")
        if score > best_score:
            best, best_score = item, score
    if best is None or best_score < 0.72:
        return None, f"openalex no confident match (best={best_score:.2f})"
    return {"item": best, "score": best_score}, ""


def oa_pdf_urls(work: dict) -> list[str]:
    urls: list[str] = []
    for loc in [work.get("best_oa_location")] + (work.get("locations") or []):
        if not loc:
            continue
        for key in ("pdf_url", "landing_page_url"):
            u = loc.get(key)
            if u and u not in urls and (key == "pdf_url" or loc.get("is_oa")):
                urls.append(u)
    return urls


def main() -> int:
    META.mkdir(exist_ok=True)
    rows = list(csv.DictReader(open(PAPERS, encoding="utf-8"), delimiter="\t"))
    for row in rows:
        rank = int(row["rank"])
        title = row["title"]
        doi = (row.get("doi") or "").strip()
        log: dict = {"rank": rank, "title": title, "resolved": {}}
        cr = None
        if doi:
            cr, err = crossref_by_doi(doi)
            if err:
                log["crossref_error"] = err
        else:
            cr, err = crossref_by_title(title)
            if err:
                log["crossref_error"] = err
        if cr:
            item = cr["item"]
            found_doi = item.get("DOI", "")
            if found_doi and not doi:
                row["doi"] = found_doi
                doi = found_doi
            row["article_url"] = row.get("article_url") or item.get("URL", "")
            ct = (item.get("container-title") or [""])[0]
            if ct and (not row.get("journal") or row["journal"] in ("IEEE", "CNKI", "")):
                row["journal"] = ct
            year = ""
            for k in ("published-print", "published-online", "issued"):
                parts = (item.get(k) or {}).get("date-parts") or [[None]]
                if parts and parts[0] and parts[0][0]:
                    year = str(parts[0][0])
                    break
            if year:
                row["year"] = row.get("year") or year
            log["resolved"]["crossref"] = {
                "doi": found_doi, "title": (item.get("title") or [""])[0],
                "journal": ct, "year": year, "score": cr["score"], "url": item.get("URL", ""),
            }
        oa, err = None, ""
        if doi:
            oa, err = openalex_by_doi(doi)
            if err or not oa:
                oa, err = openalex_by_title(title)
        else:
            oa, err = openalex_by_title(title)
        if oa:
            work = oa.get("item") if isinstance(oa, dict) and "item" in oa else oa
            pdfs = oa_pdf_urls(work)
            log["resolved"]["openalex"] = {
                "id": work.get("id"), "doi": work.get("doi"), "title": work.get("title"),
                "year": work.get("publication_year"), "is_oa": (work.get("open_access") or {}).get("is_oa"),
                "oa_status": (work.get("open_access") or {}).get("oa_status"), "pdf_urls": pdfs,
            }
            if pdfs and not (row.get("local_pdf") or "").strip():
                row["notes"] = (row.get("notes", "") + f" | OA: {pdfs[0]}").strip(" |")
        elif err:
            log["openalex_error"] = err
        slug = re.sub(r"[^a-z0-9]+", "_", norm(title))[:60].strip("_")
        (META / f"{rank:02d}_{slug}.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{rank:02d}] doi={row.get('doi','')!r} oa={log.get('resolved',{}).get('openalex',{}).get('is_oa')} journal={row.get('journal','')!r}")
        time.sleep(1.0)
    with open(PAPERS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
