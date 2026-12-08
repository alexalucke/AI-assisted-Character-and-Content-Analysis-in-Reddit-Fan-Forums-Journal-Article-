# Reddit reception analysis - code and data

Computational analysis of the Reddit reception of the *Captain America: Brave New World*
casting controversy (Shira Haas as Ruth Bat-Seraph / Sabra).

## Corpora

* **nurText/new** - plain-text comment export (`sub\_com\_id;text`); basis of the
NER/character-density analysis. Character-density word base:
**329,714 words / 15,110 comments** (excl. \[removed]/\[deleted]/nan); used for both
the NER and the KWIC character-mention densities.
* **csvout** - full comment-level metadata (score, sortnumber, author, timestamps);
the thread pulled under several Reddit sortings. The content analysis uses the
**controversial-sorted** files (14,525 comments). Its category densities use this
corpus's own word base (**465,485 words**), which comes from a *different export*
than nurText/new and is therefore not directly comparable to the 329,714 base.
* **submission metadata** (e.g. `postdata3.csv`) - basis of the engagement correlation.

## Pipeline

|Step|File|Corpus|What it does|
|-|-|-|-|
|1|`code/01\_spacy\_ner\_CLAUDE\_Code\_NER.ipynb`|nurText/new|Author's spaCy NER + name aggregation (outputs in `data/`)|
|2|`code/02\_kwic\_disambiguation.py`|nurText/new|KWIC disambiguation (Cap→bearer; Hulk→red/green)|
|3|`code/03\_character\_density\_table.py`|outputs of 1+2|spaCy+KWIC → character density table|
|4|`code/04\_content\_analysis.py`|csvout (controversial)|Dictionary categories, group references, controversial-sorting stats, phi|
|5|`code/05\_engagement\_correlation.py`|submission metadata|comment count vs score (raw, log, Spearman)|

## How to run

```
python code/02\_kwic\_disambiguation.py --corpus PATH/to/nurText/new --out out/
python code/03\_character\_density\_table.py --spacy data/character\_spacy\_densities.csv --kwic out/kwic.csv --out out/
python code/04\_content\_analysis.py --corpus PATH/to/csvout --out out/
python code/05\_engagement\_correlation.py --data PATH/to/postdata3.csv
```

## AI disclosure

spaCy NER is the author's own local work (`en\_core\_web\_sm`; notebook in `code/`,
outputs in `data/`). KWIC, character integration, and content analysis were computed with AI assistance (Claude Opus 4.8); rule-based code
and refined text. All categories, character/alias definitions and interpretations are the author's.

