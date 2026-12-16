#!/usr/bin/env python3
"""
generate_stats.py -- builds the obfuscated stats.json for the public
"Governing an AI-Run Workflow" page from job_search_state.json.

DESIGN RULES (do not change without an approved decision):
  1. Output NEVER contains company names, role titles, URLs, comp data,
     or outcome statuses (rejected / open / interviewing). It contains
     only aggregate role-type percentages and process telemetry.
  2. Role-type classification is deterministic, keyword-based on
     role_title only, with fixed precedence: AI > Security/Privacy >
     Data Governance > Adjacent. Same input file => same output.
  3. Donut population: roles that received a full written evaluation or
     advanced beyond one (i.e., every status except SURFACED and
     SCREENED_OUT). Screened-out roles never got a fit evaluation, so
     they don't describe the target market.
  4. Human review before publish: this script only writes stats.json
     locally. Nothing reaches the public page until Rich reviews the
     file and pushes it himself.

BEFORE PUBLISHING A REFRESH: read Site/metrics-open-items.md. It carries the
judgment calls that are not derived by this script -- the modeled-return table in
index.html (per-task times, application count, review haircut, build cost) is
hand-maintained and this script does not touch it. The prose/telemetry guard below
tells you when the summary prose has fallen behind the telemetry.

Usage: python3 generate_stats.py [path-to-Job-Search-folder] [output-path]
Defaults: parent folder of this script's repo layout may differ; pass paths explicitly.
"""
import json, re, sys, datetime, pathlib

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
OUT  = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(__file__).resolve().parent.parent / "stats.json"

STATE = ROOT / "job_search_state.json"
PROMPTS = ROOT / "task-prompts.md"

# Statuses meaning "received a full written evaluation or advanced beyond one"
EVALUATED_PLUS = {
    "EVALUATED_DECLINED", "RECOMMENDED", "IN_PROGRESS", "APPLIED",
    "INTERVIEWING", "OFFER", "CLOSED_REJECTED", "CLOSED_WITHDRAWN",
    "CLOSED_POSTING_REMOVED",
}

# Precedence-ordered classification rules (first match wins).
RULES = [
    ("AI & Data Governance",     re.compile(r"\bai\b|\bai/ml\b|responsible ai", re.I)),
    ("Governance + Security / Privacy", re.compile(r"security|cyber|privacy", re.I)),
    ("Data Governance",          re.compile(r"governan|steward|data quality|master data|\bmdm\b|data management|policy", re.I)),
    ("Adjacent Data Leadership", re.compile(r".", re.S)),  # catch-all
]

# Controls adopted because a real failure was observed (curated; update
# only when a new incident-driven control lands in task-prompts.md):
#   1. Newsletter sender-allowlist matching (missed-issue incident, 2026-07-07)
#   2. RETRIEVAL PROTOCOL positive-evidence rule (closed posting surfaced as open)
#   3. Write discipline: backup-first, read-back verify, no concurrent
#      writers / quiet window (state-file truncation, 2026-07-08)
CONTROLS_FROM_INCIDENTS = 3

def classify(title: str) -> str:
    for label, rx in RULES:
        if rx.search(title or ""):
            return label
    return "Adjacent Data Leadership"

def main():
    data = json.loads(STATE.read_text(encoding="utf-8"))
    roles = {k: v for k, v in data.items() if k != "meta" and isinstance(v, dict)}

    evaluated = {k: v for k, v in roles.items() if v.get("status") in EVALUATED_PLUS}
    mix = {}
    for v in evaluated.values():
        mix[classify(v.get("role_title", ""))] = mix.get(classify(v.get("role_title", "")), 0) + 1
    total = sum(mix.values()) or 1
    mix_pct = {k: round(100 * n / total) for k, n in sorted(mix.items(), key=lambda kv: -kv[1])}
    # rounding drift correction so percentages sum to 100
    drift = 100 - sum(mix_pct.values())
    if drift and mix_pct:
        top = next(iter(mix_pct))
        mix_pct[top] += drift

    evals_on_file = sum(1 for v in roles.values() if v.get("eval_file"))

    prompt_version = "unknown"
    if PROMPTS.exists():
        # Only real ISO dates count. A literal "YYYY-MM-DD" placeholder in the
        # source sorts above every real date under max(), which silently published
        # the placeholder as the deployed instruction-set version (fixed 2026-09-12).
        versions = re.findall(r"PROMPT-VERSION:\s*(\d{4}-\d{2}-\d{2})", PROMPTS.read_text(encoding="utf-8"))
        if versions:
            prompt_version = max(versions)

    stats = {
        "generated_at": datetime.date.today().isoformat(),
        "market_mix_pct": mix_pct,               # percentages only, no counts
        "telemetry": {
            "roles_screened_against_written_criteria": len(roles),
            "written_evaluations_on_file": evals_on_file,
            "applications_submitted_without_human_signoff": 0,  # by design: APPLIED requires explicit human confirmation
            "controls_added_from_incidents": CONTROLS_FROM_INCIDENTS,
            "instruction_set_version": prompt_version,
        },
    }
    # --- Guard: reviewed prose must agree with telemetry (open item 4, built 2026-11-03) ---
    # The summary prose in index.html (roles screened / evaluations) is hand-edited and
    # no script derives it. On 2026-09-12 a re-run after publish moved stats.json, the
    # FALLBACK block and the history line ahead of that prose with no signal. Per the
    # page's own rule, an omitted check and a clean check must not look the same, so
    # this prints an explicit line either way. It never blocks the write: the prose is
    # edited after regeneration in a normal refresh, so a WARNING here is expected on
    # the first run and must be cleared by a second run before pushing.
    index = OUT.parent / "index.html"
    t_roles = stats["telemetry"]["roles_screened_against_written_criteria"]
    t_evals = stats["telemetry"]["written_evaluations_on_file"]
    if index.exists():
        m = re.search(r"screened <b>([\d,]+)</b> roles.*?produced <b>([\d,]+)</b> documented",
                      index.read_text(encoding="utf-8"), re.S)
        if m:
            p_roles, p_evals = (int(m.group(i).replace(",", "")) for i in (1, 2))
            if (p_roles, p_evals) == (t_roles, t_evals):
                print(f"OK: prose matches telemetry ({t_roles}/{t_evals})")
            else:
                print(f"WARNING: index.html prose says {p_roles}/{p_evals} roles/evaluations but "
                      f"telemetry is {t_roles}/{t_evals} -- update the reviewed prose before publishing")
        else:
            print("WARNING: could not locate the summary prose counts in index.html -- "
                  "prose/telemetry check NOT performed")
    else:
        print("WARNING: index.html not found next to the output -- prose/telemetry check NOT performed")

    # --- History: append before overwriting the snapshot (added 2026-09-12) ---
    # stats.json is a snapshot; each run used to overwrite the last, so the system
    # retained no history of its own telemetry and no trend could be drawn from it.
    # One JSON object per line, appended before OUT is rewritten. Append-only: this
    # never edits or deletes existing lines. Re-running on the same date replaces
    # that date's line rather than adding a duplicate, so a same-day correction
    # doesn't show up as two data points.
    history = OUT.parent / "stats-history.jsonl"
    try:
        lines = []
        if history.exists():
            lines = [ln for ln in history.read_text(encoding="utf-8").splitlines() if ln.strip()]
        kept, replaced = [], False
        for ln in lines:
            try:
                if json.loads(ln).get("generated_at") == stats["generated_at"]:
                    replaced = True
                    continue
            except json.JSONDecodeError:
                pass  # never drop a line we can't parse
            kept.append(ln)
        kept.append(json.dumps(stats, sort_keys=True))
        history.write_text("\n".join(kept) + "\n", encoding="utf-8")
        print(f"{'Replaced' if replaced else 'Appended'} {stats['generated_at']} in {history} "
              f"({len(kept)} data point{'s' if len(kept) != 1 else ''} on file)")
    except OSError as e:
        # History is a nice-to-have; never let it block the publish path.
        print(f"WARNING: could not update {history}: {e}")

    OUT.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(json.dumps(stats, indent=2))

    # Keep index.html's baked-in FALLBACK (shown when the fetch fails,
    # e.g. the page opened as a local file) in sync with stats.json.
    index = OUT.parent / "index.html"
    if index.exists():
        html = index.read_text(encoding="utf-8")
        new_html, n = re.subn(
            r"/\*FALLBACK-START\*/.*?/\*FALLBACK-END\*/",
            "/*FALLBACK-START*/" + json.dumps(stats, indent=4) + "/*FALLBACK-END*/",
            html, count=1, flags=re.S)
        if n == 1:
            index.write_text(new_html, encoding="utf-8")
            print(f"Synced FALLBACK block in {index}")
        else:
            print("WARNING: FALLBACK markers not found in index.html — fallback NOT synced.")

if __name__ == "__main__":
    main()
