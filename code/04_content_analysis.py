#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04_content_analysis.py — Dictionary-based content analysis (categories, group
references, characters), controversial-sorting analysis, and category x character
co-occurrence.
===================================================================================


AUTHORSHIP
------------------------
Dictionary-based (lexicon-based) content analysis. The CATEGORIES and their
theoretical grounding were defined by the AUTHOR through close reading of the
corpus; the keyword dictionary was expanded/refined and the matching/analysis code
implemented and executed with the assistance of the AI assistant (Claude Opus 4.8).
Matching is rule-based (regular expressions, whole-word boundaries) on the raw
comment text; the model did not classify comments item by item in the full-corpus
run. Validation of this classification (precision/recall against a hand-adjudicated
sample) is reported separately.

STEPS
-----
  (1) load comments (controversial sorting) with rank position (sortnumber) & score
  (2) assign each comment to content categories, group references, and characters
      by whole-word dictionary matching
  (3) corpus frequencies and densities per 10,000 running words
  (4) controversial-sorting analysis: share of each group's own comments in the top
      quarter (visibility) + mean comment score
  (4c) category x character co-occurrence (phi coefficient) at comment level
"""

import os, csv, glob, re, argparse, math
from collections import defaultdict

# ============================================================ (0) THE DICTIONARY
# Content categories (9). "serie" is a franchise meta-category, reported apart.
CATEGORIES = {
 "feminism":       ["feminism","feminist","patriarchy","empowerment","misogyny","sexism","sexist"],
 "militarism":     ["military","army","idf","soldier","honour","defense","duty","occupation"],
 "nationalism":    ["israel","zion","zionist","zionism","jewish","arab","gaza","palestine","patriot","nation","nationalism","colonial"],
 "race_ethnicity": ["diversity","race","racial","black","white","representation","muslim","ethnicity"],
 "racism":         ["racism","racist","anti-arab","anti-semitic","antisemitic","antisemitism","apartheid","supremacist"],
 "gender":         ["woman","women","man","men","boy","girl","female","male","sexualized","gaze","actress","actor","hero","heroine","superheroine"],
 "politics":       ["boycott","boycotting","watermelon","fascist","support","free palestine","forbidden","allow","world order","propaganda","protest"],
 "war":            ["war","crime","genocide","fight","bomb","bombing","attack","kill","die","dying","weapon","death","holocaust","shoah","innocent","nazi","massacre"],
 "serie":          ["comic","film","movie","figure","character","super power","superhero","scene","wonder woman","agent","spy","hydra","mcu","marvel universe","music","franchise"],
}
# Group-reference keywords (a separate layer, modelled on spaCy NORP but dictionary-
# based; note the overlap with "nationalism" and that place names are included).
GROUP_REFERENCES = {
 "Israeli":     ["israeli","israelis","israel"],
 "Jewish":      ["jewish","\\bjew\\b","jews","zionist","zion"],
 "Palestinian": ["palestinian","palestinians","palestine","gaza"],
 "Arab/Muslim": ["\\barab\\b","arabs","muslim","muslims"],
}
# Characters (comment-level keyword detection; the Hulk red/green split uses the
# same strict rule as the KWIC step).
CHARACTERS = {
 "Sabra":            ["sabra","ruth bat-seraph","bat-seraph"],
 "Captain America":  ["captain america","\\bcap\\b","sam wilson","\\bsam\\b","falcon","mackie"],
 "Black Widow":      ["black widow"],
 "Green/comic Hulk": ["bruce banner","\\bbanner\\b","\\bbruce\\b","incredible hulk"],
 # "Red Hulk" handled separately (explicit token OR Ross+Hulk)
}

def compile_terms(terms):
    return [re.compile(t if t.startswith("\\b") else r"\b" + re.escape(t) + r"\b", re.I)
            for t in terms]

CAT_P  = {k: compile_terms(v) for k, v in CATEGORIES.items()}
GRP_P  = {k: compile_terms(v) for k, v in GROUP_REFERENCES.items()}
FIG_P  = {k: compile_terms(v) for k, v in CHARACTERS.items()}
ROSS   = re.compile(r"\bross\b", re.I)
HULK   = re.compile(r"\bhulk\b", re.I)
REDH   = re.compile(r"\bred hulk\b", re.I)

def labels_for(text):
    """Return the set of dictionary labels (categories + group refs + characters)."""
    L = set()
    for k, ps in CAT_P.items():
        if any(p.search(text) for p in ps): L.add(k)
    for k, ps in GRP_P.items():
        if any(p.search(text) for p in ps): L.add(k)
    for k, ps in FIG_P.items():
        if any(p.search(text) for p in ps): L.add(k)
    if REDH.search(text) or (ROSS.search(text) and HULK.search(text)):
        L.add("Red Hulk")
    return L

# ============================================================ (1) LOAD COMMENTS
def load_controversial(corpus_dir):
    files = [f for f in glob.glob(os.path.join(corpus_dir, "*.csv"))
             if "_controversial_" in os.path.basename(f)]
    seen = set(); out = []
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            for row in csv.DictReader(fh, delimiter=";"):
                cid = row.get("comment_id") or row.get("﻿comment_id")
                txt = (row.get("text") or "").strip()
                if not txt or txt.lower() in ("[removed]", "[deleted]", "nan"):
                    continue
                key = (cid, txt[:40])
                if key in seen:
                    continue
                seen.add(key)
                try:
                    sn = int(row.get("sortnumber") or 0)
                    sc = int(float(row.get("score") or 0))
                except ValueError:
                    continue
                out.append({"text": txt, "sortnumber": sn, "score": sc})
    return out

# ============================================================ (5) phi coefficient
def phi(a, b, n):
    """phi = Pearson correlation of two binary indicator vectors given the 2x2 table."""
    both, X, Y = b["both"], b["X"], b["Y"]
    n11, n10, n01 = both, X - both, Y - both
    n00 = n - n11 - n10 - n01
    num = n11 * n00 - n10 * n01
    den = math.sqrt((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00))
    return num / den if den else float("nan")

def main(corpus_dir, out_dir):
    comments = load_controversial(corpus_dir)
    n = len(comments)
    total_words = sum(len(c["text"].split()) for c in comments)
    global_mean_score = sum(c["score"] for c in comments) / n

    counts = defaultdict(int); scores = defaultdict(list)
    top_hits = defaultdict(int); own_total = defaultdict(int)
    sns = sorted(c["sortnumber"] for c in comments)
    thr = sns[int(0.25 * (len(sns) - 1))]
    per_comment_labels = []
    for c in comments:
        L = labels_for(c["text"]); per_comment_labels.append(L)
        in_top = c["sortnumber"] <= thr
        for lab in L:
            counts[lab] += 1
            scores[lab].append(c["score"])
            own_total[lab] += 1
            if in_top:
                top_hits[lab] += 1

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "content_frequencies.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["label", "n_comments", "density_per_10k_words",
                    "pct_in_controversial_top_quarter", "mean_comment_score"])
        for lab in sorted(counts, key=lambda k: -counts[k]):
            w.writerow([lab, counts[lab],
                        round(counts[lab] / total_words * 10000, 3),
                        round(top_hits[lab] / own_total[lab] * 100, 1),
                        round(sum(scores[lab]) / len(scores[lab]), 1)])

    cats = list(CATEGORIES)
    figs = ["Sabra", "Captain America", "Red Hulk", "Green/comic Hulk"]
    with open(os.path.join(out_dir, "cooccurrence_phi.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["category"] + figs)
        for cat in cats:
            row = [cat]
            for fig in figs:
                both = sum(1 for L in per_comment_labels if cat in L and fig in L)
                X = sum(1 for L in per_comment_labels if cat in L)
                Y = sum(1 for L in per_comment_labels if fig in L)
                row.append(round(phi(None, {"both": both, "X": X, "Y": Y}, n), 3))
            w.writerow(row)

    print(f"n={n} comments, words={total_words}, global mean score={global_mean_score:.1f}")
    print(f"-> {out_dir}/content_frequencies.csv, cooccurrence_phi.csv")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True, help="folder with *_controversial_*.csv files")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    main(a.corpus, a.out)
