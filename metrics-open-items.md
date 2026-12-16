# Governance by Design — metrics open items

PROMPT-VERSION: 2026-12-03

Carry-forward list for the next stats refresh. Review every item here before
regenerating `stats.json` and editing the modeled-return block in `index.html`.
Nothing in this file is published; it exists so that judgment calls made in one
update are not silently re-inherited in the next.

---

## 1. Human-review haircut — CLOSED 2026-11-03

**Decision (Rich, 2026-11-03, Decision Sheet 1b):** the row label now reads
"~10–15%, computed at 15%" and the provenance line states that the share is Rich's
own self-reported estimate, was 25% when first published, and has fallen as more
preparation and review moved to the system. No timing sample was taken; the range
form (option 2 of the basis list below) was chosen over a point value so the
input does not read as derived. Net is computed at the conservative 15% end.

**Carry-forward:** if a timing sample is ever taken, replace the range with the
measured share and say so in the provenance line. Until then the self-reported
label must stay.

<details><summary>Original item as written 2026-09-12 (for the record)</summary>


**Where it lives:** `index.html`, "How this estimate is modeled" table, the row
"Less human review I still do (~25%)". It is a modeled input, not governed
telemetry — no script derives it.

**Status (2026-09-12, Rich):** 25% is roughly 10 points too high. Manual review
time has dropped materially since more of the resume tailoring prep and review
work moved to Claude. Candidate value is 15%, possibly closer to 10%.

**Not changed in the 2026-09-12 update** — the number was left at 25% so the
refresh shipped one reviewed change set. Deliberately conservative: understating
the return is the safe direction of error on a public page.

**Effect of the change** (gross modeled effort ~349 hrs, ~20 hrs build + upkeep):

| Review haircut | Net returned | Multiple of build cost |
| -------------- | ------------ | ---------------------- |
| 25% (published today) | ~261 hrs | ~13× |
| 15% | ~296 hrs | ~15× |
| 10% | ~314 hrs | ~16× |

**Before changing it, establish a basis.** The per-task times in the table are
conservative estimates and labelled as such, but the haircut is the one input
that moves in Rich's favour as the system matures — which is exactly the input a
skeptical reader will press on. A defensible basis, in rough order of effort:

1. Time a representative sample — two or three application review cycles end to
   end, plus a week of intake/evaluation review — and derive the share.
2. Failing that, state the haircut as a range (e.g. "10–15%") rather than a point
   value, and say in the provenance line that it is Rich's own estimate of review
   effort, self-reported.

Whichever is chosen, the provenance line under the table must keep saying which
figures are telemetry and which are estimate. Do not let a self-estimated input
drift into looking derived.

---

</details>

---

## 2. Return rate over time — the story the current page cannot yet tell

**What Rich wants to show:** not just the current return, but how the rate of
return has *increased over time* as confidence in the system grew and more of the
work was handed over. The falling review haircut (item 1) is the clearest
single indicator of that trend — it is the trend, quantified.

**BUILT 2026-09-12.** `generate_stats.py` now appends each snapshot to
`Site/stats-history.jsonl` (one JSON object per line) before overwriting
`stats.json`. Append-only; a re-run on the same date replaces that date's line
rather than adding a duplicate.

**Backfilled from the repo's own commit history** of `stats.json` in
`RBielonko/governance-by-design` — the only historical record that existed, and a
genuine one: it is what was actually published, when. Nothing had to be captured
by hand. Data points on file:

| Published | Roles screened | Evaluations | Instruction set |
| --------- | -------------- | ----------- | --------------- |
| 2026-07-14 (`63854b0`) | 66 | 29 | 2026-07-10-r2 |
| 2026-08-05 (`ac19943`) | 194 | 73 | 2026-07-30 |
| 2026-09-12 (`bd0f24d`) | 699 | 141 | 2026-09-05 |
| 2026-11-03 (`290813b`) | 2972 | 292 | 2026-10-31 |

**Semantics to preserve:** the history is a record of *published* snapshots. The
two backfilled rows are published snapshots by definition, and the 2026-09-12 row
was set to match what is live. Keep it that way — a line in this file that was
never on the site would make the trend a record of local runs instead of a record
of the public claim.

**Hazard this creates (see also item 4):** the script writes a history line on
every run, published or not. Run it on a day you have already pushed and both
`stats.json` and the history line move ahead of the reviewed prose in
`index.html`, silently.

**If it is built, note the governance framing** — a trend chart of review share
over time is a claim about Rich's own effort, so under decision #4 (every claim
traces to a governed source, including claims about myself) it needs the same
provenance discipline as anything else on the page: either measured, or plainly
labelled as self-estimated.

---

## 4. Generator guard against outrunning the reviewed prose — BUILT 2026-11-03

**Observed 2026-09-12, in this folder.** The generator was re-run after the
2026-09-12 update had already been reviewed and pushed. Daily intake had added
roles in the meantime, so the run produced 717 roles where the published page
says 699 — and wrote that straight into `stats.json`, into the `FALLBACK` block
in `index.html`, and into the history file. The prose counts in `index.html`
(699, in five places) were untouched, because no script derives them.

The result was a page whose telemetry and whose prose disagreed, with nothing
saying so. All three artifacts were restored to the published 699 snapshot.

**Why it matters here specifically:** this is the page's own decision #1 failing
on the page itself — a derived view drifting from the record with a clean-looking
output. It is also decision #5's failure mode: what is deployed is not what was
approved, and nothing surfaces the gap.

**BUILT 2026-11-03 (Rich, Decision Sheet 5a).** `generate_stats.py` now reads the
summary prose in `index.html` (the `screened <b>N</b> roles … produced <b>N</b>
documented` sentence) before writing and prints either `OK: prose matches telemetry
(N/N)` or a `WARNING` naming both figures; a third WARNING covers the case where
the prose cannot be located, so an omitted check never looks like a clean one. It
warns, it does not block: the first run of a normal refresh is expected to WARN
(prose is edited after regeneration), and the refresh is not done until a second
run prints OK. Verified on this update: WARNING 699/141 vs 2972/292, then OK
2972/292 after the prose edit.

**As originally proposed (2026-09-12):** before writing, have the generator
compare its counts against the numbers in `index.html`'s prose and print an
explicit line either way — matched, or a loud WARNING naming both figures. Per
the page's own rule, an omitted check and a clean check must not look the same,
so it should say "prose matches telemetry (699/141)" when it does. Cheap, and it
turns a silent drift into a visible one.

**Working rule (unchanged):** regenerate only as the first step of an update you
intend to review and publish. A regeneration is not a read-only operation — the
guard surfaces drift, it does not prevent it.

---

## 5. Closed in the 2026-11-03 update — for reference, no action

- Build-cost figure raised from ~20 to ~30 hrs (Rich, Decision Sheet 2b) to carry
  the upkeep since 2026-09-12; the return multiple is quoted against 30.
- Applications count in the modeled table is 128 role folders under
  `Applications/` (same basis as September). Cross-check: APPLIED +
  CLOSED_REJECTED + CLOSED_WITHDRAWN in the state file was also 128.
- `DUPLICATE` status rows (15, new since September) are counted in "roles
  screened" (Decision Sheet 3a): they went through the screen and the screen
  found the duplicate.
- Incident-driven controls counter stays at 3 (Decision Sheet 4a); no new
  incident-driven control since 2026-09-12.
- The 15-min-per-screen assumption was kept (Decision Sheet 6a) although with
  2,641 of 2,972 roles screened out it now carries ~68% of the gross figure. If a
  reader presses on it, the fallback shown in that sheet was 10 min/screen
  (gross ~842 hrs, net at 15% ~716 hrs).
- Backups of all five Site files as of before this refresh:
  `_backups/Site_2026-11-03_pre-stats-refresh/`.

---

## 3. Closed in the 2026-09-12 update — for reference, no action

- Applications count in the modeled table is the count of application folders
  under `Applications/` (auditable artifact count), not a status-derived count.
- Build-cost figure covers design, build **and** upkeep to date (~20 hrs), not
  the original 8-hour initial build, so the return multiple stays defensible as
  volume grows.
- `generate_stats.py` version regex fixed: it took `max()` over every
  `PROMPT-VERSION` match in `task-prompts.md`, and the literal `YYYY-MM-DD`
  placeholder sorted above every real date, so the published instruction-set
  version was the placeholder. Now matches ISO dates only.
- That defect was **not** logged as a fourth incident-driven control (Rich,
  2026-09-12): the "controls added from incidents" count is for controls added
  after a real operational failure, not for a defect in the reporting script
  caught and fixed in the same pass. Counter stays at 3.

---

## 5. 2026-12-03 refresh: carried forward

**Refreshed 2026-12-03** (Rich asked for the figures to be updated with the sixth design decision). Telemetry 4,229 roles / 352 evaluations; 155 application folders (role-level folders under `Applications/`, same convention as 128 on 2026-11-03); haircut and per-task times unchanged. Gross ~1,476 hrs, net ~1,255 at 15%. Generator second run printed OK 4229/352.

**CLOSED 2026-12-03: build-cost figure set to ~32 hrs by Rich** (the added time was mostly the source changes and the Indeed connection issues). Net ~1,255 / 32 = about 39x; the tile says 39x and the prose keeps "on the order of forty times". Original note follows for the record. The page still said ~30 hrs (set 2026-11-03), which gave about 42x. A month of upkeep has passed, so 30 is now a stale input that moves the multiple in Rich's favour. Rich to set the figure before pushing: 35 gives about 36x, 40 gives about 31x. When it changes, update the tile note, the prose ("30 hours", "forty times") and the table row together.

**History line.** `stats-history.jsonl` now has a 2026-12-03 line. Item 2's rule is that the history records published snapshots. If the push happens on a later date, re-run the generator that day so the line matches what went live.

**New page.** `source-inventory.html` has its own generator (`tools/generate_source_inventory.py`) and a private counts file (`source-inventory-data.json`) that must not be pushed. Its figures start 2026-09-01; the reason is in that script's header.

---

## 6. 2026-12-16 refresh: carried forward

**Refreshed 2026-12-16** with the seventh design decision (Field Guide to Job Search Junk and Junk or Legit?, under `junk/`), Rich's Afternoon 2 decision 1b. Telemetry 4,629 roles / 378 evaluations (generator second run printed OK 4629/378). Applications: 168 role-level folders under `Applications/`, same convention as 155 on 2026-12-03. Haircut, per-task times and build cost (~32 hrs) unchanged. Design decision 7 text approved by Rich as drafted (decision 3a). Gross ~1,609 hrs, net ~1,367 at 15%, about 43x; the prose keeps "on the order of forty times".

**Application count cross-check (Rich 2026-12-16, decision 2a: publish with 168; reconcile before the next refresh).** On 2026-11-03 the folder count and APPLIED + CLOSED_REJECTED + CLOSED_WITHDRAWN agreed (128). Today they differ: 168 folders vs 157 by status. The page uses folders, as before. Some folders may be kickoffs for roles that were not submitted. Still open: find the 11 extra folders before the next refresh.

**CLOSED 2026-12-16: build-cost figure kept at ~32 hrs** (Rich, decision 1a). The two side-project afternoons are showcase work, not upkeep of the search system, so they are not counted in it.

**History line.** `stats-history.jsonl` now has a 2026-12-16 line. If the push happens on a later date, re-run the generator that day so the line matches what went live.

**New pages.** `junk/` (Field Guide page, game, note, boards, PDF) is built by `Side Projects/Junk Field Guide/build_site.py`; never hand-edit its files. Backups of the five Site files as of before this refresh: `_backups/Site_2026-12-16_pre-stats-refresh/`.
