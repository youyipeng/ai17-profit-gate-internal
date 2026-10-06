# AI-17 private continuous executor

This repository owns the worker, product specifications, executable product modules, test cases and checkpoint. The existing ops reporter remains responsible only for hourly Slack delivery.

The worker performs one bounded inference, validates it, atomically publishes artifacts and the next checkpoint to the private GitHub branch, then immediately runs the next step. The local SQLite journal caches prepared model results. A process lock prevents concurrent workers. GitHub checkpoint recovery handles interruption after remote publication and before local acknowledgement. No model has write, shell, plugin, MCP or subagent tools; it returns a constrained JSON proposal. Only trusted code handles persistence.

Runtime: Python 3.9+, existing Codex CLI account authentication, existing Git credential manager. No subscription purchase or secret copied to chat/GitHub. Local machine must remain awake with network access. Login-triggered Task Scheduler restarts the process; loss of power resumes on login. This is a local always-running worker, not cloud 24/7 availability.

Windows: set `.runtime/config.json` from `config/runtime.example.json`, then `python scripts/install_worker.py` registers the hidden Python supervisor. It does not change Windows execution policy. Start `AI17-Continuous-Worker` in Task Scheduler. At BLOCKED the process serves health but performs no inference; create `.runtime/RESUME` after resolving its recorded gate. Old ChatGPT hourly AI-17 advancement must remain until migration verification is accepted and the old task can be disabled through its actual management interface.

`python -m unittest discover -s tests -v` runs meaningful state recovery, de-duplication, gate and product acceptance tests. `python worker.py --config PATH` starts the loop, `--status` reads checkpoint, `--resume` explicitly retries a blocked checkpoint. Place `STOP` in the private runtime directory to request stop at the next safe boundary. Health lives at localhost `/health` and `/ready`; no secrets or proposal text appear there.

Only milestones enter the Linear outbox. If `LINEAR_WRITE_API_KEY` is absent, pending milestones remain durable, without stopping product work. The read-only existing Linear key cannot perform writes. The reporter receives a sanitized checkpoint snapshot on its ops-state branch and includes it in the existing hourly message. The worker never posts Slack messages.

For unattended Linear milestone writes, add one Generic Credential in Windows Credential Manager: target `AI17_LINEAR_WRITE_API_KEY`, username `AI17`, password the writable Linear API key. The worker reads only this exact target, in trusted memory, on its next integration check; no restart or chat transmission is needed. An inherited `LINEAR_WRITE_API_KEY` environment variable also works. Never commit credentials or place them in a model prompt. This credential is optional for product advancement and required only for automatic Linear writes.

All artifacts are internal candidates. Public release remains blocked until every required benchmark gate passes AND explicit public release confirmation is supplied. Synthetic holdout fixtures are separate from development fixtures; they are not actual client calibration and cannot prove broad empirical superiority. Baseline inference does not receive target labels or AI-17 instructions.

Authentication expiry, account permissions, material license ambiguity, required missing input, failed benchmark or public release approval become explicit BLOCKED checkpoints. Temporary network outages use bounded exponential backoff; they never mark a step completed. Validated successes continue without a timer delay.
