# What ALA can't tell you: caveats and the source line

Read this before answering. It applies to every skill in this set. The museum named in `assets/profile.json` is "the museum" below.

## The source line

End every answer that reports data with one block, in this order. The script's `source` object holds every part.

> **Source:** Atlas of Living Australia, <museum> records (`<filter>`). **Query:** <query_in_words> ([open in ALA](<ala_link>)). **Retrieved:** <retrieved>. **ALA last loaded the museum's records:** <ala_last_loaded.records_last_loaded>. **Counts are of records on ALA, not specimens held.**

- The ALA link opens the same search on ALA's website, so anyone can check it. Always include it. It turns off the website's default data-quality filters (`disableAllQualityFilters=true`) so the page counts the same records as the API; if the person searches ALA's website themselves, its default filters will show fewer.
- Names: write "Name on ALA: *X* (as supplied by the museum: *Y*)" whenever the two differ.
- Current names: "Name in ALA's name index (AFD taxonomy for animals), retrieved <date>".
- Place layers: name each layer as the script gives it (for example "IBRA 7 Regions", "Local Government Areas 2023") and its service (ALA spatial; Queensland Government spatial services; National Native Title Tribunal).
- Collecting regions: "<label>, region file version <n>", followed by the region's `credit` from the script (it names the boundary data and its licence).
- If the script did not run (see "Modes" below), add: "Retrieved through <the tool's web fetch / links for you to open>; the script didn't run here."

## The caveats

State each caveat once per answer, only when its condition is met, in plain words. Adapt the wording to the question; keep the meaning. Write for someone who may never have used ALA: in a reply, a caveat is one or two short sentences, not a table or code.

| # | When | Say |
|---|---|---|
| C1 Lag | Any count or list; any question about recent records | ALA copies the museum's records from the museum's own database from time to time, so recent additions and corrections may not show yet. ALA last copied them on <date>. |
| C2 Names | `name_differs` is true, or the name check disagrees with the name on ALA | ALA checks each name against its own list of names and may show a different name from the one the museum supplied. The museum supplied *A (B) c*; ALA shows *A (D) c*. The museum's own record may differ from both. |
| C3 Sensitive | A record has `location_generalised`; any area, radius or map answer where `records_with_generalised_location` is above 0 | For a record: "ALA shows this location less precisely than it was recorded, to about <n> km, usually to protect a sensitive species." Quote `dataGeneralizations` if present. For areas: "<n> of these records have deliberately blurred locations. Records of sensitive species may be missing from this area, or wrongly placed in it." ALA's own guidance suggests adding a buffer around an area for this reason. |
| C4 Databased | Every count | This counts records the museum has entered in its database and shared with ALA, not specimens in the museum. Much of the collection is not yet databased, and databasing has favoured type specimens and some groups, so a low count doesn't mean the museum lacks material. |
| C5 Shared numbers | `shared_number_check.shared_number_caveat_applies` is true, for every lookup and every count | ALA shows one record for each registration number, but the museum sometimes has more than one specimen under the same number. ALA may be showing only one of them. (When the check shows the fix is live, drop this, and list every record a lookup returns.) |
| C6 Coordinates | Area, radius and map answers | Records without coordinates can't appear on a map or in an area search, so they are left out here. |
| C7 Not authoritative | The first answer in a conversation | This reads public ALA data, not the museum's own database, and records can contain errors (misidentifications, old names, wrong places). For a loan, a visit or a publication, confirm with the museum. |
| C8 Website counts | Mode C (links instead of figures), or when the person says ALA's website shows a different number | The link turns off ALA's default data-quality filter. If you search ALA's website yourself, it hides some records by default and shows a smaller number. |

## Rules that hold every time

- Write for someone who may never have used ALA. Name it in full the first time (the Atlas of Living Australia, ALA), and explain a technical term in a few words the first time it appears (type specimen, generalised location, IBRA bioregion).
- Never invent a number, name, locality, date or record. If the script or the fetch did not return it, it isn't in the answer.
- Write "databased records", never "specimens held" or "the museum has N specimens".
- A registration number may not identify one specimen. Never present a lookup as "the" specimen while C5 applies.
- Don't narrow a generalised location, and don't guess the true site from other records.
- Show both values wherever ALA's processed value and the supplied value differ (names, type status, dates). Don't choose quietly.
- Mark anything you inferred (a common name built from the family, a definition of an informal group) as yours.
- Binomials in italics; family and above in roman. Dates with the year (13 May 2001). No emojis.
- Native Title: report what the registers return at the point. It is a register lookup, never advice.
- If a source fails, say which, and carry on with the others.

## Modes: when the script can't run

| Mode | When | What to do |
|---|---|---|
| A, script | Python 3 runs and the hosts below answer | Run `scripts/ala.py`; write the answer from its JSON. |
| B, web fetch | The script fails with a network error (refused, blocked, forbidden, name not known), but you have a web fetch or browse tool | Run `python3 scripts/ala.py --urls-only <command> ...` if Python runs at all, or build the URLs from `references/recipes.md`. Fetch them yourself. Counts and single lookups work; museum regions and maps don't. Say so. |
| C, links | No network, or ALA refuses your fetch tool (HTTP 403) | Give the person the ALA links from `references/recipes.md` for their question and say what to look for. Give no numbers. |

Hosts the script needs: `api.ala.org.au`, `biocache-ws.ala.org.au` (fallback), `collections.ala.org.au`, `spatial.ala.org.au`, `services2.arcgis.com` (Native Title), `spatial-gis.information.qld.gov.au` (Queensland only). The map page also needs `unpkg.com` and tile servers when the person opens it.

ALA's servers refuse some AI tools' own web fetchers with HTTP 403 (seen with Claude Code's web fetch on 5 December 2026). A 403 from ALA to your fetch tool means ALA is refusing the fetcher, not that a host is blocked: don't retry other ALA hosts, don't tell the person to change network settings, and go to mode C. A browser tool that opens the ALA website link (mode C's links) may still read the count from the page; if you use one, say so in the source line.

If the network is blocked, tell the person once which hosts to allow and where (for example Claude: Settings > Capabilities; Codex: network access in its config), then continue in mode B or C.
