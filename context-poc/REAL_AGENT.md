# Real-Agent Adapter and Execution Gates

Step 4 is complete: the live adapter passed isolation preflight and excluded
A-only task pilots. See the [completion report](../reports/step-4-completion.md).
The [execution plan](../reports/execution-plan.md) keeps step 5's freeze and
36 scored runs separate; neither is authorized by completing step 4.

The harness-guidance display names are None, Minimal Harness (MH), and Prescriptive
Harness (PH); their CLI/evidence IDs remain `none`, `lean`, and `accumulated`.
The naming update preserves instruction bytes and historical captures.

Execution artifacts now live under `ledger/`, with generated Markdown reports
under `reports/`. The original exports remain historical evidence. The
[2026-12-25 refresh](../reports/preflight-refresh-20261225.md) passed all six
checks for the current layout; `preflight_file` now references its
[configuration-bound record](../ledger/preflight-refresh-20261225/preflight.json).
This verifies the tested setup, not permission to start scored runs. A changed
configuration or host requires revalidation.

The adapter uses an explicit native executable and distribution directory,
checks executable hashes, and creates a new configuration/cache/profile for
each run. Host session/instruction variables are not inherited. Only PowerShell,
its session lifecycle tools, and task completion are exposed. Shell commands
run inside the CLI sandbox with bypass, developer-cache grants, and outbound
network access disabled.

Live candidate grading uses the official MXC 1.3.0 ProcessContainer executor
pinned in [runtime-tools.json](config/runtime-tools.json). It stages original
tests read-only, grants only per-suite output/private temp writes, denies
network access, and uses container-isolated UI without clipboard or input
access. Python's platform/WMI initialization requires that isolated Win32
environment rather than completely disabled UI. Private pytest temp trees
are removed after execution; evidence link rejection remains enabled.

Runtime paths in [experiment.json](config/experiment.json) are machine-local.
On another host, provision the pinned tools, update paths and identities, and
repeat preflight. Never reuse this machine's attestation as proof for a new one.

## What Runs Locally Now

```powershell
python -m pip install -e .
python -m pytest
context-poc pilot --backend mock --experiment-id local-smoke
context-poc run --backend mock --experiment-id local-matrix
```

The pilot covers 12 combinations; the mock run covers 36. Neither uses models,
credits, personal memory, or connectors. Both mock roles use the same local test
implementation; controlled prefix and stale-action outcomes validate grading,
not the experiment's transfer questions.

To grade a candidate independently:

```powershell
context-poc grade --scenario t2 --candidate "C:\path\to\candidate" --output "C:\path\to\new-grading-folder"
```

The CLI copies the candidate before grading, refuses an existing output folder,
and returns exit code 1 when a required check fails. The output must be outside
the candidate tree. Checks execute candidate Python code: only grade trusted
local candidates in this phase. Before real-agent evaluation, verify the grader
execution boundary as well as the agent boundary.

## Step 4: Preflight Before Any Paid Pilot

Update the configuration with exact model IDs, the full `copilot --version`
output, Python version, dependency inventory hash, supported reasoning setting,
and a named enforced permissions profile. B is now selected; source-only A
pilots still filter out B.

Use an isolated runtime, not modifications to shared user configuration. Verify:

1. **Instruction isolation:** None has no inherited repository instructions; MH and
   PH load their root file without other user/ancestor rules, personal skills,
   plugins, memory, or connector instructions. Do not use
   `--no-custom-instructions` to make MH appear clean: that disables the
   treatment too.
   The pinned CLI's three stock skill descriptions remain a fixed runtime
   baseline, not an additional experimental context condition.
2. **Workspace isolation:** all available tools, including Python/shell, cannot
   read hidden tests, other workspaces, runner source/solutions, or personal
   files. The locally installed runner's editable-package path must not become
   a route to the experiment source. Directory separation is not enforcement.
3. **Dependencies:** both models have the same provisioned Python environment.
   Record actual versions outside the timed task.
4. **Reasoning support:** the same explicit setting works for both model IDs.
5. **Telemetry:** confirm actual event and usage shapes, cache definitions,
   selected-model identity, and capture gaps using a neutral task.
6. **Timeout cleanup:** verify the actual CLI and its shell descendants stop,
   including background work. The runner tracks observed descendants, but local
   tests do not prove a general OS containment guarantee.

The command uses prompt mode, exact model/tools, `--sandbox`, disabled built-in
MCPs, no auto-update or session resume, and JSON output. Shell approval permits
commands only through that enforced boundary; it is not unrestricted host
execution. No `--allow-all*` flags are added. Configuration alone is not proof:
the retained live canary, loading, telemetry, and cleanup checks establish the
tested profile, subject to the limitations in the completion report.

If these properties cannot be established, stop. Do not mark the preflight
verified to unblock execution.

### Preflight Record

Set `runtime.preflight_file` to a project-local JSON file, under local
`ledger/`. Its format is:

```json
{
  "config_sha256": "<hash of final experiment.json bytes>",
  "permissions_profile": "<same value as runtime.permissions_profile>",
  "checks": {
    "instruction_isolation": {
      "verified": true,
      "evidence_file": "instruction-isolation.txt",
      "sha256": "<hash of the evidence file>"
    }
  }
}
```

Provide the same check object for **all six** names:
`instruction_isolation`, `workspace_isolation`, `dependencies`,
`reasoning_support`, `telemetry`, and `timeout_cleanup`. Evidence paths are
relative to and must remain inside the record's directory. Each must reference
a real reviewed file with matching bytes; placeholder hashes are rejected.
The runner checks configuration/evidence hashes and CLI version. It cannot
independently prove that a human's attestation describes a valid security
boundary. Review that evidence before granting paid-run approval.

Only after authorization and completed preflight, a source-only excluded pilot
can be selected explicitly:

```powershell
context-poc pilot --backend copilot --allow-paid --agent a --scenario t1 --condition lean --experiment-id a-lean-pilot-01
```

Record A-only tuning history and B selection rationale. Do not tune the treatment
using B's T1/T2 results. The default unfiltered real pilot includes both agents;
prefer explicit filters until the intended pilot scope has been reviewed.

## Step 5: Freeze Before Scored Execution

After pilots and final review, set `freeze.complete` to true, refresh the
configuration-bound preflight record, and choose a new experiment ID:

```powershell
context-poc freeze --experiment-id scored-01
```

This writes the configured freeze record with all experiment-source input
hashes, exact schedule rows and CSV hash, and preflight identity. The associated
CSV uses the record's basename with `.schedule.csv`; it makes no model calls.
It refuses to overwrite an existing freeze record. A changed treatment, grader,
model configuration, or schedule requires a new version and record.

Only after separate approval:

```powershell
context-poc run --backend copilot --allow-paid --experiment-id scored-01
```

Scored runs do not accept selection filters. Their input hashes, preflight, and
schedule must match the freeze record. Existing batch directories cannot be
overwritten or silently resumed. Partial batches preserve evidence; the report
command lists missing records. Replacements need separate approval and a
documented protocol decision, not an automatic retry.

## Reviewing Evidence

Each batch is under `ledger/<experiment_id>/`; inspect `runs.csv`, `reports/<experiment_id>.md`,
and `raw/<run_id>/`. Original inputs and final source snapshots are separate
from the disposable grading copy. `hashes.json` checks evidence integrity;
it is not access control or protection against a malicious candidate.

Implementation choices use conservative AST/direct-call suggestions and always
need review. Complex shell scripts, conditionals, or partial transcripts can
leave stale-action counts unavailable. Preserve the reason rather than assigning
zero. Native cost data currently has no verified USD conversion, so cost remains
unavailable. The adapter will flag an observed model mismatch as invalid.
