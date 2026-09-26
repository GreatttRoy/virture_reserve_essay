#!/usr/bin/env python3
"""Download publisher PDFs through an already-open Safari window (campus-network direct access)."""
from __future__ import annotations

import argparse
import base64
import csv
import json
import re
import subprocess
import time
from pathlib import Path

JS_STATE = r"""JSON.stringify({
  title: document.title,
  url: location.href,
  text: (document.body && document.body.innerText || "").slice(0, 2500),
  links: Array.from(document.querySelectorAll("a,button")).slice(0,300).map(a => ({
    text: (a.textContent || "").trim().slice(0,80),
    href: a.href || "",
    aria: a.getAttribute("aria-label") || ""
  })).filter(x => x.href || x.text)
})"""

JS_EXPORT = r"""
(() => {
  const url = location.href;
  const xhr = new XMLHttpRequest();
  xhr.open("GET", url, false);
  xhr.overrideMimeType("text/plain; charset=x-user-defined");
  xhr.send(null);
  const body = xhr.responseText || "";
  const type = xhr.getResponseHeader("content-type") || "";
  const ok = xhr.status === 200 && (/application\/pdf/i.test(type) || body.slice(0,5) === "%PDF-");
  if (!ok) return JSON.stringify({error: "not a pdf", status: xhr.status, type, head: body.slice(0,20)});
  const out = [];
  const chunk = 49152;
  for (let off = 0; off < body.length; off += chunk) {
    let bin = "";
    const end = Math.min(off + chunk, body.length);
    for (let i = off; i < end; i++) bin += String.fromCharCode(body.charCodeAt(i) & 255);
    out.push(btoa(bin));
  }
  return JSON.stringify({contentType: type, byteLength: body.length, base64: out.join("")});
})()
"""


def osa(script: str, timeout: int = 90) -> str:
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout, check=False)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "osascript failed").strip())
    return r.stdout.strip()


def js(code: str, timeout: int = 90) -> str:
    return osa(f'tell application "Safari" to do JavaScript {json.dumps(code)} in current tab of front window', timeout)


def open_url(url: str) -> None:
    osa(f'tell application "Safari" to set URL of current tab of front window to {json.dumps(url)}', 60)


def state() -> dict:
    return json.loads(js(JS_STATE, 60))


def bucket(doi: str) -> str:
    d = (doi or "").lower()
    if d.startswith("10.1109"):
        return "ieee"
    if d.startswith("10.1016"):
        return "sciencedirect"
    if d.startswith("10.3390"):
        return "mdpi"
    if d.startswith("10.48550"):
        return "arxiv"
    return "other"


def find_pdf_link(pub: str, st: dict) -> str:
    links = st.get("links", [])
    if pub == "ieee":
        for l in links:
            h = l.get("href", "")
            if "stampPDF/getPDF.jsp" in h:
                return h
        for l in links:
            h = l.get("href", "")
            if "stamp/stamp.jsp" in h:
                m = re.search(r"arnumber=(\d+)", h)
                if m:
                    return f"https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber={m.group(1)}&ref="
                return h
        for l in links:
            if re.search(r"\bPDF\b|Download PDF", f"{l.get('text','')} {l.get('aria','')}", re.I) and l.get("href"):
                return l["href"]
    if pub == "sciencedirect":
        for l in links:
            h = l.get("href", "")
            if "pdf.sciencedirectassets.com" in h and "main.pdf" in h:
                return h
        for l in links:
            if re.search(r"View\s*PDF|Download\s*PDF", f"{l.get('text','')} {l.get('aria','')}", re.I) and l.get("href"):
                return l["href"]
    if pub == "mdpi":
        for l in links:
            if re.search(r"pdf|download", l.get("text", ""), re.I) and "mdpi.com" in l.get("href", ""):
                return l["href"]
        for l in links:
            if re.search(r"mdpi\.com/\d+/\d+/\d+/\d+/pdf", l.get("href", "")):
                return l["href"]
        u = st.get("url", "")
        m = re.match(r"(https://www\.mdpi\.com/[\d-]+/\d+/\d+/\d+)", u)
        if m:
            return m.group(1) + "/pdf"
    return ""


def access_problem(st: dict) -> str:
    low = (st.get("text") or "").lower()
    if "are you a robot" in low or "captcha" in low or "人机验证" in low or "verify you are human" in low:
        return "captcha"
    if "sign in or purchase" in low or "institutional sign in" in low:
        return "needs-manual-login"
    if "access denied" in low or "you don't have access" in low:
        return "needs-manual-login"
    return ""


JS_EXPORT_FROM = r"""
(() => {
  const url = URL_PLACEHOLDER;
  const xhr = new XMLHttpRequest();
  xhr.open("GET", url, false);
  xhr.overrideMimeType("text/plain; charset=x-user-defined");
  xhr.send(null);
  const body = xhr.responseText || "";
  const type = xhr.getResponseHeader("content-type") || "";
  const ok = xhr.status === 200 && (/application\/pdf/i.test(type) || body.slice(0,5) === "%PDF-");
  if (!ok) return JSON.stringify({error: "not a pdf", status: xhr.status, type, head: body.slice(0,40)});
  const out = [];
  const chunk = 49152;
  for (let off = 0; off < body.length; off += chunk) {
    let bin = "";
    const end = Math.min(off + chunk, body.length);
    for (let i = off; i < end; i++) bin += String.fromCharCode(body.charCodeAt(i) & 255);
    out.push(btoa(bin));
  }
  return JSON.stringify({contentType: type, byteLength: body.length, base64: out.join("")});
})()
"""


def _decode(raw: str, target: Path) -> tuple[bool, str]:
    if not raw.strip():
        return False, "empty JS result"
    payload = json.loads(raw)
    if payload.get("error"):
        return False, f"{payload['error']} (status={payload.get('status')} type={payload.get('type')})"
    data = base64.b64decode(payload["base64"])
    if not data.lstrip().startswith(b"%PDF-"):
        return False, "bytes are not a PDF"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return True, f"{len(data)} bytes {payload.get('contentType','')}"


def wait_for_article(pub: str, timeout: float = 90.0) -> dict:
    deadline = time.time() + timeout
    last = {}
    hold = ("请稍候", "just a moment", "attention required", "checking your browser", "正在验证")
    while time.time() < deadline:
        try:
            last = state()
        except Exception:
            time.sleep(3)
            continue
        title = (last.get("title") or "").lower()
        url = last.get("url", "")
        blocked = any(h in title for h in hold)
        ready_url = (
            ("/document/" in url or "stamp" in url) if pub == "ieee"
            else ("/science/article/pii/" in url or "sciencedirectassets" in url) if pub == "sciencedirect"
            else bool(url)
        )
        if not blocked and ready_url and (last.get("links") or pub != "ieee"):
            return last
        time.sleep(3)
    return last


def export_pdf_from(url: str, target: Path) -> tuple[bool, str]:
    code = JS_EXPORT_FROM.replace("URL_PLACEHOLDER", json.dumps(url))
    try:
        return _decode(js(code, 180), target)
    except Exception as exc:  # noqa: BLE001
        return False, f"same-origin export failed: {exc}"


def export_pdf(target: Path) -> tuple[bool, str]:
    raw = js(JS_EXPORT, 120)
    if not raw.strip():
        return False, "empty JS result"
    payload = json.loads(raw)
    if payload.get("error"):
        return False, f"{payload['error']} (status={payload.get('status')} type={payload.get('type')})"
    data = base64.b64decode(payload["base64"])
    if not data.lstrip().startswith(b"%PDF-"):
        return False, "bytes are not a PDF"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return True, f"{len(data)} bytes {payload.get('contentType','')}"


def pdf_info(p: Path) -> str:
    try:
        out = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout
        m = re.search(r"^Pages:\s*(\d+)", out, re.M)
        return m.group(1) if m else ""
    except Exception:
        return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ranks", required=True)
    ap.add_argument("--delay", type=float, default=6.0)
    arg = ap.parse_args()
    folder = Path(__file__).resolve().parent.parent
    rows = list(csv.DictReader(open(folder / "papers.tsv", encoding="utf-8"), delimiter="\t"))
    wanted = {int(x) for x in arg.ranks.split(",") if x.strip()}
    results = []
    for row in rows:
        rank = int(row["rank"])
        if rank not in wanted:
            continue
        pub = bucket(row["doi"])
        article = row["article_url"] or (f"https://doi.org/{row['doi']}" if row["doi"] else "")
        target = folder / "pdfs" / row["target_filename"]
        log = {"rank": rank, "publisher": pub, "article": article}
        try:
            open_url(article)
            time.sleep(arg.delay)
            st = wait_for_article(pub)
            log["page_title"] = st.get("title", "")[:160]
            log["page_url"] = st.get("url", "")
            pdf_link = find_pdf_link(pub, st)
            problem = "" if pdf_link else access_problem(st)
            if not pdf_link and pub == "ieee":
                m = re.search(r"/document/(\d+)", st.get("url", ""))
                if m:
                    pdf_link = f"https://ieeexplore.ieee.org/stampPDF/getPDF.jsp?tp=&arnumber={m.group(1)}&ref="
            log["pdf_link"] = (pdf_link or "")[:120]
            if problem:
                log.update(status=problem, reason=f"page indicates {problem}")
            elif not pdf_link:
                log.update(status="needs-manual-check", reason="no PDF link found")
            else:
                ok, reason = export_pdf_from(pdf_link, target)
                if not ok:
                    open_url(pdf_link)
                    time.sleep(arg.delay)
                    ok2, reason2 = export_pdf(target)
                    if not ok2:
                        time.sleep(arg.delay)
                        ok2, reason2 = export_pdf(target)
                    ok, reason = ok2, reason2
                log.update(status="downloaded" if ok else "failed", reason=reason,
                           pages=pdf_info(target) if ok else "", saved=str(target) if ok else "")
        except Exception as exc:  # noqa: BLE001
            log.update(status="failed", reason=str(exc)[:200])
        results.append(log)
        print(json.dumps(log, ensure_ascii=False))
        (folder / "logs" / "browser_download_log.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
