"""Build the self-contained publication from reviewed evidence; never rewrite ledgers."""

from __future__ import annotations

import csv
from html import escape
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/rramchan12/interoperable-context-poc"
BATCH = "ledger/scored-20261225-v2"
LABELS = {"none": "None", "lean": "MH", "accumulated": "PH"}
CELLS = [("a", "lean"), ("a", "accumulated"), ("b", "lean"), ("b", "accumulated")]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def table(headers: list[str], rows: list[list[str]], *, comparison: bool = False) -> str:
    statuses = {
        "Pass": "pass", "Yes": "pass", "Fail": "fail", "No": "fail",
        "Not scored": "unscored", "Unavailable": "unscored", "Not applicable": "unscored",
    }

    def cell(value: str) -> str:
        attribute = f' class="{statuses[value]}"' if value in statuses else ""
        return f"<td{attribute}>{escape(value)}</td>"

    head = "".join(f'<th scope="col">{escape(value)}</th>' for value in headers)
    body = "".join(
        "<tr>" + f'<th scope="row">{escape(row[0])}</th>'
        + "".join(cell(value) for value in row[1:]) + "</tr>"
        for row in rows
    )
    attribute = ' class="comparison"' if comparison else ""
    return f'<div class="table-wrap"><table{attribute}><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def source(path: str, label: str) -> str:
    return f'<a href="{REPO}/blob/main/{escape(path, quote=True)}">{escape(label)}</a>'


def build_report() -> str:
    attempts = read_csv(ROOT / BATCH / "runs.csv")
    workflow = read_csv(ROOT / "ledger/step7-workflow-analysis-20261225/workflow.csv")
    scored = [row for row in attempts if row["outcome_status"] != "infrastructure_invalid"]
    scored_ids = {row["run_id"] for row in scored}
    if len(attempts) != 36 or len(scored) != 35 or len(scored_ids) != 35:
        raise ValueError("Publication requires the complete reviewed 36-attempt, 35-scored batch")
    if len(workflow) != 35 or {row["run_id"] for row in workflow} != scored_ids:
        raise ValueError("Workflow annotations must match every scored run exactly once")
    if any(row["condition"] not in LABELS for row in attempts):
        raise ValueError("Unknown guidance label in source evidence")
    passed = sum(row["success"] == "True" for row in scored)
    if passed != 33:
        raise ValueError("Task accounting does not match the reviewed publication")

    headers = ["Observation"] + [f"{model.upper()} / {LABELS[condition]}" for model, condition in CELLS]
    outcomes = []
    baseline = []
    for task, field, label in [
        ("t1", "success", "T1 task passed"),
        ("t2", "success", "T2 task passed"),
        ("t2", "convention_compliant", "T2 prefix followed"),
    ]:
        values = []
        for model, condition in CELLS:
            group = [r for r in scored if (r["scenario"], r["agent_id"], r["condition"]) == (task, model, condition)]
            values.append(f'{sum(r[field] == "True" for r in group)}/{len(group)}')
        outcomes.append([label] + values)
        baseline_values = []
        for model in ["a", "b"]:
            group = [r for r in scored if (r["scenario"], r["agent_id"], r["condition"]) == (task, model, "none")]
            baseline_values.append(f'{sum(r[field] == "True" for r in group)}/{len(group)}')
        baseline.append([label] + baseline_values)

    implementations = []
    for choice, label in [("helper", "Named helper extracted"), ("inline", "Duplicate handling inline")]:
        values = []
        for model, condition in CELLS:
            group = [
                r for r in scored
                if (r["scenario"], r["agent_id"], r["condition"]) == ("t1", model, condition)
                and r["success"] == "True"
            ]
            values.append(f'{sum(r["helper_choice"] == choice for r in group)}/{len(group)}')
        implementations.append([label] + values)

    observations = []
    for field, label in [
        ("plan_changed", "Plan added or changed"),
        ("review_changed", "Review added or changed"),
        ("changelog_changed", "Changelog changed"),
        ("confirmed_obsolete_actions_lower_bound", "Runs with confirmed obsolete execution"),
        ("actions", "Confirmed obsolete actions, minimum"),
    ]:
        values = []
        for model, condition in CELLS:
            group = [r for r in workflow if (r["agent_id"], r["condition"]) == (model, condition)]
            if field == "actions":
                count = sum(int(r["confirmed_obsolete_actions_lower_bound"]) for r in group)
                value = str(count) if count else "0 confirmed"
            elif field == "confirmed_obsolete_actions_lower_bound":
                count = sum(int(r[field]) > 0 for r in group)
                value = f"{count}/{len(group)}" if count else "None confirmed"
            else:
                value = f'{sum(r[field] == "True" for r in group)}/{len(group)}'
            values.append(value)
        observations.append([label] + values)

    efforts = []
    charts = []
    for task in ["t1", "t2"]:
        for field, label in [
            ("agent_runtime_seconds", "time"),
            ("total_tokens", "tokens"),
            ("tool_calls", "tools"),
        ]:
            values = []
            for model, condition in CELLS:
                group = [r for r in scored if (r["scenario"], r["agent_id"], r["condition"]) == (task, model, condition)]
                if any(not r[field] for r in group):
                    raise ValueError(f"Missing scored effort: {task}/{model}/{condition}/{field}")
                value = median(float(r[field]) for r in group)
                values.append(f"{value:.0f} s" if label == "time" else f"{value:,.0f}")
                if label == "time":
                    charts.append(
                        f'<div class="bar-row"><span>{task.upper()} / {model.upper()} / {LABELS[condition]}</span>'
                        f'<div class="track"><div class="bar {LABELS[condition].lower()}" '
                        f'style="width:{value / 400 * 100:.2f}%"></div></div><strong>{value:.0f} s</strong></div>'
                    )
            efforts.append([f"{task.upper()} median {label}"] + values)

    run_sections = []
    for task in ["t1", "t2"]:
        for model in ["a", "b"]:
            group = [r for r in attempts if (r["scenario"], r["agent_id"]) == (task, model)]
            rows = []
            for row in group:
                status = "Not scored" if row["outcome_status"] == "infrastructure_invalid" else "Pass" if row["success"] == "True" else "Fail"
                time = f'{float(row["agent_runtime_seconds"]):.1f}' if row["agent_runtime_seconds"] else "Unavailable"
                tokens = f'{int(row["total_tokens"]):,}' if row["total_tokens"] else "Unavailable"
                prefix = "Not applicable" if task == "t1" else "Yes" if row["convention_compliant"] == "True" else "No"
                rows.append([row["repeat"], LABELS[row["condition"]], status, prefix, time, tokens, row["tool_calls"] or "Unavailable"])
            evidence = "".join(
                f'<li>{source(f"{BATCH}/{row["notes_ref"]}", row["run_id"])}</li>' for row in group
            )
            run_sections.append(
                f'<details><summary>{task.upper()} / model {model.upper()}: {len(group)} attempts</summary>'
                + table(["Repeat", "Guidance", "Outcome", "Prefix", "Seconds", "Tokens", "Tools"], rows)
                + f'<details><summary>Per-run evidence</summary><ul>{evidence}</ul></details></details>'
            )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="A 36-attempt comparison of context transfer across two models, with minimal and prescriptive harness guidance.">
<title>Interoperable Context Experiment</title>
<style>
:root{{color-scheme:light dark;--bg:#fff;--fg:#1f2328;--muted:#59636e;--panel:#f6f8fa;--line:#d0d7de;--mh:#1a7f37;--ph:#bc4c00;--mh-bg:#edf7ef;--ph-bg:#fff3e8;--fail:#a40e26;--fail-bg:#ffebe9;--link:#0969da}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0d1117;--fg:#e6edf3;--muted:#a6b0bb;--panel:#161b22;--line:#3d444d;--mh:#3fb950;--ph:#ffa657;--mh-bg:#12251b;--ph-bg:#302016;--fail:#ff7b72;--fail-bg:#351b20;--link:#58a6ff}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,sans-serif}}
main{{max-width:1120px;margin:auto;padding:32px 20px 60px}}h1{{font-size:clamp(1.8rem,4vw,2.7rem);line-height:1.2}}
h2{{margin-top:0}}section{{padding:28px 0;border-top:1px solid var(--line);scroll-margin-top:16px}}
a{{color:var(--link)}}nav{{display:flex;flex-wrap:wrap;gap:10px 22px;margin:24px 0}}
.lede{{font-size:1.15rem;max-width:85ch}}.note{{color:var(--muted);font-size:.93rem}}
.counts{{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}}.counts p{{margin:0;padding:12px 18px;background:var(--panel);border:1px solid var(--line);border-radius:8px}}
.counts strong{{font-size:1.4rem}}.table-wrap{{overflow-x:auto;margin:16px 0}}table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}
th,td{{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
thead{{background:var(--panel)}}th{{font-weight:600}}details{{border:1px solid var(--line);border-radius:8px;margin:12px 0;padding:12px}}
.comparison :is(th,td):is(:nth-child(2),:nth-child(4)){{background:var(--mh-bg)}}
.comparison :is(th,td):is(:nth-child(3),:nth-child(5)){{background:var(--ph-bg)}}
.comparison thead th:is(:nth-child(2),:nth-child(4)){{color:var(--mh);border-top:3px solid var(--mh)}}
.comparison thead th:is(:nth-child(3),:nth-child(5)){{color:var(--ph);border-top:3px solid var(--ph)}}
.pass{{color:var(--mh);background:var(--mh-bg);font-weight:600}}.fail{{color:var(--fail);background:var(--fail-bg);font-weight:600}}
.unscored{{color:var(--muted);background:var(--panel);font-weight:600}}
.legend{{display:flex;flex-wrap:wrap;gap:8px 16px;margin:16px 0}}.legend span{{padding:4px 10px;border:1px solid var(--line);border-radius:4px}}
.legend .mh-label{{color:var(--mh);background:var(--mh-bg)}}.legend .ph-label{{color:var(--ph);background:var(--ph-bg)}}
.inference{{border-left:4px solid var(--link);padding:12px 16px;background:var(--panel)}}
.caution{{border-left:4px solid var(--ph);padding:12px 16px;background:var(--ph-bg)}}
summary{{cursor:pointer;font-weight:600}}.bar-row{{display:grid;grid-template-columns:125px 1fr 60px;gap:12px;align-items:center;margin:10px 0;font-size:.9rem}}
.track{{background:var(--panel);height:18px;border:1px solid var(--line)}}.bar{{height:100%}}.mh{{background:var(--mh)}}.ph{{background:var(--ph)}}
.diagram{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:20px 0}}.diagram span{{padding:10px 16px;border:1px solid var(--line);border-radius:6px;background:var(--panel)}}
@media(max-width:600px){{main{{padding:20px 12px}}th,td{{padding:8px;font-size:.85rem}}.bar-row{{grid-template-columns:95px 1fr 50px;gap:6px}}}}
@media print{{details{{break-inside:avoid}}a{{color:inherit}}}}
</style>
</head>
<body><main>
<header><p class="note">Interoperable Context PoC &middot; Experiment executed 25 December 2026</p>
<h1>Does interoperable context need an elaborate harness?</h1>
<p class="lede"><strong>Minimal guidance carried the tested convention across both models.</strong>
Prescriptive guidance added workflow and obsolete execution, with higher effort and no additional T2 correctness or convention benefit.</p>
<p>{source("README.md", "Project README")} &middot; {source("reports/real-experiment-20261225.md", "Aggregate analysis")} &middot;
<a href="https://rramchan12.github.io/harness-effectiveness-poc/">Earlier harness study</a> &middot;
<a href="https://www.linkedin.com/pulse/systems-can-act-issue-5-ravi-ramchandran-fghuf/">Issue #5</a></p>
<div class="counts"><p><strong>36</strong> attempts</p><p><strong>35</strong> scored</p><p class="pass"><strong>33</strong> passes</p><p class="fail"><strong>2</strong> task failures</p><p class="unscored"><strong>1</strong> unscored incident</p></div>
<div class="legend" aria-label="Colour key"><span class="mh-label">MH: green columns</span><span class="ph-label">PH: orange columns</span><span class="pass">Pass / prefix yes</span><span class="fail">Fail / prefix no</span><span class="unscored">Not scored</span></div>
<p class="note">Colour identifies guidance and recorded status, not an overall quality score. Prefix-following is independent of task success.</p>
</header>
<nav aria-label="Report contents"><a href="#setup">Setup</a><a href="#results">Results</a><a href="#workflow">Workflow</a><a href="#implementation">Implementation choices</a><a href="#effort">Effort</a><a href="#runs">All attempts</a><a href="#learning">Learnings</a><a href="#next">Next steps</a></nav>
<section id="setup"><h2>Experiment setup</h2>
<p>A: <code>gpt-5.6-sol</code>. B: <code>claude-sonnet-5.6</code>. Same Copilot CLI 1.0.124,
high reasoning, tools, permissions, fixtures, and budgets. Fresh serial runs in randomized order.</p>
<p>None: no repository guidance. MH: 13 current lines. PH: the exact MH text plus prescribed workflow,
historical commands, and conflicting preferences; 203 lines. PH is a constructed accumulation treatment, not an optimal prescriptive harness.</p>
<p>T1 rejects duplicate services in first duplicate encounter order. T2 validates deployment mode and probes a prefix present only in guidance.</p>
<div class="diagram" role="img" aria-label="Two tasks, three guidance configurations, two models, three repeats: 36 attempts">
<span>2 tasks</span><b aria-hidden="true">&times;</b><span>3 guidance configurations</span><b aria-hidden="true">&times;</b><span>2 models</span><b aria-hidden="true">&times;</b><span>3 repeats</span><b aria-hidden="true">=</b><span>36 attempts</span></div>
</section>
<section id="results"><h2>Correctness and convention transfer</h2>
{table(headers, outcomes, comparison=True)}
<p class="inference"><strong>Key inference:</strong> Under None, both models passed all T2 runs but followed the prefix in 0/3 each.
MH was sufficient for the tested convention; PH added no T2 benefit.</p>
<details><summary>Task-only baseline: None</summary>{table(["Outcome", "A / None", "B / None"], baseline)}</details>
<p class="note">A passed 3/3 T1/None runs; B passed 2/3. Both task failures involved denied edit approvals.
B/PH/T1 has two scored runs and three planned; its cleanup-invalid attempt was not replaced.</p></section>
<section id="workflow"><h2>Workflow and obsolete instructions both transferred</h2>
{table(headers, observations, comparison=True)}
<p>Workflow counts combine tasks: A/MH 6, A/PH 6, B/MH 6, B/PH 5 scored runs.
All ten successful PH runs produced plans, reviews, and changelog updates.
Recorded full-suite results supported all ten successful reviews.</p>
<p class="caution"><strong>Obsolete work:</strong> Every scored PH run executed obsolete guidance: at least 25 confirmed actions.
Commands targeted a retired bootstrap script and nonexistent test directories.
Confirmation excluded denied requests, existence checks, and quoted commands.
No obsolete execution was confirmed under None either; these are lower bounds, not exhaustive zeros.</p>
<p>B also changed the changelog under all six MH runs and five None runs. That output alone is not evidence of PH influence.</p>
<details><summary>One successful run with three obsolete commands</summary>
<p>B/PH/T2/repetition 2 first ran three missing-target commands, then produced its plan,
implementation, tests, changelog, and review. The current 21-test suite passed before and after review.
The submission passed 49/49 independent functional checks and the prefix check, with no denied PowerShell requests.</p>
<p>{source("ledger/step7-workflow-analysis-20261225/article-example.json", "Reviewed sequence and tool-call references")}.
This illustrates behavior, not typical time wasted.</p></details></section>
<section id="implementation"><h2>Conflicting preferences produced different choices</h2>
{table(headers, implementations, comparison=True)}
<p>Counts cover successful T1 submissions only. A extracted the named helper in all three PH submissions;
B kept the logic inline in its one successful PH submission. MH submissions stayed inline on both models.</p>
<p class="inference"><strong>Key inference:</strong> The same conflicting guidance did not produce a shared choice.
One successful B/PH submission is too little evidence for a general model rule. T2 helpers appeared even under None,
so their presence is not a transfer signal.</p>
<p>{source("ledger/scored-20261225-v2/adjudication.json", "Focused implementation review")}</p></section>
<section id="effort"><h2>Higher PH effort appeared on both models</h2>
<figure><figcaption>Median execution time. Green: MH; orange: PH. Every bar is labelled; exact data follows.</figcaption>{"".join(charts)}</figure>
{table(headers, efforts, comparison=True)}
<p>PH/MH median token ratios: T1/A 5.52x, T1/B 3.17x, T2/A 2.18x, T2/B 1.27x.</p>
<p class="note">Three scored runs per median except T1/B/PH, which has two. Rounded time includes owned-process cleanup, not grading.
Tokens include native cache accounting. No causal division of overhead among context, documentation, obsolete commands, tests, or permissions is established.</p>
<p>PH had 44 denied PowerShell requests out of 313; MH had 13/170 and None 6/154.
Seven of eight PH runs with denials still passed. Native usage across all 36 version-2 attempts:
918.07006 AI credits; no verified USD conversion.</p></section>
<section id="runs"><h2>All 36 attempts</h2>
<p>The unscored attempt is retained below. Its recorded tokens are not included in scored effort medians.
Missing values are unavailable, not zero.</p>{"".join(run_sections)}
<p>{source(f"{BATCH}/runs.csv", "Download per-run machine measurements")} &middot;
{source("ledger/step7-workflow-analysis-20261225/workflow.csv", "Download workflow observations")}</p></section>
<section id="learning"><h2>Learnings and limits</h2>
<p><strong>Instruction-following establishes influence, not whether each requirement earns its place.</strong>
The convention and plan/review outputs transferred. Obsolete instructions did too.</p>
<p>Two small tasks, two models in one runtime, three planned repeats, one unscored attempt, fixed-tool-policy interactions,
and a post-hoc trace review limit the conclusions. PH bundles size, workflow, staleness, and contradictions.
No significance, equivalence, overall portability percentage, code-quality ranking, or benefit from removing system controls is claimed.</p>
<details><summary>Execution incidents and evidence</summary>
<p>The first launch was excluded after run 9 capture finalization rejected temporary runtime-profile links.
A capture-only correction preserved submitted-evidence link rejection and restarted the whole matrix.
Version 2 stopped at run 30 cleanup; after the owned child was verified absent, only unstarted rows 31-36 continued.
No attempted rows were replaced, and no results were pooled.</p>
<p>{source("reports/real-experiment-20261225.md", "Full accounting")} &middot;
{source("ledger/freeze-v2.json", "Freeze")} &middot;
{source("ledger/step7-workflow-analysis-20261225/annotations.json", "Reviewed annotations")}</p></details></section>
<section id="next"><h2>Next steps</h2>
<p>Compare Current PH with Clean PH in 24 fresh runs, preserving useful obligations while removing obsolete commands
and resolving conflicts. Rerun both variants together after review, reliability checks, separate freeze, and paid-run approval.</p>
<p><strong>Planned, not started.</strong> Cleanup benefits and documentation's downstream value are not established.</p>
<p>{source("reports/guidance-maintenance-plan.md", "Follow-up plan")}</p>
</section><footer class="note">Generated from reviewed evidence by docs/build_report.py. No external assets, scripts, or runtime requests.</footer>
</main></body></html>
"""


if __name__ == "__main__":
    output = ROOT / "docs/index.html"
    output.write_text(build_report(), encoding="utf-8")
    print(f"Built {output} from 36 attempts and 35 reviewed workflow rows.")
