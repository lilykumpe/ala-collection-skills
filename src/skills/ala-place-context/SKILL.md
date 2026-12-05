---
name: ala-place-context
description: Bioregion, protected area, drainage, council area, vegetation and Native Title for a coordinate or a {{MUSEUM}} ({{SHORT}}) specimen's collecting point, via ALA.
compatibility: Needs Python 3 and network access to spatial.ala.org.au, services2.arcgis.com and spatial-gis.information.qld.gov.au (and api.ala.org.au for a specimen's coordinates). The collecting region works offline.
metadata:
  version: "{{VERSION}}"
  profile: "{{SHORT}} {{PROFILE_VERSION}}"
---

# Place context

## When to use

Use for "what bioregion and protected area is -16.81, 145.63 in", "where was T7107 collected and is that in a national park", "is there a Native Title determination where this specimen was collected", "which {{SHORT}} collecting region is Lamington in". Lines returned: {{REGION_LABEL}}, bioregion (IBRA), protected area (CAPAD), drainage division and basin, local government area, vegetation group (NVIS), Queensland regional ecosystem, locality, and Native Title from the National Native Title Tribunal registers.

Read `references/caveats.md` first.

{{ANSWER_RULES}}

## Commands (from this skill's folder)

- A coordinate: `python3 scripts/ala.py place <lat> <lon>` (decimal degrees, south negative).
- A specimen: `python3 scripts/ala.py lookup <number> --place`. Use its coordinates; follow the ala-specimen-lookup rules for numbers with 0 or several records.
- {{REGION_LABEL}} alone (no network needed): `python3 scripts/ala.py region <lat> <lon>`.
- A named place without coordinates: ask for coordinates, or use the protected-area or bioregion name with the ala-records-map skill. Don't look up coordinates for a place name from memory.

## How to present

A small table, one row per line returned, in this order: {{REGION_LABEL}}; locality and local government area; protected area; Indigenous Protected Area; bioregion and subregion; drainage division and basin; vegetation (NVIS group; Queensland regional ecosystem code, with its status where returned); Native Title. Name each layer as the script does (it includes the version, for example "IBRA 7 Regions", "Local Government Areas 2023").

- Skip lines the services didn't return. Don't write "none" for a layer, except Native Title.
- A point outside every protected area returns no protected-area line; say "not inside a protected area in CAPAD 2022" only if the person asked.
- {{REGION_LABEL}}: if `basis` says the nearest region was used, pass that caution on. Outside the regions, say so.
- Native Title: report what the registers return at the point (a determination, else a registered claim, else a scheduled application), with its name and tribunal number. If nothing is returned, say none was found at that point. It is a register lookup, never advice.
- Regional ecosystem status codes: give the code as returned; explain it only if you are sure of the meaning, and say where the meaning comes from.
- If `services_failed` lists a service, say it didn't answer, and carry on.

## Generalised and uncertain points

- If the specimen's location is generalised (`location_generalised`), say first that every line describes the generalised point, not the collecting site (caveat C3). Don't try to find the true site.
- If `coordinateUncertaintyInMeters` is large compared with the area (for example 10 km near a park boundary), say the point may lie in a neighbouring area.

End with the source line, naming each service and the date.
