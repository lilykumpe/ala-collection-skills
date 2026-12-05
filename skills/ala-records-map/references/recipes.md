# ALA URL recipes (modes B and C)

Use these when `scripts/ala.py` can't reach ALA. `<filter>` is the `filter` in `assets/profile.json` (for the Queensland Museum, `institution_uid:in15`). URL-encode every value. Checked against ALA on 5 December 2026.

## Rules ALA enforces

- Send each filter as its own `fq` parameter. Don't join filters with AND.
- `pageSize` at most 100 (larger pages return HTTP 503).
- ALA returns no records past `startIndex` 5000, silently, with status OK. For more, split the search (for example by `fq=decade:"1980"`), or use counts and groups instead of lists.
- For groups, add `facets=<field>&flimit=<n>&fsort=count` (largest first) or `fsort=index` (A to Z, oldest first). `flimit=-1` returns every group.
- Field names are camelCase: `typeStatus`, `recordedBy`, `scientificName`, `scientificNameAuthorship`, `family`, `subfamily`, `genus`, `order`, `class`, `year`, `decade`, `collectionUid`, `catalogNumber`, `multimedia`, `sensitive`.
- Type status values are upper case: `typeStatus:HOLOTYPE`, `typeStatus:PARATYPE`; `typeStatus:*` means any type.
- Registration numbers match exactly, case included: `catalogNumber:"T3520"`.
- Collectors: `fq=text_recordedBy:Monteith` matches the surname anywhere in the field, in any case. `recordedBy:*Monteith*` returns nothing.
- Name authors: `fq=(scientificNameAuthorship:Girault* OR scientificNameAuthorship:\(Girault*)` (with and without the bracket for names moved to another genus). A leading wildcard returns nothing, so a second-named co-author isn't matched.

## Data (fetch these; JSON)

Base: `https://api.ala.org.au/occurrences/occurrences/search` (fallback `https://biocache-ws.ala.org.au/ws/occurrences/search`).

| Need | URL |
|---|---|
| One registration number | `<base>?q=<filter>&fq=catalogNumber:"T3520"&pageSize=50&fl=id,raw_catalogNumber,raw_scientificName,scientificName,scientificNameAuthorship,typeStatus,raw_typeStatus,recordedBy,eventDate,locality,stateProvince,decimalLatitude,decimalLongitude,coordinateUncertaintyInMeters,sensitive,dataGeneralizations,collectionName,images` |
| A count | `<base>?q=<filter>&fq=family:Salticidae&fq=typeStatus:HOLOTYPE&pageSize=0` (read `totalRecords`) |
| Grouped counts | `<base>?q=<filter>&fq=order:Coleoptera&pageSize=0&facets=family&flimit=30&fsort=count` |
| A page of records | `<base>?q=<filter>&fq=...&pageSize=100&startIndex=0` |
| Records in a named area | add `fq=cl11219:"Lamington"` (see the layer table) |
| Records near a point | add `lat=-27.25&lon=152.85&radius=10` (kilometres) |
| Shared-number check | `<base>?q=<filter>&fq=catalogNumber:("T3520" OR "T2455")&pageSize=0&facets=catalogNumber` (any count above 1 means ALA now shows shared numbers) |
| When ALA last loaded the records | `<base>?q=<filter>&pageSize=0&facets=lastLoadDate&flimit=10` (the newest value, UTC) |
| Data resource details | `https://collections.ala.org.au/ws/dataResource/<dr uid>` (`dataCurrency`, `lastChecked`, licence) |
| Current name | `https://api.ala.org.au/namematching/api/search?q=Euryglossina%20atomaria` |
| Place layers at a point | `https://spatial.ala.org.au/ws/intersect/cl11219,cl11226,cl1048,cl1049,cl11161,cl11170,cl2125/<lat>/<lon>` |
| One record in full | `https://api.ala.org.au/occurrences/occurrences/<uuid>` |

Event dates come as milliseconds since 1970 (UTC). Fields outside ALA's core list arrive inside `otherProperties`.

## Layers that work as area filters

| Area | Field | Note |
|---|---|---|
| Protected area (CAPAD 2022, terrestrial) | `cl11219` | Names without "National Park": `Lamington`, `Eungella` |
| Indigenous Protected Area (2025) | `cl11226` | |
| IBRA 7 region / subregion | `cl1048` / `cl1049` | Use these, not IBRA 7.1 (`cl11015`, `cl11016`), which ALA had indexed on fewer than 1,000 QM records on 5 December 2026 |
| Local government area (2023) | `cl11170` | Not `cl11014` (2025), for the same reason |
| Drainage division (2021) | `cl11161` | |

To find the exact area name, group the museum's records by the layer: `<base>?q=<filter>&pageSize=0&facets=cl11219&flimit=-1`.

## Links for the person (mode C; ALA's website)

Same parameters as above, on `https://biocache.ala.org.au/occurrences/search`, always with `&disableAllQualityFilters=true`. Without it ALA's website hides records its default data profile marks as lower quality, so the page shows fewer records than the API counts (Salticidae holotypes: 78 on the page, 83 from the API, 5 December 2026). For example:

- One number: `https://biocache.ala.org.au/occurrences/search?q=<filter>&fq=catalogNumber:"T3520"&disableAllQualityFilters=true`
- Holotypes in a family: `https://biocache.ala.org.au/occurrences/search?q=<filter>&fq=family:Salticidae&fq=typeStatus:HOLOTYPE&disableAllQualityFilters=true`
- Near a point: `https://biocache.ala.org.au/occurrences/search?q=<filter>&lat=-27.25&lon=152.85&radius=10&disableAllQualityFilters=true`

Tell the person what to look for: close the "Results filtering with data profiles" notice if it appears (the Data Profile box should read "Disabled"), then the record count at the top, the "Specimen type" and "Collection" filters on the left, and the map tab.
