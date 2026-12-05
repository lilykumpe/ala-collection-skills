# Example questions

Questions to try with the Queensland Museum profile. Ask in your own words; the assistant picks the skill. Expected answers are what ALA returned on 5 December 2026 and will change as ALA's data changes.

## Checks after installing

Three questions that show whether the skills loaded, whether the script ran, and whether it reached ALA. If you get links instead of figures, the script couldn't reach ALA (see "Install" in the README).

1. "What is Queensland Museum T7107? Is it a type and who collected it?"
   Expect: a holotype of *Monteithocanthon glaber*, Binna Burra, 29 May 1957, with no collector given on ALA.
2. "How many Salticidae holotypes does the Queensland Museum have on ALA?"
   Expect: 83.
3. "Map the Queensland Museum's dung beetle (Scarabaeinae) type specimens from Lamington National Park."
   Expect: 4 records (1 holotype, 3 paratypes) and an HTML map file.

## One specimen

- "What is QM T3520?" (ALA shows a different name from the one the museum supplied.)
- "Is J71262 on ALA, and where was it collected?" (A sensitive species: the location is blurred to 10 km.)
- "Does ALA have a photo of T7652?"
- "How does QM S70747 appear to the public on ALA?"

## Counts and lists

- "How many Coleoptera records does the Queensland Museum have on ALA?"
- "Which beetle families have the most Queensland Museum type specimens?"
- "List the Queensland Museum's Salticidae holotypes as a CSV."
- "What did Monteith collect for the museum between 1980 and 1990?"
- "Which species described by Girault have type specimens at the Queensland Museum?"
- "What percentage of the museum's Lepidoptera records have coordinates?"
- "Which Queensland Museum records were collected before 1901?"

## Places

- "What bioregion, protected area and council area is -16.81, 145.63 in?"
- "Where was T7107 collected, and is that inside a national park?"
- "Is there a Native Title determination where this specimen was collected?"
- "Which Queensland Museum collecting region is Lamington in?"

## Maps and areas

- "What has the Queensland Museum collected within 10 km of -27.25, 152.85?"
- "Show the museum's records from the Wet Tropics bioregion by decade."
- "Map the museum's frog records from Eungella."
- "I'm doing fieldwork near Kuranda (-16.81, 145.63) next month. What has the museum already collected within 5 km?"

## Questions the skills will decline

These need the museum's own database, so the assistant should say so rather than estimate:

- "How many specimens does the Queensland Museum hold in total?"
- "Which drawer is T7107 in?"
- "How many beetles are still to be databased?"
