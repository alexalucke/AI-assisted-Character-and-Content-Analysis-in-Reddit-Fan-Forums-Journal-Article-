# Character-name aggregation (spelling variants → canonical name)

spaCy returns many surface strings for the same character (case variants, genitives,
misspellings). These are aggregated to one canonical name before counts/densities. The
aggregation is the **author's** curation (in the study workbook) and is applied to the
author's spaCy output (`data/ner_person_sum.csv`). Example (verified):

  Sam Wilson (real name) = "Sam" (384) + "Sam Wilson" (61) + "Sam's" (18) = 463  →  14.04

Caveats: (1) the mapping should be applied as an exact-match whitelist, not a substring
filter, to avoid homonym over-capture (e.g. "America Ferrera", "Ruth Bader Ginsburg");
(2) "Sabra" is genuinely ambiguous beyond the character (fruit, demonym, brand), so the
conservative spaCy PERSON count is preferred for the character.
