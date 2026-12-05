# ALA Collection Skills

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24852452.svg)](https://doi.org/10.5281/zenodo.24852452)

Cross-platform AI agent skills for accessing natural history collections through the Atlas of Living Australia. Repository and package name: `ala-collection-skills`.

Ask an AI assistant about a museum's natural history collection and get answers from the [Atlas of Living Australia](https://www.ala.org.au) (ALA), with a link to check each one. The first museum covered is the Queensland Museum.

These are four [Agent Skills](https://agentskills.io): folders of instructions and one Python script that Claude, ChatGPT, OpenAI Codex, GitHub Copilot in VS Code and other compatible tools can load. They only read public data. No account, key or server is needed.

**Independent software, not an ALA or Queensland Museum product.** Lily Kumpe initiated this project independently and develops it in her own time. It is not made, run, endorsed or supported by the Atlas of Living Australia, by CSIRO, which hosts ALA, or by Queensland Museum. Queensland Museum is the author's professional affiliation ([ROR](https://ror.org/035zntx80)); that affiliation does not mean the museum owns, endorses or supports the project. The skills read ALA's public web services as any visitor can and are not the museum's collection database. Report problems with these skills here, not to ALA or the museum.

Version 0.2.0 (5 December 2026). See [CHANGELOG.md](CHANGELOG.md).

## What you can ask

| Skill | Answers questions like |
|---|---|
| `ala-specimen-lookup` | "What is Queensland Museum T7107? Is it a type and who collected it?" |
| `ala-collection-questions` | "How many Salticidae holotypes does the Queensland Museum have on ALA?" |
| `ala-place-context` | "What bioregion and protected area is -16.81, 145.63 in?" |
| `ala-records-map` | "Map the Queensland Museum's dung beetle type specimens from Lamington National Park." |

You don't name the skill: ask the question and the assistant picks the one that fits. More questions to try are in [EXAMPLES.md](EXAMPLES.md).

Every answer ends with a source line: where the data came from, the search in words, a link that opens the same search on ALA's website, when it was retrieved, and when ALA last copied the museum's records.

## What ALA can't tell you

The skills say these things in the answer whenever they apply.

- **Records, not specimens.** A count is of records the museum has entered in its database and shared with ALA. Much of any collection is not yet databased, and databasing has favoured type specimens and some groups. A low count doesn't mean the museum lacks material.
- **Not up to date.** ALA copies the museum's records from time to time, so recent additions and corrections may be missing.
- **Names can differ.** ALA checks each name against its own list and may show a different name from the one the museum supplied. The museum's own record may differ from both.
- **Some locations are blurred on purpose.** Records of sensitive species are shown less precisely, so they can be missing from an area search or placed in the wrong one.
- **One record per number.** Some registration numbers cover more than one specimen in the museum, but ALA currently shows one record for each.
- **No coordinates, no map.** Records without coordinates can't appear in an area search or on a map.
- **Records can be wrong.** Misidentifications, old names and wrong places occur in any collection database. For a loan, a visit or a publication, confirm with the museum.
- **ALA's website shows fewer records by default.** Its default data-quality filter hides some records. The links these skills give turn that filter off so the page matches the answer.

## Install

Download the ZIPs from the [latest release](https://github.com/lilykumpe/ala-collection-skills/releases/latest), or build them yourself (see "For maintainers"). There is one ZIP per skill and one with all four.

The skills run `scripts/ala.py`, which needs Python 3 (standard library only) and access to these hosts:

- `api.ala.org.au` and `biocache-ws.ala.org.au` (records, name matching)
- `collections.ala.org.au` (dataset details)
- `spatial.ala.org.au` (place layers)
- `services2.arcgis.com` (National Native Title Tribunal registers)
- `spatial-gis.information.qld.gov.au` (Queensland localities and regional ecosystems)

Where the script can't reach them, the assistant gives you ALA links to open instead, and no figures. ALA refuses some assistants' own web-fetch tools (HTTP 403), so links are the dependable fallback.

The steps below follow each tool's documentation as checked on 5 December 2026. [COMPATIBILITY.md](COMPATIBILITY.md) records which tools have been tested and what happened.

### Claude (claude.ai and the desktop app)

1. Turn on code execution in Settings > Capabilities.
2. In Customize > Skills, add a skill, choose to upload one, and pick a single-skill ZIP (for example `ala-specimen-lookup-0.2.0.zip`). Repeat for each skill you want, then turn each on.
3. If your plan lets you choose which websites code execution can reach, add the hosts above. Otherwise expect links rather than figures.

Not yet tested in claude.ai.

### Claude Code

Install as a plug-in from this repository:

```
/plugin marketplace add lilykumpe/ala-collection-skills
/plugin install ala-collection-skills@ala-collection-skills
```

Or copy the four folders in `skills/` to `~/.claude/skills/` (every project) or a project's `.claude/skills/`. Approve the ALA hosts when Claude Code asks. Tested with Claude Code 2.1.201.

### OpenAI Codex

Copy the four folders in `skills/` to `~/.agents/skills/` (every project) or a repository's `.agents/skills/`. Restart Codex if they don't appear. Turn on network access for the hosts above in Codex's sandbox settings. Tested with the Codex CLI 0.171.

### GitHub Copilot in VS Code

Copy the four folders in `skills/` to `~/.copilot/skills/` (every workspace) or a workspace's `.github/skills/`. Python 3 must be installed. Switch Copilot Chat to Agent mode and allow the terminal command when asked. Not yet tested.

### ChatGPT

Skills are offered on some ChatGPT plans (Business, Enterprise, Edu and similar at the time of writing). Choose Skills > Create > Upload from your computer and pick a single-skill ZIP; ChatGPT scans it before it becomes available. Whether ChatGPT's sandbox can reach ALA is untested; expect links rather than figures.

### Other tools

Any tool that reads Agent Skills (a folder with a `SKILL.md`) should load these. Copy the folders where the tool expects skills, and make sure it can run Python 3 with network access to the hosts above.

## Requirements and supported platforms

- **Python 3**, standard library only: no packages to install. Static analysis (vermin) puts the minimum at Python 3.7; the tests run on Python 3.10, 3.12 and 3.13 on Ubuntu in GitHub Actions, and on 3.12 on macOS.
- **An agent tool that reads Agent Skills and can run Python with network access.** Tested: Claude Code 2.1.201 and the OpenAI Codex CLI 0.171, on macOS. Install steps are given above for claude.ai, Copilot in VS Code and ChatGPT, which are untested. [COMPATIBILITY.md](COMPATIBILITY.md) has the results.
- **Network access** to the hosts listed under "Install". Without it the skills give ALA links and no figures.
- **The map page** (`ala-records-map`) loads the Leaflet library from `unpkg.com` and map tiles from OpenStreetMap and OpenTopoMap when opened, so it needs the internet to display.

## Services and APIs used

The script only reads. It makes HTTPS GET requests without keys or accounts, identifies itself as `ala-collection-skills/<version>`, asks for at most 100 records a page, and sends nothing but the search terms.

| Service | Endpoint | Used for |
|---|---|---|
| ALA occurrence search (biocache) | `api.ala.org.au/occurrences/occurrences/search`, fallback `biocache-ws.ala.org.au/ws/occurrences/search` | Records, counts, groups, areas, radius searches, last load date |
| ALA name matching | `api.ala.org.au/namematching/api/search` | Current name and authorship (AFD taxonomy for animals) |
| ALA collectory | `collections.ala.org.au/ws/dataResource/` | Dataset details: data currency, licence |
| ALA spatial | `spatial.ala.org.au/ws/intersect/` | Bioregion, protected area, drainage, council area, vegetation at a point |
| National Native Title Tribunal (ArcGIS) | `services2.arcgis.com/.../NNTT_Custodial_AGOL/FeatureServer` | Native Title determinations, claims and applications at a point |
| Queensland Government spatial services | `spatial-gis.information.qld.gov.au/arcgis/rest/services/` | Queensland locality and regional ecosystem at a point |

ALA links in answers open `biocache.ala.org.au` with `disableAllQualityFilters=true`. `src/recipes.md` documents each request.

## Data provenance

- **Records** come from the museum's own collection database, which the museum shares with ALA (for the Queensland Museum, the dataset "Queensland Museum provider for OZCAM", `dr344`). ALA then processes them: it matches names to its taxonomy, checks coordinates and attaches spatial layers. The script reports both what the museum supplied (`raw_` fields) and ALA's processed values, and says when they differ.
- **Every answer** carries the query, a link to the same search on ALA's website, the retrieval time and the date ALA last loaded the museum's records, so a reader can rerun it.
- **Place layers** come from ALA's spatial service, the National Native Title Tribunal and Queensland Government spatial services, each named with its version in the answer.
- **The Queensland collecting regions** (`profiles/qm/regions.json`) are a seven-region classification by Lily Kumpe, version 1.0, matching the region codes in the Queensland Museum's collection records. Each region is a set of whole local government areas, with boundaries from "Local government area boundaries - Queensland" (© State of Queensland, CC BY 4.0), simplified to about 200 m. They are the only data stored in this repository; everything else is fetched at the time of the question.
- **Field names** in lists and CSV files are those ALA returns. Most are Darwin Core terms (`catalogNumber`, `scientificName`, `typeStatus`, `recordedBy`, `eventDate`, `decimalLatitude`, `coordinateUncertaintyInMeters`, `dataGeneralizations` and others); fields prefixed `raw_` hold the values as the museum supplied them, and a few (`sensitive`, `collectionName`) are ALA's own.
- **Nothing is cached or stored** except the CSV and map files a person asks for.

## Known limitations

- The limits of ALA's data listed under "What ALA can't tell you" apply to every answer.
- Only one museum profile exists (Queensland Museum). The state services in place context cover Queensland only.
- ALA returns nothing past record 5,000 in a search. The script splits larger lists by decade, year and family, but lists of tens of thousands of records are slow and maps of them are crowded.
- Searches by collector or name author are approximate: collector matches a surname anywhere in the collector field; author matches names that begin with the author, so a second-named co-author is missed.
- ALA refuses some AI tools' own web fetch (HTTP 403), so when the script can't run, the skills give links, not figures.
- Changes to ALA's web services can break the script. The live tests check behaviour against ALA; run them before relying on a new release.
- claude.ai, ChatGPT and Copilot in VS Code are untested.

## Privacy

The script sends your search terms (registration numbers, names, coordinates) to ALA and the other services above, and nothing else. It stores nothing, except the CSV and map files you ask for. The agent tool you use has its own privacy terms.

## Citing

The software is archived on Zenodo. Cite the version you used:

> Kumpe, L. (2026). *ALA Collection Skills: Cross-platform AI agent skills for accessing natural history collections through the Atlas of Living Australia* (Version 0.2.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24852453

| DOI | Points to |
|---|---|
| [10.5281/zenodo.24852453](https://doi.org/10.5281/zenodo.24852453) | Version 0.2.0 only. Use this in a paper, so readers get the exact code you used. |
| [10.5281/zenodo.24852452](https://doi.org/10.5281/zenodo.24852452) | All versions; always resolves to the latest. Use this to refer to the project as a whole. |

[CITATION.cff](CITATION.cff) holds the same details; GitHub's "Cite this repository" button gives them in APA and BibTeX. The [Zenodo record](https://zenodo.org/records/24852453) offers other formats.

When you publish results found with these skills, also cite the data: ALA and the museum's dataset, with the query and retrieval date from the answer's source line. Data returned by ALA keeps the licence its provider set; the Queensland Museum's dataset on ALA is under CC BY 3.0 (checked 5 December 2026).

## Acknowledgement

These skills depend on the Atlas of Living Australia, which supplies the records, name matching and spatial layers. ALA asks users to acknowledge it as follows:

> We acknowledge the use of the Atlas of Living Australia, (https://ror.org/018n2ja79). The Atlas of Living Australia is made possible by contributions from its partners. It is supported by the Australian Government's National Collaborative Research Infrastructure Strategy (NCRIS) and is hosted by CSIRO.

For ALA itself, cite: Belbin L, Wallis E, Hobern D, Zerger A (2021) The Atlas of Living Australia: History, current state and future directions. *Biodiversity Data Journal* 9: e65023. https://doi.org/10.3897/BDJ.9.e65023

## Another museum

The museum is set by a profile: `profiles/<museum>/profile.json` (ALA institution and dataset identifiers, collections, example numbers, wording) and, optionally, a region file. Copy `profiles/qm/`, change the values, and build with `python3 build.py --profile profiles/<museum>`. The state services for place context cover Queensland only.

## For maintainers

```
src/ala.py               the one script (copied into every skill by build.py)
src/caveats.md           source line, caveats, fallback modes (shared)
src/recipes.md           ALA URL templates for when the script can't run (shared)
src/map_template.html    the map page (records map only)
src/answer_rules.md      the four rules at the top of every SKILL.md
src/skills/*/SKILL.md    skill instructions, with {{MUSEUM}}-style placeholders
profiles/qm/             profile.json and regions.json for the Queensland Museum
skills/                  built skills: don't edit; run build.py and commit the result
tests/test_ala.py        offline tests, plus live ALA tests when ALA answers
```

- Build: `python3 build.py --zip`. It checks each skill against the Agent Skills rules, with claude.ai's 200-character limit on descriptions, and writes the ZIPs to `dist/`.
- Test: `python3 -m unittest discover tests` (set `ALA_OFFLINE=1` to skip the live tests).
- Release: update the version in `src/ala.py`, `.claude-plugin/plugin.json` and `CITATION.cff`, add a CHANGELOG entry, build, commit, then tag `v<version>` and push the tag. The GitHub workflow builds the ZIPs and attaches them to a release.

### What ALA does that the script works around (checked 5 December 2026)

- Pages above 100 records return HTTP 503; past record 5,000 ALA returns nothing, silently. The script splits larger requests by decade, then year, then family.
- Area filters work only on layers ALA has indexed on the records: IBRA 7 (`cl1048`, `cl1049`) and local government areas 2023 (`cl11170`), not IBRA 7.1 or LGA 2025, which were indexed on fewer than 1,000 of the Queensland Museum's 915,565 records.
- Collector and author searches can't use a leading wildcard; the script uses ALA's tokenised collector field and a prefix match on authorship.
- Registration numbers match case-sensitively.

## Licence

MIT, © 2026 Lily Kumpe. See [LICENSE](LICENSE).

`profiles/qm/regions.json` (and its copies in `skills/*/assets/`) is adapted from "Local government area boundaries - Queensland", © State of Queensland (Department of Natural Resources and Mines, Manufacturing and Regional and Rural Development), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and available from the [Queensland Government open data portal](https://www.data.qld.gov.au/dataset/local-government-area-boundaries-queensland). Changes: whole local government areas combined into seven regions and simplified to about 200 m. Keep this attribution when you redistribute the file. The same notice is in the file itself and in [NOTICE](NOTICE).
