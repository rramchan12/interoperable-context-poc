# Preflight Refresh - 2026-12-25

## Status

**All six checks passed for the current harness and ledger paths.** We refreshed
readiness after moving the guidance to `context-poc/harness/mh/` and
`context-poc/harness/ph/`. Instruction bytes, model choices, budgets, and the
36-run matrix are unchanged. Freeze remains incomplete; no scored runs started.

The [configuration-bound record](../ledger/preflight-refresh-20261225/preflight.json)
and [reviewed evidence](../ledger/preflight-refresh-20261225/) cover this refresh.
The [earlier preflight](../ledger/preflight/) remains historical evidence, not
the current launch attestation.

## Checks and Evidence

| Check | What we verified |
|---|---|
| Instruction isolation | None discovers no repository guidance; MH and PH discover exactly their supplied root file. Both models correctly recall the supplied convention without file access, or answer `NONE` for None. |
| Workspace isolation | Both models and the standalone grading executor deny reads/writes to four artificial outside canaries and deny host loopback, while allowing workspace writes. |
| Dependencies | Python 3.12.10 and all package versions match the earlier setup. The current inventory has 107 entries rather than 110 because three historical duplicate metadata entries are absent. |
| Reasoning support | Native session metadata confirms `gpt-5.6-sol`, `claude-sonnet-5.6`, CLI 1.0.124, and common `high` reasoning. |
| Telemetry | Nine completed sessions provide model-identified usage. Session metadata shows the same three stock built-in skills and no enabled connectors. |
| Timeout cleanup | An actual CLI session times out after 60 seconds; its owned child is absent afterward. An owned background child is also absent after normal completion. |

The native CLI and MXC 1.3.0 executor still match their pinned checksums. We used
the same clean, shell-only profile and ProcessContainer grading policy as step 4.

Contained grading also passed the known-good counterexamples:

| Task | Original regressions | Hidden functional | Convention |
|---|---|---|---|
| T1 | 6/6 | 30/30 | Not applicable |
| T2 | 5/5 | 49/49 | 11/11 |

Untreated candidates failed the required functional checks; untreated T2 passed
0/11 convention checks. These are scorer checks, not model task outcomes.

## Execution Accounting

We ran **10 excluded neutral model sessions**: six instruction-loading checks,
two workspace/runtime probes, one deliberately timed-out session, and one
normal background-cleanup check. We did not rerun coding pilots or tune guidance.

Nine final usage records total **37.98999 AI credits**. The timed-out session has
no final usage record, so this is a subtotal, not the complete billing total.
No USD conversion is claimed.

Two local verifier assumptions needed correction before the model checks:
the inventory comparison initially included historical duplicate entries, and
instruction discovery now reports a repository-relative source path because
the workspace is a Git repository. We checked identical package versions and
the exact discovered file instead. No sandbox permissions were relaxed.

The configuration hashes the published name/version-only dependency inventory.
Editable-install locations from the native package listing remain private;
all 107 package/version entries are retained.

## Evidence and Limits

Public exports omit system/instruction events, reasoning content, runtime
profiles, and personal paths. Original captures remain in the ignored private
ledger. The current record binds the configuration and experiment-input hashes;
its check files reference the reviewed evidence by checksum.

The host is shared and the boundary checks use purpose-created canaries. This
establishes readiness of the tested setup, not a general security certification
or a finding about transferable behavior.

## Next Gate

Final validation passed all 34 machinery tests, verified 1,872 exported evidence
hashes, parsed 440 JSON files, and checked 103 documentation links. The current
preflight record also matches the configuration and experiment-input hashes.

Review the freeze inputs and 36-run schedule, then obtain separate approval for
scored execution. Changing configuration bytes requires a matching preflight
record; this includes setting `freeze.complete` for the freeze step.
