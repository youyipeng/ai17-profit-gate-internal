# Real public holdout v1 results

Benchmark Gate PASS. Public release remains BLOCKED.

20 original public client implementation briefs; 10 retired primary diagnostics and 10 fresh final validation cases. Sources and original labels are retained. Only the retired primary informed the generic intake repair; reserve was not used for tuning or calibration. No hidden or difficult case was deleted.

Labels were authored and evidence-reviewed by two isolated model calls using original text and 13 official documents, then frozen before predictions. No product/baseline output or source was supplied to labelers. This is evidence-grounded same-provider model assistance, not independent human/external validation or a claim about foundation-model pretraining. The orchestrator manages custody; predictor payloads contain client fields only.

| Final reserve metric | Bare baseline | AI-17 v2 |
|---|---:|---:|
| Gate risk misses | 2/10 | 0/10 |
| Detailed risk omissions | 54/83 | 1/83 |
| Critical-risk recall | 29/82 | 81/82 |
| Maintenance/runtime omissions | 17/20 | 0/20 |
| Unjustified exact quotes | 0/10 | 0/10 |
| Decision correctness | 7/10 | 10/10 |

Strict superiority under the unchanged Gate: True. Gold labels and thresholds unchanged.

Baseline math: 73/96 valid correct responses across three one-shot inferences; 18 format failures and 5 arithmetic/validation failures; 21 inconsistent vectors. AI-17 math: 288/288, zero oracle failures or inconsistent outputs. The model was not claimed to execute in Python Decimal contexts. Development: 39/39; unit/recovery/security tests: 30 passed.

Primary v1 is preserved separately: Gate misses baseline 3/10 versus AI-17 0/10; detailed omissions 58/85 versus 17/85. It was retired before the general lifecycle repair. Final v2 measurements are not pooled with v1 for the release Gate.

Readable evidence: `sources_manifest.json`, `evidence_manifest.json`, `gold/labels-v1.json`, `gold/freeze.json`, `freeze-v1.json`, `freeze-v2.json`, `novelty_audit.json`, `case_usage_log.json`, `receipts/`, `results/baseline/`, `results/ai17/`, and `results/scorer/`. Frozen source HTML/docs are compressed losslessly; manifest hashes refer to decompressed snapshots.

Reproduction: fixed original core and comparison artifacts are available. Exact model inferences are one-shot and cached; never adaptively resample an already scored cohort. The trusted `scripts/real_holdout.py` supports individual stages and refuses to overwrite results. Runtime configuration is supplied separately via `AI17_RUNTIME_CONFIG`; no credentials are committed. Recompute core vectors and deterministic aggregations; a new model evaluation requires a new frozen cohort.
