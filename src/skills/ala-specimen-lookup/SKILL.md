---
name: ala-specimen-lookup
description: Look up a {{MUSEUM}} ({{SHORT}}) specimen by registration number on the Atlas of Living Australia (ALA): names, type status, collector, date, locality, images.
compatibility: Needs Python 3 and network access to api.ala.org.au, biocache-ws.ala.org.au, collections.ala.org.au and spatial.ala.org.au (plus services2.arcgis.com and spatial-gis.information.qld.gov.au for place context). Without them, falls back to web fetch or ALA links.
metadata:
  version: "{{VERSION}}"
  profile: "{{SHORT}} {{PROFILE_VERSION}}"
---

# Specimen lookup (ALA)

## When to use

Use when someone gives a {{SHORT}} registration number (for example {{EXAMPLES}}) or asks "what is {{SHORT}} T3520", "is T7107 a holotype and who collected it", "does ALA have a photo of this specimen" or "show me how this record appears to the public". The answer covers every ALA record with that number, the name as supplied and as ALA matched it, the current name (AFD), type status, collector, date, locality, coordinates or that they are generalised, images on ALA, and a link to the record.

Read `references/caveats.md` first. It holds the source line, the caveats and the fallback modes.

{{ANSWER_RULES}}

## Steps

1. Run `python3 scripts/ala.py lookup <number>` from this skill's folder. Keep the number exactly as given, capitals included; the script also tries it in capitals if nothing matches. Add `--place` only when the person asks where it was collected in more detail (bioregion, protected area, Native Title).
2. If the script fails with a network error, follow "Modes" in `references/caveats.md`.
3. Read `records_on_ala`, `notes` and `shared_number_check`.
   - **0 records**: say that ALA has no record with this number in {{MUSEUM}}'s data, give the likely reasons from `notes`, and list anything in `same_number_in_other_datasets` (records in other datasets that cite the museum, such as image libraries or revisions; say whose dataset each is). Stop there.
   - **2 or more**: list each briefly (collection, name, type status, locality) and ask which is meant, unless the person has already said. Then present that one.
   - **1**: present it. While `shared_number_check.shared_number_caveat_applies` is true, say (caveat C5) that the museum may have more than one specimen under this number and ALA may show only one. Never call it "the" specimen.

## How to present one record

- Heading: *Name on ALA* with its authorship, then the registration number and the collection.
- If `name_differs`: "Name on ALA: *X* (as supplied by the museum: *Y*)", and caveat C2. Give the current name from `name_check` with its authorship, and say whether the supplied name is a synonym.
- A short table of the non-empty fields, in plain words, in this order: type status (ALA's value and the supplied value if they differ), collector, collection date, locality, state, country, coordinates (with uncertainty), {{REGION_LABEL}}, identified by, preparations, sex, other numbers. Skip empty fields silently; don't write "unknown".
- **Location**: if `location_generalised`, say so with `dataGeneralizations` (caveat C3), and that the coordinates and region describe the generalised point.
- **Images on ALA**: the count, and up to three image links. If none, say "no image on ALA", which doesn't mean it hasn't been photographed.
- **Other datasets**: any `same_number_in_other_datasets`, labelled with the dataset. Don't merge them with the museum's record.
- The ALA record link.
- The source line, with C1, C4 (if you gave a count), C7 (first answer only).

Offer in one line what can follow: place context for the coordinates, or other records of the same species ("Shall I list {{SHORT}}'s other records of this species?").

## Don't

- Don't add facts the script didn't return: no etymology, ecology or label text unless asked, and then mark it as not from ALA.
- Don't use a lookup to settle which specimen a loan or a paper refers to. Point the person to the museum.
