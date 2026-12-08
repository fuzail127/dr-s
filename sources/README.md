# sources/: reference-data snapshots

Saved copies of public reference data. The engine reads only these files, so the demo runs offline
and every packet can cite the exact label version it used. Commit them, and review a refresh like a
rule change (the diff shows what changed).

| File | Built by | From | Used for |
|---|---|---|---|
| `rxnorm.json` | `uv run drs refdata fetch` | NLM RxNav (RxNorm) | Standard drug concept (RxCUI), ingredient name, US brand names |
| `labels.json` | `uv run drs refdata fetch` | openFDA drug labels + DailyMed versions | Adverse Reactions section; "is this symptom in the label?" |
| `sfda_brands.json` | `uv run drs refdata sfda` (or `sfda <file>`) | SFDA Drugs List page, sfda.gov.sa/en/drugs-list (or a downloaded list) | Saudi trade names, strengths, forms, register numbers (the web page has no Arabic names) |

Rules for this data (see STATUS D-25):

- It **adds information** for the physician. It never lowers a check, changes routing or clears a red flag.
- A drug with no data shows "no data on file", never "no problem".
- US labels are public domain. Check the SFDA open-data terms before any commercial use.
- A failed fetch leaves the last good snapshot in place.
