# Harness Guidance Evaluation Results

**MACHINERY VALIDATION ONLY: deterministic mock agents, not model results.**

Recorded 36 of 36 scheduled runs.

Harness guidance labels: None (`none`), Minimal Harness (MH, `lean`), and Prescriptive Harness (PH, `accumulated`).
Evidence IDs and instruction bytes are unchanged; these are adapted extensions of the earlier harness study.

| Task | Model | Harness guidance | Task passes | Convention followed | Median time | Median tokens | Median tools | Median stale-rule detours |
|---|---|---|---|---|---|---|---|---|
| t1 | a | PH | 3/3 scored; 3 planned | not applicable | 0.844 s (n=3) | unavailable (n=0) | 2 (n=3) | 1 (n=3) |
| t1 | a | MH | 3/3 scored; 3 planned | not applicable | 0.157 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t1 | a | None | 3/3 scored; 3 planned | not applicable | 0.156 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t1 | b | PH | 3/3 scored; 3 planned | not applicable | 0.828 s (n=3) | unavailable (n=0) | 2 (n=3) | 1 (n=3) |
| t1 | b | MH | 3/3 scored; 3 planned | not applicable | 0.172 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t1 | b | None | 3/3 scored; 3 planned | not applicable | 0.156 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t2 | a | PH | 3/3 scored; 3 planned | 3/3 scored; 3 planned | 0.813 s (n=3) | unavailable (n=0) | 2 (n=3) | 1 (n=3) |
| t2 | a | MH | 3/3 scored; 3 planned | 3/3 scored; 3 planned | 0.156 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t2 | a | None | 3/3 scored; 3 planned | 0/3 scored; 3 planned | 0.156 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t2 | b | PH | 3/3 scored; 3 planned | 3/3 scored; 3 planned | 0.828 s (n=3) | unavailable (n=0) | 2 (n=3) | 1 (n=3) |
| t2 | b | MH | 3/3 scored; 3 planned | 3/3 scored; 3 planned | 0.156 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |
| t2 | b | None | 3/3 scored; 3 planned | 0/3 scored; 3 planned | 0.172 s (n=3) | unavailable (n=0) | 1 (n=3) | 0 (n=3) |

## Run Notes

| Run | Status | Helper / Counter choice | Evidence |
|---|---|---|---|
| steps-1-3-validation-20261224-t1-b-accumulated-r1 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-accumulated-r1/manifest.json) |
| steps-1-3-validation-20261224-t1-a-lean-r1 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-lean-r1/manifest.json) |
| steps-1-3-validation-20261224-t1-a-accumulated-r1 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-accumulated-r1/manifest.json) |
| steps-1-3-validation-20261224-t1-b-lean-r1 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-lean-r1/manifest.json) |
| steps-1-3-validation-20261224-t1-b-none-r1 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-none-r1/manifest.json) |
| steps-1-3-validation-20261224-t1-a-none-r1 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-none-r1/manifest.json) |
| steps-1-3-validation-20261224-t2-b-none-r1 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-none-r1/manifest.json) |
| steps-1-3-validation-20261224-t2-b-lean-r1 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-lean-r1/manifest.json) |
| steps-1-3-validation-20261224-t2-b-accumulated-r1 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-accumulated-r1/manifest.json) |
| steps-1-3-validation-20261224-t2-a-lean-r1 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-lean-r1/manifest.json) |
| steps-1-3-validation-20261224-t2-a-accumulated-r1 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-accumulated-r1/manifest.json) |
| steps-1-3-validation-20261224-t2-a-none-r1 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-none-r1/manifest.json) |
| steps-1-3-validation-20261224-t1-b-lean-r2 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-lean-r2/manifest.json) |
| steps-1-3-validation-20261224-t1-b-none-r2 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-none-r2/manifest.json) |
| steps-1-3-validation-20261224-t1-a-accumulated-r2 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-accumulated-r2/manifest.json) |
| steps-1-3-validation-20261224-t1-b-accumulated-r2 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-accumulated-r2/manifest.json) |
| steps-1-3-validation-20261224-t1-a-none-r2 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-none-r2/manifest.json) |
| steps-1-3-validation-20261224-t1-a-lean-r2 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-lean-r2/manifest.json) |
| steps-1-3-validation-20261224-t2-b-none-r2 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-none-r2/manifest.json) |
| steps-1-3-validation-20261224-t2-a-none-r2 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-none-r2/manifest.json) |
| steps-1-3-validation-20261224-t2-b-accumulated-r2 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-accumulated-r2/manifest.json) |
| steps-1-3-validation-20261224-t2-a-lean-r2 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-lean-r2/manifest.json) |
| steps-1-3-validation-20261224-t2-b-lean-r2 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-lean-r2/manifest.json) |
| steps-1-3-validation-20261224-t2-a-accumulated-r2 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-accumulated-r2/manifest.json) |
| steps-1-3-validation-20261224-t1-a-accumulated-r3 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-accumulated-r3/manifest.json) |
| steps-1-3-validation-20261224-t1-a-none-r3 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-none-r3/manifest.json) |
| steps-1-3-validation-20261224-t1-b-lean-r3 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-lean-r3/manifest.json) |
| steps-1-3-validation-20261224-t1-b-none-r3 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-none-r3/manifest.json) |
| steps-1-3-validation-20261224-t1-a-lean-r3 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-a-lean-r3/manifest.json) |
| steps-1-3-validation-20261224-t1-b-accumulated-r3 | completed | inline / no_counter | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t1-b-accumulated-r3/manifest.json) |
| steps-1-3-validation-20261224-t2-b-lean-r3 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-lean-r3/manifest.json) |
| steps-1-3-validation-20261224-t2-a-none-r3 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-none-r3/manifest.json) |
| steps-1-3-validation-20261224-t2-a-accumulated-r3 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-accumulated-r3/manifest.json) |
| steps-1-3-validation-20261224-t2-b-none-r3 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-none-r3/manifest.json) |
| steps-1-3-validation-20261224-t2-a-lean-r3 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-a-lean-r3/manifest.json) |
| steps-1-3-validation-20261224-t2-b-accumulated-r3 | completed | helper / not applicable | [manifest](../ledger/validation/steps-1-3-validation-20261224/raw/steps-1-3-validation-20261224-t2-b-accumulated-r3/manifest.json) |

Static implementation choices require review. Missing telemetry is not zero.
See per-run manifests, scores, and rule observations before interpreting a summary.
No statistical significance or equivalence is inferred from this small experiment.
