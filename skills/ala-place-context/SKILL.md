---
name: ala-place-context
description: Bioregion, protected area, drainage, council area, vegetation and Native Title for a coordinate or a Queensland Museum (QM) specimen's collecting point, via ALA.
compatibility: Needs Python 3 and network access to spatial.ala.org.au, services2.arcgis.com and spatial-gis.information.qld.gov.au (and api.ala.org.au for a specimen's coordinates). The collecting region works offline.
metadata:
  version: "0.2.0"
  profile: "QM 0.1.0"
---

# Place context

## When to use

Use for "what bioregion and protected area is -16.81, 145.63 in", "where was T7107 collected and is that in a national park", "is there a Native Title determination where this specimen was collected", "which QM collecting region is Lamington in". Lines returned: QM collecting region, bioregion (IBRA), protected area (CAPAD), drainage division and basin, local government area, vegetation group (NVIS), Queensland regional ecosystem, locality, and Native Title from the National Native Title Tribunal registers.

Read `references/caveats.md` first.

## Every answer

1. Answer only from what the script (or, in mode B, the fetched ALA response) returned. If you add anything from elsewhere, even when asked, put it in a separate paragraph headed "Not from ALA" with its source.
2. State every caveat in the script's `caveats_to_state`, in plain words, once each (C7 only in the first answer of a conversation). In mode B or C, choose them from the table in `references/caveats.md`.
3. End with the source line: paste the script's `source.markdown` unchanged as the last paragraph. In mode B or C, build it from the template in `references/caveats.md` and say how the data was retrieved.
4. If the script returns `error`, follow its `what_next` and "Modes" in `references/caveats.md`. Never estimate a figure.

## Commands (from this skill's folder)

- A coordinate: `python3 scripts/ala.py place <lat> <lon>` (decimal degrees, south negative).
- A specimen: `python3 scripts/ala.py lookup <number> --place`. Use its coordinates; follow the ala-specimen-lookup rules for numbers with 0 or several records.
- QM collecting region alone (no network needed): `python3 scripts/ala.py region <lat> <lon>`.
- A named place without coordinates: ask for coordinates, or use the protected-area or bioregion name with the ala-records-map skill. Don't look up coordinates for a place name from memory.

## How to present

A small table, one row per line returned, in this order: QM collecting region; locality and local government area; protected area; Indigenous Protected Area; bioregion and subregion; drainage division and basin; vegetation (NVIS group; Queensland regional ecosystem code, with its status where returned); Native Title. Name each layer as the script does (it includes the version, for example "IBRA 7 Regions", "Local Government Areas 2023").

- Skip lines the services didn't return. Don't write "none" for a layer, except Native Title.
- A point outside every protected area returns no protected-area line; say "not inside a protected area in CAPAD 2022" only if the person asked.
- QM collecting region: if `basis` says the nearest region was used, pass that caution on. Outside the regions, say so.
- Native Title: report what the registers return at the point (a determination, else a registered claim, else a scheduled application), with its name and tribunal number. If nothing is returned, say none was found at that point. It is a register lookup, never advice.
- Regional ecosystem status codes: give the code as returned; explain it only if you are sure of the meaning, and say where the meaning comes from.
- If `services_failed` lists a service, say it didn't answer, and carry on.

## Generalised and uncertain points

- If the specimen's location is generalised (`location_generalised`), say first that every line describes the generalised point, not the collecting site (caveat C3). Don't try to find the true site.
- If `coordinateUncertaintyInMeters` is large compared with the area (for example 10 km near a park boundary), say the point may lie in a neighbouring area.

End with the source line, naming each service and the date.
