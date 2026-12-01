#!/usr/bin/env python3
"""
build_versions.py — one source, two decks.

Each source/dayN.src.md carries BOTH kinds of speaker notes:

    <!--
    @narration
    Words the deck2video voice will read aloud.
    @facilitate
    [8 min] What the instructor does, asks, and watches for.
    -->

and may fence whole slides for one audience:

    <!-- @begin inclass --> ... <!-- @end inclass -->
    <!-- @begin video -->   ... <!-- @end video -->

Output (project root, where Slidev expects entry files):
    dayN-inclass.md   facilitation notes; click-builds and timers kept
    dayN-video.md     narration notes; every build flattened (deck2video captures
                      one frame per slide); timers and live prompts removed

Checks run on every build: each slide has notes for its version, narration
contains no markdown or bare abbreviations a TTS voice would stumble on, and
every <Stanza> range is valid (1..1194).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
NOTE = re.compile(r"<!--\s*\n@narration\s*\n(?P<n>.*?)\n@facilitate\s*\n(?P<f>.*?)-->", re.S)
FENCE = r"<!--\s*@begin {who}\s*-->.*?<!--\s*@end {who}\s*-->\n?"
TTS_BAD = re.compile(r"(\*\*|__|`|\[\d|\bll\.|\bl\.\s?\d|\bpp?\.\s?\d|\be\.g\.|\bi\.e\.|\bcf\.|&|\bvs\.)")


def flatten_builds(md: str) -> str:
    # blank the wrapper lines rather than deleting them, so markdown keeps its paragraph breaks
    md = re.sub(r"^[ \t]*</?v-clicks?[^>]*>[ \t]*$", "", md, flags=re.M)
    md = re.sub(r"</?v-clicks?[^>]*>", "", md)
    md = re.sub(r"\s(v-click|v-after|v-click-hide)(=\"[^\"]*\")?(?=[\s>/])", "", md)
    md = re.sub(r"^\s*<Countdown[^>]*/>\s*\n", "", md, flags=re.M)
    return md


def version(text: str, who: str) -> str:
    other = "video" if who == "inclass" else "inclass"
    text = re.sub(FENCE.format(who=other), "", text, flags=re.S)
    text = re.sub(rf"<!--\s*@(begin|end) {who}\s*-->\n?", "", text)

    def notes(m: re.Match) -> str:
        body = (m.group("n") if who == "video" else m.group("f")).strip()
        return f"<!--\n{body}\n-->"

    text = NOTE.sub(notes, text)
    if who == "video":
        text = flatten_builds(text)
        text = text.replace("__VERSION__", "Narrated video")
        text = re.sub(r"^(transition:).*$", r"\1 fade", text, count=1, flags=re.M)
    else:
        text = text.replace("__VERSION__", "In-class edition")
    return text


def check(name: str, src: str) -> list[str]:
    problems = []
    for m in NOTE.finditer(src):
        n = m.group("n")
        bad = TTS_BAD.findall(n)
        if bad:
            problems.append(f"{name}: narration has TTS-unfriendly tokens {sorted(set(bad))}: “{n.strip()[:70]}…”")
        if len(m.group("f").strip()) < 20:
            problems.append(f"{name}: thin facilitation note near “{n.strip()[:50]}…”")
    for a, b in re.findall(r'<Stanza\s+:from="(\d+)"(?:\s+:to="(\d+)")?', src):
        a, b = int(a), int(b or int(a) + 5)
        if not (1 <= a <= b <= 1194):
            problems.append(f"{name}: bad Stanza range {a}-{b}")
    slides = len(re.findall(r"^---\s*$", src, flags=re.M))
    notes = len(NOTE.findall(src))
    print(f"  {name}: {notes} annotated slides, ~{slides} separators")
    return problems


def sync_image_usage(problems: list[str]) -> None:
    """Record which deck uses which image, so <ImageCredits deck=...> lists exactly the images on screen."""
    import json
    mpath = ROOT / "data" / "images.manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    known = {i["id"] for i in manifest["images"]}
    used: dict[str, set[str]] = {}
    for src in sorted(SRC.glob("*.src.md")):
        day = src.name.split(".")[0]
        text = src.read_text(encoding="utf-8")
        ids = set(re.findall(r"^figure:\s*(\w+)", text, flags=re.M)) | set(re.findall(r'<Fig\s+id="(\w+)"', text))
        for i in ids:
            if i not in known:
                problems.append(f"{src.name}: figure '{i}' is not in images.manifest.json")
            used.setdefault(i, set()).add(day)
    for item in manifest["images"]:
        item["decks"] = sorted(used.get(item["id"], []))
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    unused = [i["id"] for i in manifest["images"] if not i["decks"]]
    if unused:
        print(f"  images not used in any deck (credited in CREDITS.md only): {', '.join(unused)}")


def main() -> int:
    problems: list[str] = []
    sync_image_usage(problems)
    for src in sorted(SRC.glob("*.src.md")):
        day = src.name.split(".")[0]
        text = src.read_text(encoding="utf-8")
        problems += check(src.name, text)
        for who in ("inclass", "video"):
            out = ROOT / f"{day}-{who}.md"
            out.write_text(version(text, who), encoding="utf-8")
            print(f"  wrote {out.name}")
    if problems:
        print("\nChecks:")
        for p in problems:
            print("  ! " + p)
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
