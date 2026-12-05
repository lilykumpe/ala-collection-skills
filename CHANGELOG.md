# Changes

## Unreleased

- README: Zenodo DOI badge and how to cite. CITATION.cff: the version DOI (10.5281/zenodo.24852453) and concept DOI (10.5281/zenodo.24852452).

## 0.2.0 (5 December 2026)

Released 5 December 2026: https://github.com/lilykumpe/ala-collection-skills/releases/tag/v0.2.0, archived as https://doi.org/10.5281/zenodo.24852453.

Ready for people who have never seen it. Published title "ALA Collection Skills: Cross-platform AI agent skills for accessing natural history collections through the Atlas of Living Australia"; repository and package name `ala-collection-skills`; MIT licence.

- The README, CITATION.cff, .zenodo.json and plugin.json state that this is independently developed software, not an official product of the Atlas of Living Australia or Queensland Museum, and that Queensland Museum is the author's affiliation only (ROR https://ror.org/035zntx80).
- README: a note on Darwin Core field names in lists and CSV files.
- The Queensland collecting regions now carry their provenance: each region is a set of whole local government areas from "Local government area boundaries - Queensland" (© State of Queensland, CC BY 4.0). The attribution is in `regions.json`, `profile.json`, the new `NOTICE`, the README, CITATION.cff and .zenodo.json, and the script returns it (`credit`) with every collecting region. The region geometry is unchanged.
- ORCID added for the author.
- The release workflow refuses a tag while CITATION.cff, .zenodo.json, LICENSE or README.md still holds a placeholder marked PENDING.

- Skill descriptions shortened to 200 characters or fewer, the limit for skills uploaded to claude.ai (the Agent Skills standard allows 1,024). The example questions moved into a "When to use" section in each SKILL.md. `build.py` now enforces the 200-character limit.
- Caveats reworded for readers new to ALA: "ALA copies the museum's records" for the lag; "blurred on purpose" for generalised locations; "records the museum has entered in its database and shared with ALA" for databased records. The disclaimer now says records can contain errors and covers publications. New caveat C8: ALA's website hides some records by default, so a search there shows fewer. The source line reads "Counts are of records on ALA, not specimens held."
- `caveats.md` asks for ALA's name in full and a few words on each technical term the first time it appears.
- ZIPs are now the same on every machine (fixed file dates and order) and their files are readable by everyone (0644), since ChatGPT has been reported to refuse skills from ZIPs whose files are not.
- README sections on requirements and supported platforms, the services and APIs used, data provenance, known limitations, citing, and acknowledging ALA (ALA's suggested wording and Belbin et al. 2021). A fuller statement that this is independent software, not an ALA product.
- CITATION.cff and .zenodo.json: fuller description, biodiversity informatics keywords, references to ALA and Belbin et al. 2021. CITATION.cff validated with cffconvert; .zenodo.json against the zenodraft Zenodo metadata schema 0.3.0.
- The GitHub workflow tests on Python 3.10, 3.12 and 3.13.
- New: README for first-time users, `EXAMPLES.md`, `LICENSE` (MIT), `CITATION.cff`, `.zenodo.json`, `.claude-plugin/marketplace.json` (install from GitHub in Claude Code), and a GitHub workflow that builds and tests the skills and attaches the ZIPs to a release.

## 0.1.1 (5 December 2026)

Fixes from the first round of compatibility tests (`COMPATIBILITY.md`).

- ALA links now carry `disableAllQualityFilters=true`, so the page shows the same records the script counted (without it, Salticidae holotypes showed 78 against 83).
- The script returns the finished source line (`source.markdown`), the caveats that apply (`caveats_to_state`) and, after a network error, a `what_next` hint.
- Every SKILL.md opens with four answer rules (`src/answer_rules.md`): ALA only, with anything else under "Not from ALA"; the caveats; the source line last; what to do on an error.
- `caveats.md`: a 403 from ALA to the agent's web fetch means going straight to links (mode C).
- `recipes.md`: website links turn off ALA's default data profile and say how to check it is off.
- Map: the key is a "Key" button, closed on narrow screens; larger zoom buttons and checkboxes on touch screens.

## 0.1.0 (5 December 2026)

First build, from the design sketch of 5 December 2026. Four skills (specimen lookup, collection questions, place context, records map), one script, the Queensland Museum profile, shared caveats and URL recipes. Tested on macOS against live ALA on 5 December 2026. ALA's duplicate fix was not live (the five check numbers each returned one record).
