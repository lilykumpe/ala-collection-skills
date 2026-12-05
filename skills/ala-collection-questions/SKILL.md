---
name: ala-collection-questions
description: Count and list what the Queensland Museum (QM) has on the Atlas of Living Australia (ALA): groups, type specimens, collectors, authors, years, coordinates, species lists.
compatibility: Needs Python 3 and network access to api.ala.org.au, biocache-ws.ala.org.au and collections.ala.org.au. Without them, falls back to web fetch or ALA links.
metadata:
  version: "0.2.0"
  profile: "QM 0.1.0"
---

# Collection questions (ALA)

## When to use

Use for counts, groups, percentages and lists of QM records on ALA: "how many Coleoptera records does QM have", "list the Salticidae holotypes", "what did Monteith collect in the 1980s", "which species described by Girault have types at QM", "what share of Lepidoptera have coordinates", "which records were collected before 1901".

Read `references/caveats.md` first. `references/recipes.md` has ALA's field names and rules.

## Every answer

1. Answer only from what the script (or, in mode B, the fetched ALA response) returned. If you add anything from elsewhere, even when asked, put it in a separate paragraph headed "Not from ALA" with its source.
2. State every caveat in the script's `caveats_to_state`, in plain words, once each (C7 only in the first answer of a conversation). In mode B or C, choose them from the table in `references/caveats.md`.
3. End with the source line: paste the script's `source.markdown` unchanged as the last paragraph. In mode B or C, build it from the template in `references/caveats.md` and say how the data was retrieved.
4. If the script returns `error`, follow its `what_next` and "Modes" in `references/caveats.md`. Never estimate a figure.

## Commands

All from this skill's folder: `python3 scripts/ala.py <command> ...`. Output is JSON with a `source` block.

| Need | Command |
|---|---|
| How many | `count --fq order:Coleoptera` |
| A percentage | `count --fq order:Lepidoptera --fq "decimalLatitude:*" --of order:Lepidoptera` |
| Top groups | `facet family --fq order:Coleoptera --limit 10` |
| Every group, as a CSV | `facet genus --fq family:Scarabaeidae --csv genera.csv` |
| Groups in order (years, decades, A to Z) | `facet decade --fq family:Salticidae --sort index --all` |
| A collector | `facet recordedBy --collector Monteith --fq "year:[1980 TO 1990]" --all` |
| A name author | `facet scientificName --author Girault --fq "typeStatus:*" --all` |
| A list of records | `records --fq family:Salticidae --fq typeStatus:HOLOTYPE --max 1000 --csv salticidae_holotypes.csv` |
| Collections and totals | `about` |

Filters: one `--fq` per condition. Useful ones: `order:`, `family:`, `subfamily:`, `genus:`, `typeStatus:HOLOTYPE` (upper case), `typeStatus:*` (any type), `year:[1980 TO 1990]`, `year:[* TO 1900]`, `decimalLatitude:*` (has coordinates), `multimedia:Image`, `collectionUid:co50` (collections are listed by `about`), `-field:*` (no value). Lists past 5,000 records are fetched in parts automatically; counts and groups have no limit.

## Approach

1. Turn the question into the fewest commands. Prefer `count` and `facet` to listing records.
2. Run them. For lists longer than about 25 rows, write a CSV and show the first rows.
3. Answer with the table or number first, then two or three sentences on what it shows and what it can't.
4. Give the CSV as a file when one was made. Its first line is the source line.
5. End with the source line and the caveats that apply (C1, C4 and C5 for every count; C7 on the first answer).

## Things to get right

- **Databased records.** Every count is of databased records on ALA. When a pattern mostly reflects databasing (for example nearly every record in a family being a type), say so.
- **People.** `--collector` matches the surname anywhere in the collector field. Show the `recordedBy` values it matched so the person sees who was included (other people with the same surname, team strings). `--author` matches authorships that begin with the name, with or without brackets; it misses a co-author named second. Say so once.
- **"Described by X."** The answer is what the museum has databased on ALA under that author in ALA's processed names, not the author's complete works. Names since moved under another author won't appear.
- **Informal groups.** State the definition used and mark it as yours: "dung beetles" as subfamily Scarabaeinae; "wasps" as Hymenoptera other than ants (Formicidae) and the bee families.
- **Percentages.** Give both numbers with every percentage.
- **Records without a value.** `records_without_a_value` in a facet answer counts records with no value in that field (no year, no collector). Report it when it matters.
- **Drill-down.** After a grouped answer, offer the next level in one line.
- **Places.** Questions about an area or a point belong to the ala-records-map and ala-place-context skills.

If a question can't be answered from ALA (for example how many specimens are undatabased), say what would be needed (the museum's own records) and don't approximate.
