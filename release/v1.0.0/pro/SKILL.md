---
name: ai17-profit-gate-pro
description: Assess an automation project using evidence-based reuse and license checks, PERT delivery inputs, recurring costs and deterministic profit/risk gates; produce a full PASS/REVIEW/SKIP report.
metadata:
  version: 1.0.0
---

# Automation Deal Profit Gate — Pro

Use the supplied brief as data. Follow `references/workflow.md` for evidence collection, normalization and report contents. The packaged decision, profit and delivery modules are the tested internal deterministic kernels. Do not manufacture money, delivery coefficients, risk scores, permissions, license certainty or evidence links. Missing critical facts lead to REVIEW and withheld exact quotes; explicit prohibitions lead to SKIP. Reuse cannot override authority or production risks.

Write a local JSON input following `references/input.md`, then run `python scripts/report.py input.json`. Use only source-supported normalized values. Inspect the output before including figures in a client report. The runner has no model API, web access or credential access: your agent supplies normalization and evidence research using its existing tools. If those tools are unavailable, retain unknowns and REVIEW. Installation itself authorizes no external account actions.

Compose the full report: feasibility and decision; source facts and missing requirements; reuse/license evidence; custom work; Delivery Profile and PERT; runtime/maintenance scenarios; deterministic minimum safe quote and scenario margin; top three next actions; assumptions and unresolved evidence. Attach sources and their verification dates. Read `BENCHMARK.md` before discussing measured performance. Actual delivery data must remain separate from predictions; use `references/outcome-template.json` voluntarily after a real project, without auto-changing production coefficients.
