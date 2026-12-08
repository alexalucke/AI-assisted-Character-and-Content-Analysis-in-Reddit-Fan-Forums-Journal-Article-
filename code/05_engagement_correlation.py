#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
05_engagement_correlation.py — Correlation between comment count and score
(submission level), including the log-transformed relationship.
===================================================================================

CORPUS: the submission-level metadata export (one row per submission, with the
submission score and its comment count). This is NOT the comment-level csvout export;
the score-vs-comment-count correlation is by definition a submission-level measure
(each submission has one score and one comment count). csvout is the comment-level
export used for the sorting/score analyses in step 04.

  Pearson r (raw)            = 0.497   -> reported .50
  Pearson r (log(x+1))       = 0.817
  Spearman rho               = 0.809   -> reported .81
(n = 97 submissions)

Note on the discrepancy r = .50 vs rho = .81: the raw Pearson coefficient is
attenuated by a few submissions with a high score on comparatively few comments (or
the reverse); the rank-based Spearman coefficient, robust to such outliers, shows the
relationship to be strong and monotonic.


import argparse, csv, math

def pearson(x, y):
    n = len(x); mx = sum(x)/n; my = sum(y)/n
    sxy = sum((a-mx)*(b-my) for a, b in zip(x, y))
    sxx = sum((a-mx)**2 for a in x); syy = sum((b-my)**2 for b in y)
    return sxy / math.sqrt(sxx*syy)

def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0]*len(v); i = 0
        while i < len(v):
            j = i
            while j+1 < len(v) and v[order[j+1]] == v[order[i]]:
                j += 1
            avg = (i+j)/2 + 1
            for k in range(i, j+1):
                r[order[k]] = avg
            i = j+1
        return r
    return pearson(ranks(x), ranks(y))

def main(path, comment_col, score_col):
    comments, scores = [], []
    # accept tab- or comma-separated
    with open(path, encoding="utf-8", errors="replace") as fh:
        sample = fh.read(2048); fh.seek(0)
        delim = "\t" if sample.count("\t") >= sample.count(",") else ","
        for row in csv.DictReader(fh, delimiter=delim):
            row = { (k or "").strip(): v for k, v in row.items() }
            try:
                c = float(row[comment_col]); s = float(row[score_col])
            except (KeyError, ValueError, TypeError):
                continue
            comments.append(c); scores.append(s)
    n = len(comments)
    r_raw = pearson(comments, scores)
    lc = [math.log1p(c) for c in comments]; ls = [math.log1p(s) for s in scores]
    r_log = pearson(lc, ls)
    rho = spearman(comments, scores)
    print(f"n submissions = {n}")
    print(f"Pearson r (raw)      = {r_raw:.3f}")
    print(f"Pearson r (log(x+1)) = {r_log:.3f}")
    print(f"Spearman rho         = {rho:.3f}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="submission-level metadata file (e.g. postdata3.csv)")
    ap.add_argument("--comment-col", default="amount_of_comments")
    ap.add_argument("--score-col", default="score")
    a = ap.parse_args()
    main(a.data, a.comment_col, a.score_col)
