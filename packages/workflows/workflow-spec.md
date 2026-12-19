---
name: workflow-spec
description: Stage 1 Spec Workflow - Triple-Channel requirements analysis producing docs/specs/{feature_id}.spec.md via Channel A Gemini.app Desktop (HYBRID_60_DESKTOP / TRIPLE_CHANNEL, desktop-ask, $0.00 API spend), Channel C OpenCode Tier-1 (HYBRID_OPENCODE / TRIPLE_CHANNEL), Channel B Gemini 4 Neon fallback, or Gemini 4 Carbon (Rule 1 security/critical)
---

# Stage 1: Specification Engineering Workflow

## 1. Objective & Persona
- **Persona**: `spec-engineer` *(strong persona eligible for OpenCode Tier-1 when non-security)*
- **Triple-Channel Model & Dispatch Routing** (governed by Turn-1 `python3 ~/.gemini/tools/orchestrator/client.py preflight --workspace .`, which outputs `TRIPLE_CHANNEL`, `HYBRID_60_DESKTOP`, `HYBRID_OPENCODE`, or `API_ONLY_100`):
  - **Non-Security / Standard Specs when `desktop_ready == true` (`HYBRID_60_DESKTOP` or `TRIPLE_CHANNEL`)**:
    🖥️ **Channel A — `gemini-desktop-app`** (`$0.00` AGY API spend, `0` focus switches, `mode="task"`, `allow_edits=False` — omit `--allow-edits`).
    **HARD INVARIANT**: Do **NOT** dispatch non-security `spec-engineer` to an AGY `pro`/`inherit` `invoke_subagent` when `desktop_ready == true`! Dispatch via `run_command` (`WaitMsBeforeAsync: 500`):
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py desktop-ask \
      --task "SPEC-{FEATURE}" \
      --agent spec-engineer \
      --workspace . \
      --output "docs/reports/desktop_worker/SPEC-{FEATURE}.md" \
      --prompt "Analyze requirements and codebase for {FEATURE}. Produce a complete specification (Background, Formal Invariants, Gherkin Acceptance Criteria, Edge-Case Matrix) to save as docs/specs/{feature_id}.spec.md. Read-only analysis only."
    ```
  - **Non-Security / Standard Specs when `desktop_ready == false` and `opencode_ready == true` (`HYBRID_OPENCODE`, or as Channel C peer in `TRIPLE_CHANNEL`)**:
    ⚙️ **Channel C — OpenCode Tier-1 (`opencode-go/glm-5.4` -> `glm-5.3` -> `qwen4-max` -> `kimi-k3.1-pro` -> `qwen3.8-max` -> `grok-4.7`)**, `reasoning_effort: high` (`max`/`xhigh` for `quality_first`). Strong `spec-engineer` is eligible for Tier-1/Tier-2 OpenCode when non-security. Target API-fleet share `ORCHESTRATOR_OPENCODE_SHARE=0.45`, with 4-worker parallel pool (`ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`), dynamic `opencode models` discovery, quota/peak auto-rotation, and 1-shot failover:
    ```bash
    python3 ~/.gemini/tools/orchestrator/client.py opencode-dispatch \
      --task "SPEC-{FEATURE}" \
      --agent spec-engineer \
      --model opencode-go/glm-5.4 \
      --reasoning-effort high \
      --workspace . \
      --sync \
      --prompt "Read docs/specs context and produce docs/specs/{feature_id}.spec.md with Gherkin acceptance criteria. Read-only analysis only."
    ```
  - **Non-Security / Standard Specs when `desktop_ready == false` and `opencode_ready == false` (`API_ONLY_100`)** or OpenCode share/quota spillover:
    ⚡✦ **Channel B — Gemini 4 Neon** (`invoke_subagent(Model="pro")` or `"inherit"`, `--model gemini-4-neon`, `reasoning_effort: high`), delivering ~32% lower cost/task and ~2x throughput vs Carbon.
  - **Security / Critical Security Specs (`has_security_impact=True`, auth/crypto/OWASP/CVE/migration scope, or `security-auditor`)**:
    ✦ **Channel B — Gemini 4 Carbon** (`invoke_subagent(Model="pro")`, `--model gemini-4-carbon`, `reasoning_effort: high`).
    *Rule 1 Guardrail: Security-impacting specs NEVER offload to Desktop or OpenCode and NEVER downgrade. Tasks with `retry_count >= 1` follow Rule 2 Circuit Breaker exclusively on AGY API.*
- **Primary Skill**: `spec-driven-development` *(+ `gemini-desktop-worker` when Channel A Desktop is active; + `opencode-worker` when Channel C is active)*

---

## 2. Input Contract
- **Source**: User request, bug description, or feature brief.
- **Context Provided**:
  * Functional goals and business constraints.
  * Codebase pointers gathered via token-efficient `gemini-4-helium` scouts (`invoke_subagent(Model="inherit")`) or Channel C OpenCode Go CLI (`client.py opencode-dispatch --model opencode-go/hy4-flash --task <ID> --agent scout --workspace . --sync`) under the **Scout-Then-Architect** pattern (or mounted directly in `Gemini.app` Task mode via `--workspace .`).

---

## 3. Execution Steps
1. **Emit Start Telemetry**:
   ```bash
   # Use --model gemini-desktop-app for Channel A, opencode-go/glm-5.4 for Channel C Tier-1, gemini-4-neon for API_ONLY_100, or gemini-4-carbon for security/critical
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "SPEC-{FEATURE}" \
     --agent "spec-engineer" \
     --model "gemini-desktop-app" \
     --complexity "high" \
     --status "running" \
     --progress 20 \
     --scope "Requirements & Edge-Case Discovery" \
     --notes "Dispatched to Channel A Gemini.app Desktop ($0.00 API spend)"
   ```
2. **Ambiguity Resolution & Deep Reasoning**:
   - Identify implicit assumptions, non-functional requirements (latency, security, concurrency), and edge cases.
   - Formulate formal verification invariants and Gherkin acceptance scenarios.
3. **Artifact Generation**: Produce `docs/specs/{feature_id}.spec.md` following the standard schema below (from Channel A `docs/reports/desktop_worker/SPEC-{FEATURE}.md`, Channel C `docs/reports/opencode_worker/{job_id}.md`, or Channel B subagent).
4. **Emit Completion Telemetry**:
   ```bash
   python3 ~/.gemini/tools/orchestrator/client.py update \
     --task "SPEC-{FEATURE}" \
     --agent "spec-engineer" \
     --model "gemini-desktop-app" \
     --status "completed" \
     --progress 100 \
     --scope "docs/specs/{feature_id}.spec.md" \
     --notes "Spec complete with acceptance criteria, edge cases, and verification invariants"
   ```

---

## 4. Output Contract (Artifact Schema)
Save to: `docs/specs/{feature_id}.spec.md`

```markdown
# Feature Specification: {Feature Name}

## 1. Background & Business Value
- **Problem Statement**: ...
- **Target Persona**: ...

## 2. Formal Verification Invariants
- **Invariant 1**: ...
- **Invariant 2**: ...

## 3. User Stories & Acceptance Criteria (Gherkin format)
```gherkin
Feature: Feature Name
  Scenario: Happy path execution
    Given ...
    When ...
    Then ...
```

## 4. Edge-Case Matrix
| Scenario | Boundary Condition | Expected Behavior |
|---|---|---|
| ... | ... | ... |
```

> **Handoff**: The completed spec `docs/specs/{feature_id}.spec.md` is passed directly as a pointer to **Stage 2 (`workflow-plan`)**.
