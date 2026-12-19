# Hướng Dẫn Chuỗi Workflow Liên Hoàn (Chained Multi-Agent Pipeline)

Tài liệu chi tiết về cơ chế bàn giao Input/Output, hệ thống định tuyến mô hình đa kênh (**AGY Periodic Table + OpenCode Go CLI + Desktop Peer**), cơ chế Fast-Retry Circuit Breaker, hàng đợi sẵn sàng DAG tự động, và nghiệm thu kiểm toán giữa các agent trong đội ngũ phát triển.

---

## 1. Nguyên Lý Thiết Kế Cốt Lõi

Thay vì nạp toàn bộ lịch sử chat hàng nghìn dòng vào từng subagent (gây loãng ngữ cảnh, hallucination và lãng phí token), hệ thống áp dụng 5 nguyên lý bất biến:
1. **Pointers Over Copies:** Agent trước tạo ra một tập tin kết quả (Artifact). Agent sau chỉ được cấp đường dẫn URI con trỏ tới tập tin đó (`file:///...`).
2. **Hợp Đồng Dữ Liệu Nghiêm Ngặt:** Mỗi giai đoạn có cấu trúc thư mục quy chuẩn (`docs/specs`, `docs/plans`, `docs/reports`, `docs/reviews`, `docs/security`).
3. **Định Tuyến Model Bảng Tuần Hoàn Tối Ưu SWE (Gemini 4 Neon Fleet Routing):**
   - ✦ **Tier 1: Gemini 4 Carbon** (`gemini-4-carbon`, `reasoning_effort: high`): Khóa chặt cho Stage 6 (Kiểm toán bảo mật chuyên sâu OWASP/Auth/Crypto/CVE/Migration), các Spec có `has_security_impact=True` / `complexity="critical"`, và Circuit Breaker Stage 3 (`retry_count >= 3`). Giá: $2.00 / $10.00 / $0.50 *(tăng lên $4/$20 từ 01/12/2026)*.
   - ⚡✦ **Tier 1.5 / 2: Gemini 4 Neon** (`gemini-4-neon` / `gemini-pro-orchestrator-neon`, `reasoning_effort: low/medium/high/xhigh` - MỚI): Nguyên tố #10 — Coding Agent Index #1 (`58.64`), Intelligence `61`, tốc độ `~105 tok/s` (gấp 2x Carbon). Đảm nhận `orchestrator`, Stage 2 (`task-planner`), Stage 5 (`code-reviewer`), Stage 1 phi bảo mật (`spec-engineer`), `debugger`, `performance-auditor`, `builder` đa file (`>= 4` files), và Circuit Breaker Stage 2 (`retry_count == 2`) với chi phí/tác vụ thấp hơn ~32% so với Carbon. Giá: **$3.00 / $15.00 / $0.15** (tiết kiệm 95% cache). *(Lưu ý: `gemini-4-argon` đã nghỉ hưu và được ánh xạ alias sang `gemini-4-neon` để tương thích DB lịch sử).*
   - ⚡ **Tier 3: Gemini 4 Helium** (`gemini-4-helium`, `reasoning_effort: low/medium/high/xhigh`, Token-Saving High-Efficiency Workhorse): Đôi tay tiết kiệm token (**`>40%` ít output token hơn**) ghép đôi cùng `Orchestrator (Neon)` cho Stage 3 (`builder <= 3` files), Stage 4 (`test-engineer`), và `scout`. Giá: $1.50 / $7.50 / $0.075 (tiết kiệm 95% cache). *(Lưu ý: legacy `gemini-4-hydrogen` được ánh xạ alias sang `gemini-4-helium`).*
   - ⚙️ **Channel C: OpenCode Go CLI (`opencode_worker.py`, 18 model `opencode-go/*` tuyển chọn trên 4 tầng sức mạnh + tự động khám phá động qua `opencode models`)**:
     - **Hybrid 45% mặc định** (`ORCHESTRATOR_OPENCODE_SHARE=0.45`) chia việc SWE phi bảo mật song song giữa OpenCode CLI (~45%) và AGY API (~55%), hoặc tới 100% eligible dưới `opencode_first`/`opencode_only`/`offload_heavy_to_opencode`.
     - **Pool 4 worker song song** (`ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`, clamp `1..8`): cả `OpenCodeWorkerManager` và `StateStore` chạy tối đa 4 tiến trình `opencode run` đồng thời (`opencode-worker-0..3`) trên các phạm vi file tách biệt tuyệt đối; có `BoundedSemaphore` + `_active_jobs` + cancel `Event` riêng từng job; `allocate_dag_models` đánh dấu OpenCode `concurrency_safe=True` (`SAFE (pool 4)`). Hủy 1 job chỉ dừng subprocess của job đó.
     - **4 tầng 18 model + discovery**: Tier-1 Frontier (`glm-5.4`, `glm-5.3`, `kimi-k3.1-pro`, `qwen4-max`, `qwen3.8-max`, `grok-4.7`) cho persona mạnh (`spec-engineer`, `task-planner`, `code-reviewer`, `orchestrator`) và critical phi bảo mật; Tier-2 Reasoning (`deepseek-v4-pro`, `minimax-m4`, `mimo-v2.6-pro`) cho `debugger`/`performance-auditor`; Tier-3 SWE (`deepseek-v4.1-flash`, `deepseek-v4.1-flash-fast`, `gpt-5.6-luna`, `minimax-m3.1-flash`, `qwen3.8-flash`) cho builder; Tier-4 Efficient/Bulk (`gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `hy4-flash`) cho docs/micro/test/scout. `discover_opencode_models()` gọi `opencode models` (TTL cache `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL=60`) và làm giàu metadata từ `~/.cache/opencode/models.json`; chuẩn hóa tên an toàn va chạm (`gemini-4-argon` -> `gemini-4-neon` nhưng `opencode-go/gemini-4-argon` giữ nguyên khi được discover); model không có variant (vd. `opencode-go/mimo-v2.6-pro`) bỏ hậu tố `#variant`.
     - **Quota/Peak Auto-Rotation + 1-Shot Failover**: Router đối chiếu chi tiêu tháng UTC trong SQLite `opencode_jobs` với hạn mức `ORCHESTRATOR_OPENCODE_PLAN` (`go`/`go-plus`/`go-teams`), tự xoay sang peer trong tầng khi đạt `>= 90%` (`ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD=0.90`) hoặc khi model DeepSeek vào khung giờ UTC Mon–Fri `01:00–04:00`/`06:00–10:00` có hệ số `2x` (ghi `rotated_from`, `rotation_reason`, `candidate_chain`, `monthly_utilization`). Khi mọi peer đạt 100%, task tràn về AGY API (`opencode_spillover_reason="allowance_exhausted"`). Worker tự failover đúng **1 lần** khi lỗi tạm thời (`timed_out`, 429/rate-limit/quota, 5xx/overloaded, network reset) sang peer kế tiếp (`attempt_count=2`, `failover_from_model`, `failover_reason`); tuyệt đối không failover với `rejected_secrets`, `cancelled`, lỗi auth/permission, và không bao giờ phá Rule 1.
     - **Đồng bộ SQLite không trùng đếm**: `opencode_jobs` có thêm cột `attempt_count`, `failover_from_model`, `failover_reason`, `synced_to_task` + index `idx_opencode_jobs_model_created`; job có `task_id` khớp bảng `tasks` sẽ đồng bộ trạng thái `running -> completed/failed/cancelled`, token, artifact pointer và đặt `synced_to_task=1`; metrics/analytics chỉ cộng `tasks` + các `opencode_jobs` chưa sync (`synced_to_task=0`).
     - **4 execution mode** từ `preflight`: `TRIPLE_CHANNEL` (Desktop + OpenCode + AGY), `HYBRID_60_DESKTOP` (Desktop + AGY), `HYBRID_OPENCODE` (OpenCode ~45% + AGY ~55%), `API_ONLY_100` (AGY 100%). `budget_mode="api_only"` ép `API_ONLY_100`; `--no-opencode` tắt Channel C; `preflight` vẫn probe OpenCode cục bộ khi server `:8484` chưa chạy.
     - **Rule 1 & Rule 2 giữ nguyên**: `security-auditor`, `has_security_impact=True`, phạm vi auth/crypto/OWASP/CVE/migration, `debugger(critical)` luôn khóa cứng vào AGY `gemini-4-carbon` (`high`) và không bao giờ rời sang OpenCode/Desktop; mọi task `retry_count >= 1` giữ Circuit Breaker 3 tầng trên AGY API.
   - ⚡ **Tier 4: Micro / Bulk Fallback** (`gemini-4-helium`, `low`, tiết kiệm `>40%` output token): Docs, `code-simplifier`, `observability` và micro-task khi OpenCode Go CLI vắng mặt hoặc chạm hạn mức.
   - 🖥️ **Mô Hình Ngang Hàng Có Điều Kiện 60% (`gemini-desktop-app` — MỚI)**: Cầu nối Gemini Desktop App cục bộ (`macos_ax` / `windows_uia` / `linux_pwa` / `mock`) điều phối qua **Cổng Kiểm Tra Tiền Khởi Động (`desktop-doctor` / `GET /api/desktop/status`)**:
     - **Khi Gemini Desktop App ĐÃ cài đặt & sẵn sàng (`ready == true` trên macOS hoặc Windows)**: `gemini-desktop-app` hoạt động như **mô hình ngang hàng hạng nhất** (`mode="task"`, `background=True`, `allow_edits=True/False`, `0` lần chuyển focus, `$0.00` chi phí token API AGY) được ưu tiên cho **~60% tổng khối lượng SWE** (`ORCHESTRATOR_DESKTOP_SHARE=0.60`): các giai đoạn nặng tuần tự (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, `doc-generator`) + **tối đa 1 builder nặng cho mỗi `parallel_group`** (đảm bảo khóa FIFO một cửa sổ của `Gemini.app` KHÔNG BAO GIỜ chặn Fan-Out song song!). Phần **~40% còn lại** chạy đồng thời trên AGY API (`gemini-4-helium` với `>40%` ít output token hơn cho các builder/tester/scout song song còn lại, `gemini-4-neon` tiếp nhận tràn tải khi hàng đợi Desktop bận, và `gemini-4-carbon` `high` khóa chặt Rule 1 Security Audits).
     - **Khi Gemini Desktop App CHƯA cài đặt hoặc CHƯA sẵn sàng (`ready == false`, ví dụ thiếu app hoặc màn hình đang khóa)** — hoặc truyền `--no-desktop` / `--api-only`: Tự động chuyển về **100% đội hình API/OpenCode (`Gemini 4 Neon` + `Gemini 4 Helium` + `Gemini 4 Carbon` + OpenCode Go CLI)**!
     - Mặc định chạy **Thực Thi Nền Im Lặng (`--background`, `background=True`) — 0 lần nhảy app (`0` focus switches)**: trên macOS mở/duy trì `OmnichatWindow` với `AXHidden=True` qua `AXMenuBar -> File -> Open App` (`0` `AXFrontmost`), dùng daemon-thread `AXPress` chọn `Folders` (`0` `CGEvent`), ghi trực tiếp `AXValue` + bấm gửi `AXPress` (`0` gõ phím, `0` chạm clipboard), theo dõi thụ động `OmnichatWindow` & `~/Library/Caches/com.google.GeminiMacOS/Logs/diagnostic*.log` (`removeStreamingConversation()` / `agentModeTask: ended` + debounce chống nhảy khi chuyển tool turn), và trích xuất nguyên văn `AXStaticText.AXDescription`; trên Windows dùng thuần `.NET UIAutomation` (`ValuePattern` + `InvokePattern` + `TextPattern`) với `-WindowStyle Minimized` (`0` `SetForegroundWindow`, `0` `SendKeys`, `0` `Clipboard`). Mặc định dùng **`Task` mode (`--mode task`)** gắn trực tiếp thư mục dự án (`--workspace <path>`, mặc định `os.getcwd()`) qua `Folders` (`ConnectedFolderNSMenu`) để đọc/xử lý file theo đường dẫn tương đối (`allow_edits=False` cho phân tích chỉ đọc, `allow_edits=True` cho tối đa 1 builder nặng/nhóm; chỉ cần `--allow-foreground` đúng 1 lần khi đăng ký thư mục mới chưa có bookmark qua `NSOpenPanel` `Add new folder…`), hoặc chuyển `--mode chat` cho prompt độc lập. Kiểm toán bảo mật luôn khóa chặt trên `gemini-4-carbon`.
4. **Mô Hình "Fast Hands, Deep Brain" & 3-Stage Fast-Retry Circuit Breaker:**
   - Helium trinh sát và viết code phạm vi gọn (`<= 3` files) với `>40%` ít output token hơn; **Gemini 4 Neon** định hình kiến trúc, spec, review 5 trục và refactor đa file (`>= 4` files); **Gemini 4 Carbon** chốt chặn an ninh mạng tối cao.
   - Cơ chế tự phục hồi 3 tầng: Stage 1 (`retry_count == 1`) Helium tự sửa 1 lượt với mức tư duy tối đa `xhigh`; Stage 2 (`retry_count == 2`) leo thang lên **Gemini 4 Neon** (`high`/`xhigh`); Stage 3 (`retry_count >= 3` hoặc chạm bảo mật) ngắt mạch cứng lên **Gemini 4 Carbon** (`high` effort).
5. **Phân Tách Phạm Vi File Tuyệt Đối (Decoupled File Scope Invariant):** Các worker thực thi song song trong Stage 3 chỉ được phép chỉnh sửa các file thuộc phạm vi được giao, tuyệt đối không ghi đè lên file của worker khác.

---

## 2. Bản Đồ 6 Giai Đoạn (Chained Pipeline Graph)

```mermaid
flowchart TD
    Req([Yêu cầu từ User / PM]) --> S1[Stage 1: workflow-spec\nModel: Gemini 4 Neon / Carbon if sec\nEffort: high]
    S1 -->|docs/specs/feature.spec.md| S2[Stage 2: workflow-plan\nModel: Gemini 4 Neon\nEffort: medium/high]
    
    S2 -->|Task DAG & Boundaries| Ready{DAG Ready-Queue\nGET /api/dag/ready}
    
    Ready -->|Fan-Out BUILD-PARALLEL <=3f| S3A[Stage 3A: Worker Frontend\nModel: Gemini 4 Helium\n>40% fewer output tokens]
    Ready -->|Fan-Out BUILD-PARALLEL <=3f| S3B[Stage 3B: Worker Backend\nModel: Gemini 4 Helium\n>40% fewer output tokens]
    Ready -->|Refactor >=4f| S3C[Stage 3C: Worker Multi-File\nModel: Gemini 4 Neon\n~105 tok/sec]
    
    S3A --> Sync{Barrier Sync\nFan-In}
    S3B --> Sync
    S3C --> Sync
    
    Sync -->|Mã nguồn + Gherkin AC| S4[Stage 4: workflow-test\nModel: Gemini 4 Helium\nEffort: medium/xhigh]
    
    S4 -->|Tests Pass 100%| S5[Stage 5: workflow-review\nModel: Gemini 4 Neon\nEffort: high]
    S4 -.->|Retry == 2 / CB Stage 2| SCB2[Circuit Breaker Stage 2\nModel: Gemini 4 Neon\nEffort: high/xhigh]
    SCB2 -.->|Retry >= 3 / CB Stage 3| SCB3[Circuit Breaker Stage 3\nModel: Gemini 4 Carbon\nEffort: high]
    SCB2 --> Sync
    SCB3 --> Sync

    S5 -->|docs/reviews/review_signoff.md| S6[Stage 6: workflow-security\nModel: Gemini 4 Carbon\nEffort: high]
    S6 -->|docs/security/security_audit.md| Audit[Audit Exporter\nGET /api/audit/export]
    Audit --> Deploy([Release Sẵn sàng Deploy])
```

---

## 3. Danh Sách Thư Mục Artifacts Quy Chuẩn

Mỗi dự án sau khi chạy `./install.sh` sẽ duy trì cấu trúc tài liệu đồng nhất:
```
docs/
├── specs/       # Nơi lưu trữ tài liệu đặc tả (Output Stage 1 - Gemini 4 Neon / Carbon nếu bảo mật)
├── plans/       # Nơi lưu trữ kiến trúc kỹ thuật & Task DAG (Output Stage 2 - Gemini 4 Neon)
├── reports/     # Nơi lưu trữ kết quả kiểm thử tự động JSON (Output Stage 4 - Gemini 4 Helium / OpenCode Channel C)
│   ├── desktop_worker/   # Báo cáo phân tích chỉ đọc từ Gemini Desktop App Worker ({job_id}.md)
│   └── opencode_worker/  # Artifact/transcript đã redact từ OpenCode CLI Worker (`opencode_worker.py`, {job_id}.md)
├── reviews/     # Nơi lưu trữ biên bản nghiệm thu code review (Output Stage 5 - Gemini 4 Neon)
└── security/    # Nơi lưu trữ báo cáo quét bảo mật OWASP (Output Stage 6 - Gemini 4 Carbon)
```

---

## 4. Chi Tiết Từng Giai Đoạn

| Giai Đoạn | Tên Slash Command | Persona | Model Khuyến Nghị | Mức Tư Duy | Artifact Đầu Ra |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **Stage 1** | `/workflow-spec` | `spec-engineer` | ⚡✦ **Gemini 4 Neon** *(✦ Carbon nếu bảo mật)* | `high` | `docs/specs/{feature_id}.spec.md` |
| **Stage 2** | `/workflow-plan` | `task-planner` | ⚡✦ **Gemini 4 Neon** | `medium` / `high` | `docs/plans/{feature_id}.plan.md` |
| **Stage 3** | `/workflow-build` | `builder` (1..N) | ⚡ **Helium** (`<=3` files) / ⚡✦ **Neon** (`>=4` files) | `medium` / `high` / `xhigh` | Mã nguồn trên các file tách biệt (Helium `>40%` ít output token / Neon `~105` tok/s) |
| **Stage 4** | `/workflow-test` | `test-engineer` | ⚡ **Gemini 4 Helium** | `medium` (`xhigh` retry 1) | `docs/reports/test_report.json` |
| **Stage 5** | `/workflow-review` | `code-reviewer` | ⚡✦ **Gemini 4 Neon** | `high` | `docs/reviews/review_signoff.md` |
| **Stage 6** | `/workflow-security`| `security-auditor`| ✦ **Gemini 4 Carbon** | `high` | `docs/security/security_audit.md` |

---

## 5. Vận Hành Trong Phiên Làm Việc Antigravity (`agy`)

### 5.1 Sử Dụng Slash Commands Tương Tác
Trong khung chat của Antigravity CLI, bạn chỉ cần gõ `/`:
- `/orchestrator`: Khởi chạy toàn bộ hệ thống điều phối, kiểm tra trạng thái dashboard.
- `/workflow-pipeline`: Chạy pipeline liên hoàn xuyên suốt từ Spec đến Security.
- `/workflow-spec`: Chỉ định agent làm rõ yêu cầu thành spec với **Gemini 4 Neon** (hoặc **Gemini 4 Carbon** nếu có yếu tố bảo mật/critical).
- `/workflow-plan`: Lập kế hoạch kiến trúc và chia task song song với **Gemini 4 Neon**.
- `/workflow-build`: Cho phép các worker implement code song song trên **Gemini 4 Helium** (`<= 3` files, `>40%` ít output token hơn) hoặc **Gemini 4 Neon** (`>= 4` files).
- `/workflow-test`: Chạy bộ test kiểm thử tự động với **Gemini 4 Helium**.
- `/workflow-review`: Thực hiện review 5 trục chất lượng với **Gemini 4 Neon**.
- `/workflow-security`: Thực hiện quét bảo mật sâu với **Gemini 4 Carbon**.

### 5.2 Sử Dụng CLI Telemetry & Ready-Queue (`client.py`)
```bash
# 1. Đề xuất model tối ưu với budget-mode và retry-count
python3 packages/orchestrator/client.py recommend \
  --agent builder \
  --complexity medium \
  --budget-mode speed_first \
  --retry-count 0

# Nhiệm vụ bảo mật luôn được định tuyến về Gemini 4 Carbon
python3 packages/orchestrator/client.py recommend \
  --agent security-auditor \
  --complexity critical \
  --security-impact

# 2. Khám phá các task đã sẵn sàng chạy trong DAG
python3 packages/orchestrator/client.py next-ready

# 3. Cập nhật task kèm theo model Gemini 4 Helium và mức tư duy xhigh
python3 packages/orchestrator/client.py update \
  --task BUILD-01 \
  --agent builder \
  --model gemini-4-helium \
  --reasoning-effort high \
  --status running \
  --progress 20 \
  --scope "src/components/Dashboard.tsx" \
  --notes "Building frontend view with >40% fewer output tokens"

# 4. Khi hoàn thành task:
python3 packages/orchestrator/client.py update \
  --task BUILD-01 \
  --agent builder \
  --model gemini-4-helium \
  --status completed \
  --progress 100 \
  --input-tokens 24000 \
  --output-tokens 1800 \
  --cache-tokens 65000 \
  --notes "Passed compile and syntax check"

# 5. Xuất biên bản nghiệm thu kiểm toán:
python3 packages/orchestrator/client.py export --format markdown --out docs/reports/mission_audit_report.md

# 6. Cổng Kiểm Tra Tiền Khởi Động & Phân Bổ Ngang Hàng 60% `gemini-desktop-app` (`ORCHESTRATOR_DESKTOP_SHARE=0.60`):
python3 packages/orchestrator/client.py desktop-doctor --format text
ORCHESTRATOR_DESKTOP_SHARE=0.60 python3 packages/orchestrator/client.py allocate-dag \
  --target-desktop-share 0.60 \
  --apply
# REST tương đương: POST /api/router/allocate-dag

# Ép fallback 100% đội hình API thuần (tắt phân bổ Desktop)
python3 packages/orchestrator/client.py allocate-dag --no-desktop --apply
python3 packages/orchestrator/client.py allocate-dag --api-only --apply

python3 packages/orchestrator/client.py recommend \
  --agent spec-engineer \
  --complexity high \
  --budget-mode hybrid_desktop \
  --desktop-available \
  --read-only

# Task mode (mặc định) + Silent Background Execution (--background mặc định True):
# 0% cướp focus cửa sổ khi bạn tiếp tục gõ ở IDE/trình duyệt, 0 chạm clipboard!
python3 packages/orchestrator/client.py desktop-ask \
  --task SPEC-01 \
  --mode task \
  --workspace . \
  --background \
  --prompt "Inspect docs/specs/feature_brief.md and packages/orchestrator/router.py. Return a read-only critique without editing any files." \
  --driver auto

# Đăng ký thư mục mới chưa có bookmark trên macOS (chỉ dùng --allow-foreground đúng 1 lần cho NSOpenPanel "Add new folder…"):
python3 packages/orchestrator/client.py desktop-ask \
  --task SPEC-01B \
  --mode task \
  --workspace /path/to/new-project \
  --allow-foreground \
  --prompt "Inspect README.md (read-only)." \
  --driver auto

# Hoặc Chat mode độc lập (không gắn thư mục dự án):
python3 packages/orchestrator/client.py desktop-dispatch \
  --task SPEC-02 \
  --mode chat \
  --prompt-file docs/specs/feature_brief.md \
  --async

# Hoặc qua REST API POST /api/desktop/dispatch:
# curl -s -X POST http://localhost:8484/api/desktop/dispatch \
#   -H "Content-Type: application/json" \
#   -d '{"task_id":"SPEC-01","mode":"task","workspace":".","background":true,"allow_foreground":false,"prompt":"Review docs/specs/feature_brief.md (read-only)","async_mode":true}'

python3 packages/orchestrator/client.py desktop-jobs --limit 20 --format text

# 7. OpenCode Go CLI Channel C (`opencode_worker.py`, hybrid 45%, pool 4 worker, 18+discovered model, quota/peak rotation & 1-shot failover):
#    7.1 Turn-1 preflight (tự động chọn 1 trong 4 mode TRIPLE_CHANNEL / HYBRID_60_DESKTOP / HYBRID_OPENCODE / API_ONLY_100):
python3 packages/orchestrator/client.py preflight --workspace . --no-auto-start
python3 packages/orchestrator/client.py preflight --budget-mode balanced --opencode-model opencode-go/glm-5.4 --workspace .

#    7.2 Trạng thái pool 4 slot, plan (`go`/`go-plus`/`go-teams`), quota tháng & allowance totals:
python3 packages/orchestrator/client.py opencode-status --format text
python3 packages/orchestrator/client.py opencode-status --json

#    7.3 Dispatch đồng bộ --sync (wake orchestrator sau khi hoàn tất; bỏ --sync hoặc dùng --async để chạy nền):
ORCHESTRATOR_OPENCODE_SHARE=0.45 ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4 \
python3 packages/orchestrator/client.py opencode-dispatch \
  --task BUILD-03 \
  --agent builder \
  --model opencode-go/deepseek-v4.1-flash \
  --reasoning-effort high \
  --workspace . \
  --sync \
  --prompt "Execute BUILD-03 from docs/plans/feature.plan.md on strictly disjoint files."

#    Model không có variant như mimo-v2.6-pro thì bỏ --reasoning-effort (command tự bỏ #variant):
python3 packages/orchestrator/client.py opencode-dispatch \
  --task DEBUG-01 --agent debugger --model opencode-go/mimo-v2.6-pro --workspace . --sync --prompt "..."

#    Persona mạnh phi bảo mật (spec-engineer/task-planner/code-reviewer/debugger/performance-auditor) có thể dùng Tier-1/Tier-2:
python3 packages/orchestrator/client.py opencode-dispatch \
  --task REVIEW-01 --agent code-reviewer --model opencode-go/glm-5.4 --reasoning-effort high --workspace . --sync --prompt "..."

#    7.4 Theo dõi (attempt_count, failover_from_model, failover_reason, synced_to_task) & hủy riêng 1 job:
python3 packages/orchestrator/client.py opencode-jobs --limit 20 --format text
python3 packages/orchestrator/client.py opencode-cancel --job-id oc-20261218-a1b2

#    REST tương đương: GET /api/opencode/status, POST /api/opencode/dispatch,
#    GET /api/opencode/jobs, POST /api/opencode/cancel
```
