#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_character_density_table.py — Character density table (the character analysis):
integrate the spaCy real-name/actor/superhero densities with the KWIC superhero
densities of the ambiguous names.
===================================================================================

INPUTS
  --spacy  data/character_spacy_densities.csv  (spaCy real-name / actor / non-ambiguous
           superhero densities; the values reported in the paper, base W = 329,714)
  --kwic   out/kwic.csv                        (from 02_kwic_disambiguation.py, base
           W = 330,097; strict variant for the ambiguous superhero names)

OUTPUT
  out/character_density_table.csv  — one row per character with three layers:
      real name (spaCy) | superhero (KWIC for ambiguous names, spaCy otherwise) | actor (spaCy)
  Captain America split by holder; the green/comic Hulk carries no actor.

NOTE ON WORD BASES: the real-name/actor densities use W = 329,714 (NER density filter,
excluding [removed]/[deleted]); the KWIC superhero densities use W = 330,097 (KWIC filter,
excluding only nan). Both are the operative bases of the study on the same nurText/new
corpus; they differ only by the placeholder-comment filter.

AUTHORSHIP: implemented with the AI assistant (Claude Opus 4.8).
"""

import argparse, csv, os

# character row -> (KWIC token, KWIC referent, KWIC variant) for the ambiguous names
KWIC_MAP = {
    "Captain America (Sam Wilson)":     ("Captain America", "Sam Wilson", "-"),
    "Captain America (Steve Rogers)":   ("Captain America", "Steve Rogers", "-"),
    "Captain America (Isaiah Bradley)": ("Captain America", "Isaiah Bradley", "-"),
    "Red Hulk":                         ("Hulk", "Red Hulk", "strict"),
    "Green/comic Hulk":                 ("Hulk", "Green/comic Hulk", "strict"),
}

def read_spacy(path):
    with open(path, encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh)]

def read_kwic(path):
    d = {}
    with open(path, encoding="utf-8") as fh:
        rdr = csv.reader(fh)
        header_seen = False
        for row in rdr:
            if not row:
                continue
            if row[0] == "token":
                header_seen = True; continue
            if not header_seen:
                continue  # skip the "W_words,330097" line
            token, referent, variant, count, dens = row[:5]
            d[(token, referent, variant)] = float(dens)
    return d

def main(spacy_path, kwic_path, out_dir):
    spacy_rows = read_spacy(spacy_path)
    kwic = read_kwic(kwic_path)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "character_density_table.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["character",
                    "real_name", "real_density (spaCy, W=329714)",
                    "superhero", "superhero_density", "superhero_source",
                    "actor", "actor_density (spaCy, W=329714)"])
        for r in spacy_rows:
            ch = r["character"]
            if ch in KWIC_MAP and KWIC_MAP[ch] in kwic:
                sup = kwic[KWIC_MAP[ch]]; src = "KWIC (W=330097)"
            else:
                sup = r.get("superhero_density_spacy", ""); src = "spaCy" if sup else ""
            w.writerow([ch, r.get("real_name",""), r.get("real_density",""),
                        r.get("superhero_name",""), sup, src,
                        r.get("actor",""), r.get("actor_density","")])
    print(f"Character density table -> {out}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--spacy", required=True)
    ap.add_argument("--kwic", required=True)
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    main(a.spacy, a.kwic, a.out)
