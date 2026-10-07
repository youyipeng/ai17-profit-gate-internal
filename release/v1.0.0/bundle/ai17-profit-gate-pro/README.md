# Automation Deal Profit Gate — Pro v1.0.0

Install this folder in your agent's skill directory, or open SKILL.md and use it with an agent that can run Python and inspect current evidence. Keep paid files private. Python 3.9+ is required; scripts use the standard library only. Your AI agent and model/API usage are separate. No account keys or external integration are bundled.

Run `python scripts/report.py examples/complete-input.json` for the complete synthetic case, and `python scripts/report.py examples/incomplete-input.json` for a brief with missing evidence. Run from this folder. The first case demonstrates deterministic PASS and exact math; the second yields REVIEW and withholds a quote. These examples do not predict real client outcomes.

The scripts accept structured input; your agent follows references/workflow.md to normalize free text, research evidence and compose the full report. Existing evidence collection tools are required for automated research. No model provider is mandatory. See references/input.md, BENCHMARK.md, LICENSE.txt and SUPPORT.md.
