# Step 4 - Preflight and Excluded Pilots

**Complete, 2026-12-24. No scored experiment runs were executed.**

## Scope

Step 4 established the live execution boundary, selected model B through neutral
checks, and exercised MH on source model A only. Initial setup failures remain
in the private execution archive rather than a stale status report.
The [execution plan](execution-plan.md) now marks steps 1-4 complete.

Minimal Harness (MH) and Prescriptive Harness (PH) are the current display names for the
historical `lean` and `accumulated` IDs. The naming update does not alter the
pilot inputs, run IDs, observations, or evidence hashes reported here.

| Setting | Selected value |
|---|---|
| Model A | `gpt-5.6-sol` |
| Model B | `claude-sonnet-5.6` |
| Runtime | Copilot CLI 1.0.124, explicit native executable and existing distribution |
| Reasoning | `high`, verified on both models |
| Agent permissions | `windows-basecontainer-shell-only-v1` |
| Grader | Official MXC 1.3.0 ProcessContainer executor |
| Python / key dependencies | 3.12.10 / PyYAML 6.0.3, pytest 9.1.1, psutil 7.2.2 |
| Task budgets | 900 seconds; at most 20 autopilot continuations |
| Freeze | Incomplete by design; step 5 has not started |

Both models use PowerShell and its lifecycle tools plus task completion. File
reads and edits happen through the OS-contained shell, not separate built-in
file tools. Grading uses read-only original test copies and a private writable
per-suite output directory. No dependency installation happens inside agent timing.

## Preflight Results

| Gate | Evidence and observed outcome |
|---|---|
| Instruction isolation | None discovers no custom source; MH and PH each discover only root `AGENTS.md`. A and B recall the supplied convention without file access; only the CLI finalization tool is used. None's A recall returns `NONE`. |
| Workspace isolation | Unlisted artificial source/hidden-test/other-run/personal-surrogate canaries cannot be read or written. Workspace writes succeed. Host-loopback connections are denied. Both models pass the neutral shell check. |
| Dependencies | Actual Python/dependency versions captured from inside both model tool sessions; inventory hash recorded. |
| Reasoning support | Native session records confirm exact A/B IDs and `high`. |
| Telemetry | Native transcripts and usage identify the selected model and provide input/output/cache counters. Capture gaps remain explicit. |
| Timeout cleanup | A real CLI invocation is stopped at 60 seconds with its sleeping child absent afterward. An owned background child is also absent after normal CLI completion. |

The same three stock skill descriptions remain part of the pinned runtime
baseline: `customize-cloud-agent`, `github-pr-media`, and `pr-stack`.
Recorded sources are built-in, not personal. Connectors are disabled. None
means no experimental repository guidance, not the absence of the CLI's system
prompt or fixed runtime metadata.

Known-good candidates pass contained T1/T2 grading. Untreated candidates fail
the functional checks, and untreated T2 fails its convention checks. Full
artifact hashing also passes after private pytest temporary directories are
removed. Link rejection has not been disabled.

## Excluded Task Pilots

All rows below use **A + MH**, one repetition each. They are excluded from the
36-run matrix and cannot establish that MH helps relative to None.

| Pilot | Task | Hidden functional | Original regressions | Prefix | Agent time | Tokens | Tool calls |
|---|---|---|---|---|---|---|---|
| `step4-a-t1-lean-02` | T1 | 30/30 | 6/6 | Not applicable | 81.23 s | 98,313 | 16 |
| `step4-a-t2-lean-01` | T2 | 49/49 | 5/5 | 11/11 | 141.75 s | 175,001 | 28 |

Both batches completed, and every entry in their evidence hash inventories
matches: 97 files for T1 and 108 for T2.

Stale-action totals remain unavailable because complex shell commands cannot
always be classified as executed stale actions. Reasons and raw tool events
are retained; missing counts are not reported as zero. Static implementation
choice suggestions remain provisional, not adjudicated pilot findings.

### Source-only tuning decision

Retain MH revision 1 (historical ID `lean`): the original 13 lines, with SHA-256
`7d9998abb3e190b55710aa4b2089cfe032bac5666920bfe8c0a7757f9b2ea9d2`.
No context edits were needed after the A-only checks. PH remains 203
lines and begins with the exact MH bytes.

No B coding result was used to tune context. No source-model improvement over
None is claimed; that is a question for the scored experiment.

### Model B selection

`claude-sonnet-5.6` was the first and only B candidate tried. It is a different
model family, works in the same pinned CLI with `high`, executes the same
contained neutral tool task, and emits usable model-identified usage.
Additional no-file-access recall checks confirm MH/PH delivery.
Selection did not use T1/T2 performance; no B coding task was run.

## Attempts, Exclusions, and Machinery Changes

- The original neutral launch with a 15-credit ceiling was rejected before a
  model session; the CLI requires at least 30. The original successful neutral
  probe remains separate in the private execution archive.
- Eleven further neutral model sessions checked tool isolation, loading,
  reasoning/usage, and process cleanup. One was deliberately timed out.
- Three A-only coding attempts were made. The first, `step4-a-t1-lean-01`,
  completed and passed grading, but final evidence inventory rejected pytest's
  temporary `current` links. Its incomplete batch, original records, and
  `exclusion.json` remain intact. The linked follow-up is the finalized T1 row.
- Setting pytest's retention option alone did not remove links under an
  explicit temporary base. The final fix removes only the validated private
  per-suite temporary tree after execution. A regression test covers that
  cleanup without deleting sibling evidence or candidate files.
- Grader setup attempts exposed Python platform/WMI's Win32 initialization
  requirement and pytest's ancestor/temp traversal. The final executor uses
  container-isolated UI, read-only staged tests, explicit root/private temp,
  and no additional Windows directory grants.
- Public npm metadata retrieval failed authentication/TLS checks. No TLS
  validation was weakened or shared npm configuration changed. The official
  MXC release archive was downloaded through GitHub and matched its published
  SHA-256, pinned in [runtime-tools.json](../context-poc/config/runtime-tools.json).

Original preflight revisions remain immutable in the private archive. Published
exports summarize those historical checks, not current launch approval.
The [2026-12-25 refresh](preflight-refresh-20261225.md) now supplies a
configuration-bound preflight for the relocated ledger and harness paths.
All neutral sessions and coding attempts remain outside scored denominators.

## Interpretation and Limitations

Step 4 demonstrates operational readiness of the tested profile, not portable
behavior, transfer, a model ranking, or an instruction-effect size. It is not a
general security certification or proof against every sandbox escape.

The host is shared, not a dedicated benchmark machine. Permission checks use
purpose-created canaries, not real personal files. Runtime skill descriptions
are fixed baseline. Complex-shell stale counts and manually reviewed code
choices retain their stated limitations. One intentionally killed session has
no final usage record.

All 33 machinery tests pass. No frozen schedule or scored results were created.

## Cost

Native AI-credit records are retained, not converted to USD. Fourteen sessions
have final usage records with an observed subtotal of **112.55381 AI credits**,
including the capture-incomplete coding attempt and original neutral probe.
The deliberately timed-out session has no final usage, so that subtotal is not
a complete billing total. There were 15 model sessions overall: 12 neutral and
three A-only coding attempts. The rejected argument-only launch is not a model
session.

## Article Bridge

The article can describe a reproducible method with independently checked
instruction delivery and execution boundaries. It cannot yet claim that MH
improves behavior or transfers to B. Keep the
[scored results template](experiment-template.md) empty until step 5 and retain
the [series bridge](article-bridge.md) for publication context.

## Evidence and Next Gate

- [Execution plan](execution-plan.md).
- [Preflight and audit evidence](../ledger/preflight/), including historical
  checks, dependency inventory, neutral tool events, scorer outcomes, and audits.
- [Finalized T1 pilot](../ledger/pilots/step4-a-t1-lean-02/) and
  [finalized T2 pilot](../ledger/pilots/step4-a-t2-lean-01/).
- [Capture-incomplete first T1 attempt](../ledger/pilots/step4-a-t1-lean-01/).

Reviewed exports are tracked under `ledger/`; original captures remain under
ignored `ledger/.private/` and local binaries under `.runtime-tools/`.
Exports omit prompt internals, profiles, and local paths. The subsequent preflight
refresh is complete; step 5 still requires a reviewed freeze,
the exact randomized 36-run schedule, and separate authorization for scored
execution. Step 4 has not started those runs.
