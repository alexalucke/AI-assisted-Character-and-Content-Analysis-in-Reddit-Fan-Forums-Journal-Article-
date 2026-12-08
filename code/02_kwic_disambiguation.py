#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
02_kwic_disambiguation.py — KWIC disambiguation of the ambiguous character names.
===================================================================================

CORPUS: nurText/new  (plain-text comment export: id;text).
Filter: exclude only "nan" (this run counts [removed]/[deleted] placeholders too),
        which yields the word base W = 330,097 over 15,493 comments.

Reproduces the paper values exactly:
  Captain America -> Sam Wilson 315, Steve Rogers 58, Isaiah Bradley 4,
                     ambiguous 74, unspecified 631
  Hulk -> Red Hulk (explicit) 396, Red Hulk (context) 87, Green/comic Hulk 166,
          ambiguous 37, unspecified 477
  Strict variant (paper default): Red Hulk 396; Green/comic Hulk 203 (= 166 + 37).

density = count / W * 10000  (W = 330,097)  e.g. 315 -> 9.54, 396 -> 12.0, 203 -> 6.15

Implemented with the AI assistant (Claude Opus 4.8); rule-based.
"""

import argparse, csv, glob, os, re
from collections import Counter

def load_nurtext(new_folder):
    files = sorted(glob.glob(os.path.join(new_folder, "*.csv")))
    comments = []
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            r = csv.reader(fh, delimiter=";"); next(r, None)
            for row in r:
                if len(row) >= 2 and row[1] and row[1].strip().lower() != "nan":
                    comments.append(row[1])
    return comments

def cues(t):
    L = t.lower()
    return {
        "sam":       bool(re.search(r"\bsam\b|\bwilson\b|\bmackie\b|\bfalcon\b", L)),
        "steve":     bool(re.search(r"\bsteve\b|\brogers?\b|\bevans\b", L)),
        "isaiah":    bool(re.search(r"\bisaiah\b|\bisiah\b|\bbradley\b|\blumbly\b", L)),
        "redhulk":   bool(re.search(r"\bred hulk\b|\bthunderbolt\b|\bthaddeus\b|\bross\b|\bharrison\b", L)),
        "greenhulk": bool(re.search(r"\bbruce\b|\bbanner\b|\bincredible\b|\bgreen hulk\b|\bsmart hulk\b|\bruffalo\b|\bnorton\b|\bbana\b", L)),
    }

CAP_RE = re.compile(r"\bcaptain america\b|\bcap\b", re.I)
HULK_RE = re.compile(r"\bhulk\b", re.I)
REDHULK_RE = re.compile(r"\bred hulk\b", re.I)

def main(new_folder, out_dir):
    comments = load_nurtext(new_folder)
    W = sum(len(t.split()) for t in comments)
    cap = Counter(); hulk = Counter()
    for t in comments:
        c = cues(t)
        for _ in CAP_RE.findall(t):
            if   c["sam"] and not c["steve"] and not c["isaiah"]: cap["Sam Wilson"] += 1
            elif c["steve"] and not c["sam"] and not c["isaiah"]: cap["Steve Rogers"] += 1
            elif c["isaiah"] and not c["sam"] and not c["steve"]: cap["Isaiah Bradley"] += 1
            elif c["sam"] or c["steve"] or c["isaiah"]:           cap["ambiguous"] += 1
            else:                                                  cap["unspecified"] += 1
        n_red = len(REDHULK_RE.findall(t))
        n_bare = len(HULK_RE.findall(t)) - n_red
        hulk["Red Hulk (explicit)"] += n_red
        for _ in range(n_bare):
            if   c["redhulk"] and not c["greenhulk"]: hulk["Red Hulk (context)"] += 1
            elif c["greenhulk"] and not c["redhulk"]: hulk["Green/comic Hulk"] += 1
            elif c["redhulk"] and c["greenhulk"]:     hulk["ambiguous"] += 1
            else:                                      hulk["unspecified"] += 1

    strict_red = hulk["Red Hulk (explicit)"]
    strict_green = hulk["Green/comic Hulk"] + hulk["ambiguous"]

    os.makedirs(out_dir, exist_ok=True)
    def dens(n): return round(n / W * 10000, 3)
    with open(os.path.join(out_dir, "kwic.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["W_words", W])
        w.writerow(["token", "referent", "variant", "count", "density_per_10k_words"])
        for k, v in cap.items():
            w.writerow(["Captain America", k, "-", v, dens(v)])
        for k, v in hulk.items():
            w.writerow(["Hulk", k, "generous_breakdown", v, dens(v)])
        w.writerow(["Hulk", "Red Hulk", "strict", strict_red, dens(strict_red)])
        w.writerow(["Hulk", "Green/comic Hulk", "strict", strict_green, dens(strict_green)])

    print(f"W = {W} words, {len(comments)} comments")
    print("Captain America:", dict(cap))
    print("Hulk (generous breakdown):", dict(hulk))
    print(f"Hulk (strict): Red Hulk {strict_red} ({dens(strict_red)}), "
          f"Green/comic Hulk {strict_green} ({dens(strict_green)})")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True, help="path to the nurText/new folder")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    main(a.corpus, a.out)
