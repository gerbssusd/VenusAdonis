#!/usr/bin/env python3
"""
fetch_images.py  —  download every image the Venus and Adonis decks use.

Reads   data/images.manifest.json
Writes  public/images/<file>               (the image, resized to <= 1600 px wide)
        data/images.manifest.json          ('resolved' block: real source URL, license, artist)
        public/images/CREDITS.md           (MLA 9 image credits, ready to paste)

Resolution order for each image
  1. direct_url        (e.g., Standard Ebooks cover)
  2. page_url          (Folger Digital Collections / Shakespeare Documented: og:image or IIIF)
  3. commons_title     (exact Wikimedia Commons file)
  4. commons_search / query  (Commons search, free licenses only; optional 'require' regex on the description)
  5. archive_item + archive_page (Internet Archive page image by printed page number)
Each source is tried in turn until one returns a real JPEG/PNG.

Only the Python standard library is required. If Pillow is installed, images are
re-encoded as progressive JPEG and you can pass --placeholders to draw titled
placeholder plates for anything that could not be fetched.

Usage
  python3 scripts/fetch_images.py                 # fetch what is missing
  python3 scripts/fetch_images.py --force         # re-fetch everything
  python3 scripts/fetch_images.py --only titian anemone
  python3 scripts/fetch_images.py --dry-run       # show what would be chosen
  python3 scripts/fetch_images.py --placeholders  # draw plates for failures (needs Pillow)
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "images.manifest.json"
OUT = ROOT / "public" / "images"
API = "https://commons.wikimedia.org/w/api.php"
UA = "VenusAdonisCourseDeck/1.0 (educational use; slidev image fetcher)"
WIDTH = 1600
FREE = re.compile(r"(public domain|^pd|cc0|cc[- ]by(?![- ]nc)|cc[- ]by[- ]sa|no restrictions)", re.I)

C = {"ok": "\033[32m", "warn": "\033[33m", "err": "\033[31m", "dim": "\033[2m", "end": "\033[0m"}


def say(kind: str, msg: str) -> None:
    print(f"{C.get(kind, '')}{msg}{C['end']}", flush=True)


def get(url: str, *, binary: bool = False, tries: int = 4):
    delay = 1.5
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
                return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < tries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            raise
        except urllib.error.URLError:
            if attempt < tries - 1:
                time.sleep(delay)
                delay *= 2
                continue
            raise


def strip_tags(s: str | None) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def commons_info(params: dict) -> list[dict]:
    base = {
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime|size", "iiurlwidth": str(WIDTH),
    }
    base.update(params)
    data = json.loads(get(API + "?" + urllib.parse.urlencode(base)))
    pages = (data.get("query") or {}).get("pages") or {}
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [None])[0]
        if not ii:
            continue
        meta = ii.get("extmetadata") or {}
        out.append({
            "title": p.get("title", ""),
            "mime": ii.get("mime", ""),
            "download": ii.get("thumburl") or ii.get("url"),
            "source_url": ii.get("descriptionurl"),
            "license": strip_tags((meta.get("LicenseShortName") or {}).get("value")),
            "artist": strip_tags((meta.get("Artist") or {}).get("value")),
            "credit": strip_tags((meta.get("Credit") or {}).get("value"))[:200],
            "description": strip_tags((meta.get("ImageDescription") or {}).get("value")),
            "width": ii.get("width", 0),
        })
    return out


def score(candidate: dict, item: dict) -> float:
    words = set(re.findall(r"[a-z]{3,}", (item.get("query", "") + " " + item.get("title", "")).lower()))
    title = candidate["title"].lower()
    s = sum(1 for w in words if w in title)
    if candidate["mime"] in ("image/jpeg", "image/png"):
        s += 2
    if candidate["width"] >= 1000:
        s += 1
    if re.search(r"(detail|crop|frame|museum room|installation|\.pdf|\.djvu)", title):
        s -= 2
    return s


def resolve_commons(item: dict) -> dict | None:
    if item.get("commons_title"):
        hits = commons_info({"titles": item["commons_title"]})
        if hits:
            return hits[0]
    searches = list(item.get("commons_search", []))
    if item.get("query"):
        searches.append(f'{item["query"]} filetype:bitmap')
    need = re.compile(item["require"]) if item.get("require") else None
    for q in searches:
        hits = commons_info({"generator": "search", "gsrnamespace": "6", "gsrlimit": "20", "gsrsearch": q})
        hits = [h for h in hits if FREE.search(h["license"] or "") and h["mime"] in ("image/jpeg", "image/png")]
        if need:  # e.g. Internet Archive book images: titles are identical, so match the OCR'd description
            hits = [h for h in hits if need.search(h.get("description", "") + " " + h["title"])]
        if hits:
            return max(hits, key=lambda h: score(h, item))
    return None


def resolve_page(item: dict) -> dict | None:
    """Folger pages. Shakespeare Documented lists its scans under /document-images/ (its og:image is a
    generic site banner, so it is never used); other pages fall back to og:image or a IIIF/JPEG link."""
    url = item.get("page_url")
    if not url:
        return None
    try:
        page = get(url)
    except Exception as e:  # robots, 403, network
        say("warn", f"   {item['id']}: page_url not reachable ({e.__class__.__name__}); falling back")
        return None
    docs = list(dict.fromkeys(re.findall(r'(https?://[^"\'\s]+/document-images/[^"\'\s]+?\.jpe?g(?:\?itok=[\w-]+)?)', page)))
    docs = [d for d in docs if "thumbnail" not in d.lower()]
    if docs:
        pick = docs[min(item.get("page_image_index", 0), len(docs) - 1)]
    else:
        m = (re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', page)
             or re.search(r'(https?://[^"\'\s]+/iiif/[^"\'\s]+/full/[^"\'\s]+\.jpg)', page))
        if not m or re.search(r"hero|logo|banner", m.group(1), re.I):
            return None
        pick = m.group(1)
    return {"title": item["title"], "download": html.unescape(pick), "source_url": url,
            "license": item.get("license_note", "See source"), "artist": "", "credit": item.get("institution", "")}


def resolve_archive(item: dict) -> dict | None:
    """Internet Archive book page by its printed page number, via the item's _page_numbers.json."""
    ident, label = item.get("archive_item"), item.get("archive_page")
    if not ident or not label:
        return None
    meta = json.loads(get(f"https://archive.org/metadata/{ident}"))
    pn = next((f["name"] for f in meta.get("files", []) if f["name"].endswith("_page_numbers.json")), None)
    if not pn:
        return None
    pages = json.loads(get(f"https://archive.org/download/{ident}/{urllib.parse.quote(pn)}")).get("pages", [])
    idx = next((i for i, p in enumerate(pages) if str(p.get("pageNumber", "")).strip() == str(label)), None)
    if idx is None:
        return None
    return {"title": item["title"], "download": f"https://archive.org/download/{ident}/page/n{idx}_w1600.jpg",
            "source_url": f"https://archive.org/details/{ident}/page/{label}", "license": "Public domain",
            "artist": "", "credit": "Internet Archive"}


def candidates(item: dict):
    """Yield possible sources in order: direct URL, Folger page, Commons, Internet Archive."""
    if item.get("direct_url"):
        src = item.get("page_url") or item["direct_url"].rsplit("/downloads", 1)[0]
        yield {"title": item["title"], "download": item["direct_url"], "source_url": src,
               "license": item.get("license_note", "Public domain (CC0)"), "artist": "", "credit": item.get("institution", "")}
    for fn in (resolve_page, resolve_commons, resolve_archive):
        try:
            hit = fn(item)
        except Exception as e:
            say("warn", f"   {item['id']}: {fn.__name__} error {e}")
            hit = None
        if hit:
            yield hit


def resolve(item: dict) -> dict | None:
    return next(candidates(item), None)


def looks_like_image(blob: bytes) -> bool:
    return blob[:3] == b"\xff\xd8\xff" or blob[:8] == b"\x89PNG\r\n\x1a\n"


def save(blob: bytes, dest: Path) -> None:
    try:
        from PIL import Image  # optional
        import io
        im = Image.open(io.BytesIO(blob)).convert("RGB")
        if im.width > WIDTH:
            im = im.resize((WIDTH, round(im.height * WIDTH / im.width)))
        im.save(dest, "JPEG", quality=86, progressive=True, optimize=True)
    except ImportError:
        dest.write_bytes(blob)


def placeholder(item: dict, dest: Path) -> bool:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    w, h = 1600, 1000
    im = Image.new("RGB", (w, h), (90, 35, 87))
    d = ImageDraw.Draw(im)
    for x in range(0, w, 80):  # the chequered flower, 'purple ... chequer'd with white'
        for y in range(0, h, 80):
            if (x // 80 + y // 80) % 2 == 0:
                d.rectangle([x, y, x + 79, y + 79], fill=(104, 46, 100))
    try:
        f = ImageFont.truetype("DejaVuSerif.ttf", 54)
        g = ImageFont.truetype("DejaVuSans.ttf", 30)
    except OSError:
        f = g = ImageFont.load_default()
    d.text((90, 380), item["title"][:48], fill=(255, 255, 255), font=f)
    d.text((90, 470), f'{item.get("creator", "")} · {item.get("date", "")}', fill=(235, 220, 235), font=g)
    d.text((90, 520), "Image pending: run scripts/fetch_images.py", fill=(235, 220, 235), font=g)
    im.save(dest, "JPEG", quality=85)
    return True


def mla(item: dict) -> str:
    r = item.get("resolved") or {}
    creator = item.get("creator") or r.get("artist") or "Unknown artist"
    title = item["title"]
    title_fmt = title if title.startswith("“") else f"*{title}*"
    u = r.get("source_url") or ""
    site = ("Wikimedia Commons" if "wikimedia" in u else "Shakespeare Documented" if "shakespearedocumented" in u
            else "Folger Shakespeare Library" if "folger" in u else "Internet Archive" if "archive.org" in u
            else "Standard Ebooks" if "standardebooks" in u else "")
    url = re.sub(r"^https?://", "", r.get("source_url") or "")
    parts = [f"{creator.rstrip('.')}. {title_fmt}. {item.get('date', 'n.d.')}, {item.get('institution', '')}."]
    if site:
        parts.append(f"*{site}*, {url}.")
    lic = r.get("license")
    if lic:
        parts.append(f"License: {lic}.")
    return " ".join(parts)


def work(item: dict, args) -> tuple[str, str]:
    dest = OUT / item["file"]
    if dest.exists() and dest.stat().st_size > 20_000 and not args.force and item.get("resolved"):
        return "skip", item["id"]
    for hit in candidates(item):
        if args.dry_run:
            say("dim", f"   {item['id']:<16} ← {hit['title']}  [{hit.get('license')}]  {hit['download'][:90]}")
            return "dry", item["id"]
        try:
            blob = get(hit["download"], binary=True)
        except Exception as e:
            say("warn", f"   {item['id']}: download error {e}; trying next source")
            continue
        if not looks_like_image(blob) or len(blob) < 15_000:
            say("warn", f"   {item['id']}: source returned something that is not a usable image; trying next source")
            continue
        save(blob, dest)
        item["resolved"] = {k: hit.get(k) for k in ("title", "source_url", "license", "artist", "credit")}
        time.sleep(0.4)  # be polite
        return "ok", item["id"]
    if args.placeholders and placeholder(item, dest):
        return "placeholder", item["id"]
    return "fail", item["id"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*", help="ids to fetch")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--placeholders", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = [i for i in manifest["images"] if not args.only or i["id"] in args.only]
    say("dim", f"Fetching {len(items)} images into {OUT.relative_to(ROOT)}/")

    tally: dict[str, list[str]] = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(work, i, args): i for i in items}
        for fut in as_completed(futures):
            status, ident = fut.result()
            tally.setdefault(status, []).append(ident)
            kind = {"ok": "ok", "skip": "dim", "dry": "dim", "placeholder": "warn"}.get(status, "err")
            say(kind, f" {status:>11}  {ident}")

    if not args.dry_run:
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lines = ["# Image credits (MLA 9)", "",
                 "Generated by scripts/fetch_images.py from data/images.manifest.json.", ""]
        lines += [f"- {mla(i)}" for i in sorted(manifest["images"], key=lambda i: i.get("creator", ""))]
        (OUT / "CREDITS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    fails = tally.get("fail", [])
    if fails:
        say("err", f"\n{len(fails)} image(s) need attention: {', '.join(fails)}")
        say("dim", "Fix by setting 'commons_title' (exact File: name) or a sharper 'query' in the manifest,\n"
                   "or save the file by hand to public/images/<file>. Folger items can be downloaded from\n"
                   "https://digitalcollections.folger.edu (search the title; images are CC BY-SA 4.0 or CC0).")
        return 1
    say("ok", "\nAll images resolved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
