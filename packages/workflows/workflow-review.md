---
name: workflow-review
description: Stage 5 Code Review Workflow - Conduct 5-axis review of git diff against plan and test report via Channel A Gemini.app Desktop (HYBRID_60_DESKTOP / TRIPLE_CHANNEL desktop-ask, $0.00 API spend), Channel C OpenCode Tier-1 (HYBRID_OPENCODE / TRIPLE_CHANNEL), or Channel B Gemini 4 Neon fallback, producing docs/reviews/review_signoff.md
---

# Stage 5: Multi-Axis Code Review Workflow

## 1. Objective & Persona
- **Persona**: `code-reviewer` *(strong persona eligible for OpenCode Tier-1 when non-security)*
- **Triple-Channel Model & Dispatch Routing** (governed by Turn-1 `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .`, which selects `TRIPLE_CHANNEL`, `HYBRID_60_DESKTOP`, `HYBRID_OPENCODE`, or `API_ONLY_100`):
  - **Non-Security 5-Axis Reviews when `desktop_ready == true` (`HYBRID_60_DESKTOP` or `TRIPLE_CHANNEL`)**:
    🖥️ **Channel A — `gemini-desktop-app`** (`$0.00` AGY API spend, `0` focus switches, `mode="task"`, `allow_edits=False` — omit `--allow-edits`).
    **HARD INVARIANT**: Do **NOT** dispatch non-security `code-reviewer` to an AGY `pro`/`inherit` `invoke_subagent` when `desktop_ready == true`! Dispatch via `run_command` (`WaitMsBeforeAsync: 500`):
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
      --task "REVIEW-{FEATURE}" \
      --agent code-reviewer \
      --workspace . \
      --output "docs/reports/desktop_worker/REVIEW-{FEATURE}.md" \
      --prompt "Conduct a 5-axis review (Correctness, Architecture, Maintainability, Performance, Error Handling) of changes for {FEATURE} against docs/plans/{feature_id}.plan.md and docs/reports/test_report.json. Return APPROVED or REQUEST_CHANGES with exact file/line findings. Read-only inspection only."
    ```
  - **Non-Security Reviews when `desktop_ready == false` and `opencode_ready == true` (`HYBRID_OPENCODE`, or as Channel C peer in `TRIPLE_CHANNEL`)**:
    ⚙️ **Channel C — OpenCode Tier-1 (`opencode-go/glm-5.4` -> `glm-5.3` -> `qwen4-max` -> `kimi-k3.1-pro` -> `qwen3.8-max` -> `grok-4.7`)**, `reasoning_effort: high` (`max`/`xhigh` for `quality_first`). Strong `code-reviewer` is eligible for Tier-1/Tier-2 OpenCode when non-security. Target API-fleet share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, 4-worker parallel pool (`ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`), dynamic `opencode models` discovery, quota/peak auto-rotation, and 1-shot failover. Dispatch with `--task --agent --sync`:
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
      --task "REVIEW-{FEATURE}" \
      --agent code-reviewer \
      --model opencode-go/glm-5.4 \
      --reasoning-effort high \
      --workspace . \
      --sync \
      --prompt "Conduct a 5-axis review of changes for {FEATURE} against docs/plans/{feature_id}.plan.md and docs/reports/test_report.json. Return APPROVED or REQUEST_CHANGES. Read-only inspection only."
    ```
  - **Non-Security Reviews when `desktop_ready == false` and `opencode_ready == false` (`API_ONLY_100`)** or OpenCode share/quota spillover:
    ⚡✦ **Channel B — Gemini 4 Neon** (`invoke_subagent(Model="pro")` or `"inherit"`, `--model gemini-4-neon`, `reasoning_effort: high` or `xhigh` in `quality_first`).
    *(In `speed_first` mode for medium PRs, dispatch to ⚡ **Gemini 4 Hydrogen** via `invoke_subagent(Model="inherit")` with `effort: xhigh` or Channel C Tier-4/Tier-3 peer when OpenCode ready.)*
  - **Security-Sensitive Subsystems (`has_security_impact`, auth/crypto/OWASP/CVE/migration scope)**:
    ✦ **Channel B — Gemini 4 Carbon** (`invoke_subagent(Model="pro")`, `--model gemini-4-carbon`, `reasoning_effort: high`). **Rule 1 Carbon Security Lock**: security-critical diffs NEVER offload to Desktop or OpenCode. **Rule 2**: `retry_count >= 1` stays on AGY API Circuit Breaker.
- **Primary Skill**: `code-review-and-quality` *(+ `gemini-desktop-worker` when Channel A Desktop is active; + `opencode-worker` when Channel C is active)*

---

## 2. Input Contract
- **Prerequisite**: Stage 4 Automated Tests must be completed and passing (100% green).
- **Inputs Required**:
  1. Git Diff of changed files (`git diff origin/main...HEAD` or working tree diff).
  2. Architecture & Task Plan: `docs/plans/{feature_id}.plan.md`.
  3. Test verification report: `docs/reports/test_report.json`.

---

## 3. Execution Steps
1. **Emit Start Telemetry**:
   ```bash
   # Use --model gemini-desktop-app for Channel A, opencode-go/glm-5.4 for Channel C Tier-1, or gemini-4-neon in API_ONLY_100
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "REVIEW-{FEATURE}" \
     --agent "code-reviewer" \
     --model "gemini-desktop-app" \
     --complexity "high" \
     --status "running" \
     --progress 20 \
     --scope "Git Diff & Quality Inspection" \
     --notes "Analyzing diff against 5 review axes"
   ```
2. **5-Axis Review Inspection**:
   - **Correctness**: Does the code implement all requirements without regressions?
   - **Architecture**: Does it adhere to boundary contracts and avoid leaking abstractions?
   - **Maintainability & Simplicity**: Is code clean, minimal, and devoid of dead code or overly clever hacks?
   - **Performance**: Are there N+1 query leaks, blocking calls, or unindexed lookups?
   - **Error Handling**: Are edge cases gracefully captured and logged?
3. **Verdict Determination**:
   - If issues found: issue actionable change requests (`status: REQUEST_CHANGES`).
   - If clean: issue formal approval (`status: APPROVED`).
4. **Artifact Generation**: Produce `docs/reviews/review_signoff.md`.
5. **Emit Completion Telemetry**:
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "REVIEW-{FEATURE}" \
     --agent "code-reviewer" \
     --model "gemini-desktop-app" \
     --status "completed" \
     --progress 100 \
     --scope "docs/reviews/review_signoff.md" \
     --notes "Review completed with sign-off status: APPROVED"
   ```

---

## 4. Output Contract (Artifact Schema)
Save to: `docs/reviews/review_signoff.md`

```markdown
# Code Review Sign-Off: {Feature Name}

- **Reviewer**: `code-reviewer`
- **Model Engine**: `gemini-desktop-app` (or `opencode-go/glm-5.4` in `HYBRID_OPENCODE`, `gemini-4-neon` in `API_ONLY_100`)
- **Verdict**: `APPROVED` | `REQUEST_CHANGES`

## 5-Axis Assessment
1. **Correctness**: ...
2. **Architecture**: ...
3. **Maintainability**: ...
4. **Performance**: ...
5. **Error Handling**: ...

## Sign-Off Signature
- **Sign-Off Hash**: `{GIT_HEAD_SHA}`
- **Ready for Security Audit**: `YES`
```

> **Handoff**: The approved sign-off `docs/reviews/review_signoff.md` is passed as input to **Stage 6 (`workflow-security`)** on Channel B **Gemini 4 Carbon** (`invoke_subagent(Model="pro")`).
