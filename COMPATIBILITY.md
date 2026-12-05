# Compatibility

Which agent tools load these skills, run `scripts/ala.py` and reach ALA. Each section gives the date of the checks, and each row says how the tool was checked. "Not tested" means nobody has tried the tool yet; it says nothing about whether it works.

## Version 0.2.0 (5 December 2026)

Not yet tested in any tool. It changes wording and packaging only: skill descriptions are now 200 characters or fewer, because claude.ai's documentation sets that limit for uploaded skills (the 0.1.x descriptions, 495 to 590 characters, would probably have been refused there); the caveats are reworded; and the ZIPs' files are readable by everyone. The script's queries are unchanged, and its unit tests (5 offline, 8 live) passed against ALA on 5 December 2026.

## Checked 5 December 2026 (version 0.1.0 tested, fixes released as 0.1.1)

All tests ran on one Mac (macOS, Python 3.12) with the Queensland Museum profile.

| Tool | Loads the skills | Runs the script | Reaches ALA | Fallback seen | How checked |
|---|---|---|---|---|---|
| Claude Code 2.1.201 (CLI, macOS) | Yes: chose the right skill unprompted for a lookup, a count and a map | Yes | Yes, all six hosts | In Claude Code's sandbox, with ALA's hosts not allowed, the script failed cleanly. With the script unavailable, ALA refused the agent's web fetch (HTTP 403). Both times the agent gave links (mode C) and no figure | `claude -p` with the ZIP unpacked into a project's `.claude/skills/`; three runs on 0.1.0, two on the fixed builds |
| OpenAI Codex CLI 0.171 (bundled with the ChatGPT Mac app) | Yes: read the right SKILL.md from `.agents/skills/` | Yes | Yes, with network access on | Network off: script failed cleanly, then Codex read the count off ALA's website with a browser tool (83, correct) | `codex exec` in a scratch folder; two runs on 0.1.0, one on an interim fixed build (a later run stopped at the account's usage limit) |
| claude.ai (web, desktop app) | Not tested | Not tested | Not tested | Not tested | Needs a ZIP uploaded in Customize > Skills |
| ChatGPT | Not tested | Not tested | Not tested | Not tested | Needs a ZIP uploaded in Skills > Create > Upload from your computer |
| GitHub Copilot in VS Code | Not tested | Not tested | Not tested | Not tested | VS Code 1.146 on the test Mac has no Copilot extension |

### Fallbacks

| Mode | Result, 5 December 2026 |
|---|---|
| B, the agent's web fetch | **Fails in Claude Code**: ALA answered Claude Code's web fetch with HTTP 403 on `api.ala.org.au` and `biocache-ws.ala.org.au`, from the same Mac where the script, curl and a browser all got HTTP 200. So ALA refuses the fetcher itself; the network was open. One curl request sent with ChatGPT's agent user agent also got 403, so ChatGPT's web fetch will probably fail the same way (inference, not tested in ChatGPT). A browser tool that loads ALA's website did work in Codex. |
| C, ready-made links | **Works.** All ten URL recipes returned HTTP 200 with the expected counts (T3520: 1 record; Salticidae holotypes: 83; Coleoptera: 131,751; 10 km of -27.25, 152.85: 979). The website links opened in a browser and showed the same counts once ALA's default data-quality filter was off (see the fix below). |

### The map on a phone

Checked in the Claude desktop app's browser, emulating a 375 × 812 phone (Android Chrome user agent, touch), with 2,442 Eungella records. No horizontal scrolling. The year slider (both ends), the colour menu, both checkboxes and the record list all worked. Map tiles loaded. Not yet checked on a real phone.

### What broke and was fixed in 0.1.1

1. ALA links showed fewer records than the answer. ALA's website hides records that its default data profile marks as lower quality; the API doesn't. The link for Salticidae holotypes showed 78 against the script's 83. Every ALA link now carries `disableAllQualityFilters=true` and shows the same count.
2. Codex left out the caveats and the source line, and added a collector from the literature as if ALA had supplied it. The script now returns the finished source line (`source.markdown`) and the caveats that apply (`caveats_to_state`). Each SKILL.md opens with four rules: answer from ALA only, with anything else under "Not from ALA"; state the caveats; end with the source line; on an error, follow `what_next`. On rerun, Codex kept the collector in a separate "Not from ALA" paragraph and ended with the source line. Claude Code stated every caveat. Whether Codex now states them is untested: its last run used a build from before `caveats_to_state`.
3. Mode B gave the wrong advice when ALA refused the fetch. The agent told the person to allow ALA's hosts, which would not help. `caveats.md` now says a 403 from ALA to the agent's fetch means going straight to links, and the script's network errors carry a `what_next` hint.
4. The map's key covered most of the map on a phone when colouring by family. The key is now a "Key" button, closed on narrow screens and open on wide ones. Zoom buttons and checkboxes are larger on touch screens.
