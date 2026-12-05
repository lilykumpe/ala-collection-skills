---
name: ala-records-map
description: Map {{MUSEUM}} ({{SHORT}}) records on the Atlas of Living Australia (ALA) from a park, bioregion or council area, or near a point: counts, a CSV and an HTML map.
compatibility: Needs Python 3 and network access to api.ala.org.au, biocache-ws.ala.org.au and collections.ala.org.au. The map page needs the internet when opened (unpkg.com and map tiles).
metadata:
  version: "{{VERSION}}"
  profile: "{{SHORT}} {{PROFILE_VERSION}}"
---

# Records map

## When to use

Use for "map {{SHORT}}'s dung beetle holotypes from Lamington", "what has {{SHORT}} collected within 10 km of -27.25, 152.85", "show records from the Wet Tropics by decade", "what has the museum collected near here before fieldwork". Areas: national parks and other protected areas, IBRA bioregions, local government areas, drainage divisions, or a radius around a point. The map clusters points, has a year slider and highlights type specimens.

Read `references/caveats.md` first. `references/recipes.md` lists the area layers.

{{ANSWER_RULES}}

## Records from a named area

`python3 scripts/ala.py area "<name>" [--layer protected|ipa|ibra|ibra-sub|lga|drainage] [--fq ...] [--facet family] [--csv out.csv]`

- `protected` (the default) is CAPAD 2022 terrestrial: national parks, conservation parks, state forests and reserves. Names have no "National Park": `area "Lamington"`.
- The script tries the name as given, then the one area name containing every word. If `candidates` come back, ask which is meant.
- `ibra` and `ibra-sub` use IBRA 7; `lga` uses the 2023 boundaries. These are the layers ALA has indexed on the records (see recipes.md).
- Add filters for the group and type status: `--fq subfamily:Scarabaeinae --fq typeStatus:HOLOTYPE`. `--collector` and `--author` work as in ala-collection-questions.

## Records near a point

`python3 scripts/ala.py near <lat> <lon> --radius <km> [--fq ...] [--facet family] [--csv out.csv]` (default 10 km).

## Approach

1. For a broad question, start with a count and `--facet family` (or `class`, `decade`), then offer the full list.
2. For a map: make the CSV with `--csv`, then `python3 scripts/ala.py map out.csv map.html --title "<plain title>" --subtitle "<what the points are>"`. Keep titles plain and factual.
3. Give the person the HTML file and the CSV. The map opens in any browser; it clusters nearby points, colours by type status, family or collection, filters by year, draws generalised locations as hollow dashed circles, lists the records in a table, and prints the source line.
4. Lists past 5,000 records are fetched in parts automatically (`--max` sets the limit, default 5,000). For tens of thousands of points, narrow the question or map a subset, and say so.

## What to say every time

- C6: only records with coordinates can appear in an area or on a map.
- C3, whenever `records_with_generalised_location` is above 0: sensitive species' records may be missing from the area or placed in it wrongly. Give the number.
- C4 and C5 with any count; C1 always. C8 in mode C.
- An area answer rests on the record's coordinates and ALA's matching of them to the layer. A record with no coordinates, or imprecise ones, won't appear or may fall in the wrong area.

End with the source line.
