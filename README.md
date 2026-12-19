# 🚀 Antigravity Multi-Agent Orchestrator Kit

Bộ công cụ thiết lập và điều phối đội ngũ AI Agent tự động hóa (**Multi-Agent Orchestrator Swarm**) dành cho Google Antigravity (`agy`), được đóng gói độc lập để chia sẻ và cài đặt dễ dàng cho các thành viên trong đội ngũ kỹ thuật.

Phiên bản mới nâng cấp toàn diện lên **Kiến Trúc Đội Ngũ Bảng Tuần Hoàn Tối Ưu SWE với Gemini 4 Neon (Periodic Table SWE Fleet Architecture)** và **Triple-Channel Hybrid-Parallel (Desktop + OpenCode Go CLI + AGY Fleet)** — bổ sung tích hợp hạng nhất cho **Gemini 4 Neon** (Nguyên tố #10 `Ne` — SWE Frontier & Bộ Não Điều Phối `gemini-pro-orchestrator-neon`: Coding Agent Index #1 `58.64`, Intelligence `61` `xhigh`, `~105 tok/s` nhanh gấp 2x Carbon, `$3.00/$15.00/$0.15` tiết kiệm 95% cache, giảm ~32% chi phí/tác vụ so với Carbon) song hành cùng **Gemini 4 Helium** (workhorse tiết kiệm token: `>40%` ít output token hơn, `$1.50/$7.50/$0.075`; legacy `gemini-4-hydrogen` được alias sang `gemini-4-helium`), **Gemini 4 Carbon** (bảo vệ tuyệt đối Stage 6 Security Audit & Circuit Breaker Stage 3), và **Channel C OpenCode Go CLI** (`opencode_worker.py`, 18 model tuyển chọn 4 tầng + discovery động, pool 4 worker song song, quota/peak auto-rotation, 1-shot failover), đi kèm hệ thống ngắt mạch 3 tầng (**3-Stage Fast-Retry Circuit Breaker**), hàng đợi sẵn sàng DAG tự động (**DAG Ready-Queue Evaluator**), bảng phân tích tài chính theo từng model, và cơ chế xuất biên bản kiểm toán (**Mission Audit Exporter**).

---

## 🌟 Tính Năng Nổi Bật

- **Kiến trúc 1-Agent = 1-Skill**: Phân quyền rành mạch giữa các persona chuyên biệt (`spec-engineer`, `task-planner`, `builder`, `test-engineer`, `code-reviewer`, `security-auditor`, `debugger`, `observability`).
- **Chuỗi Handoff Không Loãng Ngữ Cảnh (Zero Context Bloat)**: Output của Bước N tự động trở thành Input con trỏ (`file:///...`) cho Bước N+1 thông qua các Artifact chuẩn hóa (`.spec.md` ➔ `.plan.md` ➔ Code ➔ `test_report.json` ➔ `review_signoff.md` ➔ `security_audit.md`).
- **Định Tuyến Model Bảng Tuần Hoàn (Gemini 4 Neon SWE Fleet Routing)**:
  - ✦ **Tier 1: Gemini 4 Carbon** (`gemini-4-carbon`, Frontier Security & Escalation): Khóa chặt cho Stage 6 Security Audit, tác vụ auth/crypto/OWASP/CVE/migration (`has_security_impact`, `complexity == "critical"`), và Circuit Breaker Stage 3 (`retry_count >= 3`). Hỗ trợ `reasoning_effort` (`low`, `medium`, `high`). Giá: $2.00 in / $10.00 out / $0.50 cache *(tăng lên $4/$20 từ 01/12/2026)*.
  - ⚡✦ **Tier 1.5 / 2: Gemini 4 Neon** (`gemini-4-neon` / `gemini-pro-orchestrator-neon`, SWE Frontier & Orchestrator Brain - MỚI): Nguyên tố #10 — Coding Agent Index #1 (`58.64`), Intelligence `61` (hỗ trợ **`xhigh`**), tốc độ `~105 tok/s` (gấp 2x Carbon), tiết kiệm ~32% chi phí/tác vụ so với Carbon; đảm nhận `orchestrator`, `task-planner`, `code-reviewer`, `spec-engineer` (phi bảo mật), `debugger`, `performance-auditor`, `builder` đa file (`>= 4` files), và Circuit Breaker Stage 2 (`retry_count == 2`). Giá: **$3.00 in / $15.00 out / $0.15 cache** (giảm 95% cache read).
  - ⚡ **Tier 3: Gemini 4 Helium** (`gemini-4-helium`, Token-Saving High-Efficiency Workhorse): Đôi tay tiết kiệm token (**`>40%` ít output token hơn**) ghép đôi cùng `Orchestrator (Neon)` cho các `builder` phạm vi gọn (`<= 3` files), `test-engineer`, `scout`, và lặp giao diện UI. Hỗ trợ **`xhigh`** cho lượt tự sửa lỗi Stage 1. Giá: $1.50 in / $7.50 out / $0.075 cache (giảm 95% cache). *(Legacy `gemini-4-hydrogen` được alias sang `gemini-4-helium`.)*
  - ⚙️ **Channel C: OpenCode Go CLI (`opencode_worker.py`)** — **18 model `opencode-go/*` tuyển chọn trên 4 tầng sức mạnh + tự động khám phá động (`opencode models`, TTL cache `ORCHESTRATOR_OPENCODE_DISCOVERY_TTL=60`, làm giàu từ `~/.cache/opencode/models.json`)**:
    - **Tier 1 Frontier (`opencode_frontier`)**: `glm-5.4`, `glm-5.3`, `kimi-k3.1-pro`, `qwen4-max`, `qwen3.8-max`, `grok-4.7` — persona mạnh phi bảo mật (`spec-engineer`, `task-planner`, `code-reviewer`, `orchestrator`) và critical phi bảo mật.
    - **Tier 2 Reasoning (`opencode_reasoning`)**: `deepseek-v4-pro`, `minimax-m4`, `mimo-v2.6-pro` — `debugger` / `performance-auditor` deep RCA (lưu ý `mimo-v2.6-pro` không có variant effort, command bỏ `#variant`).
    - **Tier 3 SWE (`opencode_swe`)**: `deepseek-v4.1-flash`, `deepseek-v4.1-flash-fast`, `gpt-5.6-luna`, `minimax-m3.1-flash`, `qwen3.8-flash` — builder & multi-file implementation.
    - **Tier 4 Efficient/Bulk (`opencode_efficient`/`opencode_bulk`)**: `gpt-6-luna`, `claude-haiku-5-5`, `glm-5.3-flash`, `hy4-flash` — docs, micro-task, tests, bulk fan-out.
    - **Hybrid 45% mặc định** (`ORCHESTRATOR_OPENCODE_SHARE=0.45`) + **4-worker parallel pool** (`ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4`, clamp `1..8`): tối đa 4 tiến trình `opencode run` đồng thời trên các phạm vi file tách biệt (`BoundedSemaphore`, `_active_jobs`, cancel riêng từng job, `SAFE (pool 4)`); task không đủ điều kiện hoặc chạm share tràn về AGY API.
    - **Quota/Peak Auto-Rotation + 1-Shot Failover**: chi tiêu tháng UTC trong SQLite `opencode_jobs` so với hạn mức `ORCHESTRATOR_OPENCODE_PLAN` (`go`/`go-plus`/`go-teams`), tự xoay khi `>=90%` (`ORCHESTRATOR_OPENCODE_QUOTA_THRESHOLD`) hoặc tránh peak DeepSeek `2x` UTC Mon–Fri `01:00–04:00`/`06:00–10:00`; tràn AGY API khi 100% (`allowance_exhausted`). Worker tự failover 1 lần sang peer trong tầng khi lỗi tạm thời (`timed_out`/429/5xx/network) với `attempt_count=2`, `failover_from_model`, `failover_reason`; không failover với `rejected_secrets`/`cancelled`/auth errors.
    - *(Legacy `gemini-4-argon` đã nghỉ hưu và được ánh xạ alias sang `gemini-4-neon`; bare `MODEL_REGISTRY` giữ đúng 3 model AGY. Rule 1 Carbon Security Lock `gemini-4-carbon` và Rule 2 3-Stage Circuit Breaker luôn khóa trên AGY API, không bao giờ route sang OpenCode/Desktop.)*
  - ⚡ **Tier 4 / Micro-Fallback trên AGY API**: `gemini-4-helium` (`low`, tiết kiệm `>40%` output token) cho docs, simplification, observability và micro-task khi OpenCode Go CLI không khả dụng hoặc đã chạm hạn mức chia sẻ.
- **4 Execution Modes từ `preflight`**: `TRIPLE_CHANNEL` (Desktop + OpenCode + AGY), `HYBRID_60_DESKTOP` (Desktop + AGY), `HYBRID_OPENCODE` (OpenCode ~45% + AGY ~55%), `API_ONLY_100` (100% AGY subagents). `budget_mode="api_only"` ép `API_ONLY_100`; `preflight` probe cả Desktop và OpenCode cục bộ kể cả khi server `:8484` chưa chạy.
- **Mô Hình "Fast Hands, Deep Brain" & 3-Stage Fast-Retry Circuit Breaker**:
  - *Scout-Then-Architect*: Helium trinh sát codebase tiết kiệm token, trả về URI con trỏ gọn nhẹ (`file:///...#L10-L40`), giúp **Gemini 4 Neon** nhận ngữ cảnh cô đọng (<4k tokens, giảm 80% chi phí).
  - *Fan-Out Song Song + Dual Quality Gate*: Lên tới 8 Helium builder (`<= 3` files) cùng `test-engineer` chạy song song với `>40%` ít output token hơn (các refactor `>= 4` files giao cho Neon), sau đó nghiệm thu qua 2 cổng gác: Review 5 trục chất lượng (**Gemini 4 Neon**) và Quét bảo mật OWASP (**Gemini 4 Carbon**).
  - *3-Stage Fast-Retry Circuit Breaker*: Nếu gặp lỗi, Stage 1 (`retry_count == 1`) Helium tự sửa 1 lượt với `reasoning_effort: xhigh`; Stage 2 (`retry_count == 2`) leo thang lên **Gemini 4 Neon** (`high`/`xhigh`); Stage 3 (`retry_count >= 3` hoặc chạm ranh giới bảo mật) ngắt mạch cứng lên **Gemini 4 Carbon** (`high` effort).
- **Tự Động Hóa Hàng Đợi Sẵn Sàng DAG (Automated DAG Ready-Queue)**: Endpoint `GET /api/dag/ready` và lệnh `client.py next-ready` tự động phân tích điều kiện phụ thuộc `depends_on`, phát hiện ngay các task đủ điều kiện để kích hoạt Fan-Out đồng thời trong cùng một lượt.
- **Thực Thi Song Song (Parallel Worker Fan-Out / Fan-In)**: Hỗ trợ worker chạy đồng thời trên các phạm vi file tách biệt (`parallel_group`, `depends_on`) đảm bảo bất biến không xung đột file (**Decoupled File Scope Invariant**).
- **Phân Tích Tài Chính Theo Model (Per-Model Financial Analytics)**: Đo lường chi tiết số token (Input, Output, Cache Read), chi phí quy đổi USD & VNĐ (tỷ giá cố định 25.400 VND/USD), và tỷ lệ trúng bộ nhớ đệm (Cache Hit Rate %) riêng biệt cho Carbon, Neon, Helium và **18 model OpenCode Go CLI + các model dynamically discovered**. Analytics/metrics không bao giờ double-count job OpenCode đã sync vào `tasks` (`synced_to_task=1`).
- **Xuất Báo Cáo Kiểm Toán Tự Động (Mission Audit Exporter)**: Endpoint `GET /api/audit/export?format=markdown|json` và lệnh `client.py export` tạo báo cáo nghiệm thu hoàn chỉnh sau mỗi chiến dịch phát triển.
- **Web Dashboard Thời Gian Thực (SSE & SQLite)**: Giao diện tối Dark-mode hiện đại, huy hiệu Obsidian Emerald cho Carbon, **Neon Violet (`#a855f7`) cho Gemini 4 Neon / `gemini-pro-orchestrator-neon`**, huy hiệu Electric Cyan (`#06b6d4`) cho Helium, huy hiệu Teal cho **Gemini Desktop App**, huy hiệu Amber cho **OpenCode Go CLI** (trạng thái CLI, slot pool `active_count / max_concurrency`, plan `go`/`go-plus`/`go-teams`, thanh quota chi tiêu tháng theo model, badge failover `failover_from_model`/`failover_reason`, form dispatch + bảng job/artifact song song, footer `Parallel Worker Pool (max 4 concurrent) · Quota Auto-Rotation · 1-Shot Failover`), nhãn nhịp đập tư duy (`xhigh`/`max`), biểu đồ DAG trực quan bằng SVG, modal Sandbox thử nghiệm Smart Router kèm mô phỏng 3-Stage Circuit Breaker, và bảng theo dõi hàng đợi **Desktop Worker + AGY Quota Saved**.
- **SQLite Schema Mở Rộng Cho OpenCode Hybrid-Parallel**: Bảng `opencode_jobs` được migrate idempotent thêm `attempt_count INTEGER NOT NULL DEFAULT 1`, `failover_from_model TEXT`, `failover_reason TEXT`, `synced_to_task INTEGER NOT NULL DEFAULT 0` cùng index `idx_opencode_jobs_model_created ON opencode_jobs(model, created_at)` phục vụ truy vấn chi tiêu tháng UTC cho quota auto-rotation. Khi job có `task_id` khớp bảng `tasks`, server đồng bộ trạng thái `running -> completed/failed/cancelled`, token, artifact pointer `[opencode:{job_id} -> {artifact_path}]`, đặt `synced_to_task=1` và broadcast `task_update` không trùng đếm; job không liên kết giữ `synced_to_task=0`.
- **Cầu Nối Gemini Desktop App Đa Nền Tảng & Chính Sách Phân Bổ Ngang Hàng Có Điều Kiện 60% (`ORCHESTRATOR_DESKTOP_SHARE=0.60`)**:
  - **Cổng Kiểm Tra Tiền Khởi Động (`desktop-doctor` / `GET /api/desktop/status`)**:
    - **Khi Gemini Desktop App ĐÃ cài đặt & sẵn sàng (`ready == true` trên macOS hoặc Windows)**: `gemini-desktop-app` vận hành như một **mô hình ngang hàng hạng nhất (first-class peer model)** (`mode="task"`, `background=True`, `allow_edits=True/False`, `0` lần chuyển focus, `$0.00` chi phí token API AGY), được ưu tiên **~60% tổng khối lượng công việc SWE** (`ORCHESTRATOR_DESKTOP_SHARE=0.60`): đảm nhận các giai đoạn nặng tuần tự (`spec-engineer`, `task-planner`, `code-reviewer`, `debugger`, `performance-auditor`, `doc-generator`) + **tối đa 1 builder nặng cho mỗi `parallel_group`** (đảm bảo khóa FIFO một cửa sổ của `Gemini.app` KHÔNG BAO GIỜ chặn Fan-Out song song!). Phần **~40% còn lại** chạy đồng thời trên AGY API (`gemini-4-helium` với `>40%` ít output token hơn cho các builder/tester/scout song song còn lại, `gemini-4-neon` xử lý tràn tải khi hàng đợi Desktop bận, và `gemini-4-carbon` `high` khóa chặt Rule 1 Security Audits).
    - **Khi Gemini Desktop App CHƯA cài đặt hoặc CHƯA sẵn sàng (`ready == false`, ví dụ thiếu app hoặc màn hình đang khóa)** — hoặc truyền `--no-desktop` / `--api-only`: Tự động chuyển về **100% đội hình API/OpenCode (`Gemini 4 Neon` + `Gemini 4 Helium` + `Gemini 4 Carbon` + OpenCode Go CLI)** một cách mượt mà.
  - **Thực Thi Nền Im Lặng (`--background`, mặc định `True`) — 0% cướp focus cửa sổ**:
    - **macOS (`macos_ax`)**: Tự động phát hiện `com.google.GeminiMacOS` / `com.google.gemini` (`/Applications/Gemini.app`), mở phiên mới qua deep link `googlegemini://newchat?ext_src=app_shortcut`, hỗ trợ **2 chế độ tương tác**: **`Task` mode (Mặc định — `--mode task`)** gắn trực tiếp thư mục dự án (`--workspace <path>`, tự động mặc định `os.getcwd()`) qua daemon-thread `AXPress` trên menu `Folders` (`ConnectedFolderNSMenu`, không di chuyển con trỏ `CGEvent`) giúp Gemini App đọc/xử lý file theo đường dẫn tương đối (`allow_edits=False` cho phân tích chỉ đọc, hoặc `allow_edits=True` cho tối đa 1 builder nặng/nhóm), và **`Chat` mode (`--mode chat`)** cho prompt độc lập. Trong chế độ nền mặc định (`background=True`), hệ thống ghi trực tiếp `AXValue` + bấm gửi `AXPress` (không gõ phím, không chạm clipboard), theo dõi thụ động `~/Library/Caches/com.google.GeminiMacOS/Logs/diagnostic*.log` suốt 15–240 giây (**0% gián đoạn focus** khi bạn làm việc ở ứng dụng khác), trích xuất nguyên văn `AXStaticText.AXDescription`, và khôi phục tức thì `AXFrontmost` nếu `OmnichatWindow` từng bị ẩn. Cờ **`--allow-foreground` (chỉ bật khi cần)** chỉ dùng đúng 1 lần khi đăng ký thư mục mới chưa có bookmark qua hộp thoại macOS `NSOpenPanel` (`Add new folder…`).
    - **Windows (`windows_uia`)**: Tự động tìm `Gemini.exe` (`%LOCALAPPDATA%\Programs\Gemini\Gemini.exe`, Start Menu, Edge/Chrome PWA) và chạy PowerShell `-Sta -WindowStyle Minimized` sử dụng thuần `.NET UIAutomation` (**`ValuePattern` + `InvokePattern` + `TextPattern`**) với **`0` `SetForegroundWindow`, `0` `SendKeys`, `0` `Clipboard`** thông qua file tạm riêng tư (`0600`).
    - **Linux (`linux_pwa`) & CI (`mock`)**: Hỗ trợ Chromium/Edge PWA (`--app=https://gemini.google.com`) trên X11/Wayland (`wl-copy`/`xclip`/`xdotool`) và trình giả lập `MockGeminiDriver` cho CI/headless.
    - **Lá Chắn Bảo Mật & Chống Cắt Xén**: `SecretRedactor` (ẩn tự động 8 loại khóa API/JWT/PEM/DSN trước khi gửi hoặc lưu SQLite `prompt_preview`, hỗ trợ `--strict-secrets`), **Zero-Clipboard Silent Mode** (không chạm clipboard khi chạy `AXValue`/`UIAutomation` nền; giữ **Clipboard Save/Restore** `try...finally <= 300ms` cho đường fallback), **Split-Literal Sentinel Protocol** (`<<<AGY_DESKTOP_START:{job_id}>>>` / `<<<AGY_DESKTOP_DONE:{job_id}>>>` + `>= 500ms` stability debounce), khóa cửa sổ đơn (`threading.Lock` + `fcntl.flock`/`msvcrt.locking` + hàng đợi FIFO `desktop_jobs`), và xuất kết quả chuẩn hóa về `docs/reports/desktop_worker/{job_id}.md`.
- **Zero Dependency Runtime**: Hoạt động hoàn toàn trên Python Standard Library (`sqlite3`, `http.server`, `urllib`, `json`, `argparse`, `threading`, `plistlib`), không yêu cầu cài đặt thêm bất kỳ thư viện pip nào.

---

## 📦 Cấu Trúc Thư Mục Bộ Cài Đặt

```
antigravity-orchestrator/
├── README.md                      # Tài liệu tổng quan & hướng dẫn sử dụng
├── install.sh                     # Script cài đặt tự động 1-click (Linux / macOS)
├── install.ps1                    # Script cài đặt tự động (Windows PowerShell)
├── Makefile                       # Phím tắt thao tác nhanh (make install, make test, ...)
├── docs/
│   ├── ANTIGRAVITY_CLI_SETUP.md   # Hướng dẫn chi tiết cài đặt & BUILD SOURCE Antigravity CLI
│   ├── WORKFLOW_GUIDE.md          # Đặc tả chi tiết 6 giai đoạn workflow liên hoàn & Triple-Channel modes
│   ├── ARCHITECTURE.md            # Thiết kế kiến trúc DAG, Token Telemetry, 5-Tier + OpenCode 4-Tier & SQLite
│   ├── specs/                     # Nơi lưu trữ tài liệu đặc tả (Output Stage 1)
│   ├── plans/                     # Nơi lưu trữ kiến trúc kỹ thuật & Task DAG (Output Stage 2)
│   ├── reports/                   # Nơi lưu trữ kết quả kiểm thử tự động JSON (Output Stage 4)
│   │   ├── desktop_worker/        # Báo cáo phân tích từ Gemini Desktop App Worker ({job_id}.md)
│   │   └── opencode_worker/       # Transcript/artifact đã redact từ OpenCode CLI Worker ({job_id}.md)
│   ├── reviews/                   # Nơi lưu trữ biên bản nghiệm thu code review (Output Stage 5)
│   └── security/                  # Nơi lưu trữ báo cáo quét bảo mật OWASP (Output Stage 6)
├── packages/
│   ├── orchestrator/
│   │   ├── models.py              # 3 AGY models + 18 curated opencode-go/* models, discover_opencode_models(), pricing/allowance
│   │   ├── router.py              # Smart Router (hybrid_desktop, hybrid_opencode, quota/peak rotation, failover candidates), DAG Ready & Audit
│   │   ├── desktop_worker.py      # Cross-Platform Gemini Desktop App Bridge (macOS/Windows/Linux/Mock + SecretRedactor)
│   │   ├── opencode_worker.py     # OpenCode Go CLI Channel C: 4-worker parallel pool, 1-shot failover, secret redaction, artifacts
│   │   ├── server.py              # Server Dashboard SSE + SQLite DB (tasks, logs, desktop_jobs, opencode_jobs) + REST API + 4-thread pool
│   │   ├── dashboard.py           # Single-page Web Console HTML/JS + SVG DAG + 18+discovered models, pool slots, quota bars, failover badges
│   │   ├── client.py              # Python SDK & CLI điều phối telemetry + preflight + desktop-doctor/ask/jobs/cancel + opencode-status/dispatch/jobs/cancel
│   │   └── requirements.txt       # Zero dependency (sử dụng thư viện chuẩn Python)
│   ├── skills/                    # Thư viện Gói Agent Skills (Chuẩn 1-Agent = 1-Skill của addyosmani)
│   │   ├── multi-agent-orchestrator/   # Skill trung tâm điều phối 5 tầng + Channel C và theo dõi telemetry
│   │   ├── gemini-desktop-worker/      # Skill offload tác vụ phân tích nặng sang Gemini Desktop App ($0.00 API)
│   │   ├── opencode-worker/             # Skill Channel C: 18+discovered models, 4-worker pool, quota rotation, 1-shot failover, Rule 1 lock
│   │   ├── spec-driven-development/    # spec-engineer: Đặc tả, user stories, acceptance criteria
│   │   ├── planning-and-task-breakdown/# task-planner: Phân rã kiến trúc, DAG, parallel groups
│   │   ├── api-and-interface-design/   # task-planner: Thiết kế contract, schemas, boundary types
│   │   ├── frontend-ui-engineering/    # builder: Xây dựng UI frontend production-grade
│   │   ├── frontend-design/            # builder: Thiết kế thẩm mỹ, typography, layout
│   │   ├── incremental-implementation/ # builder: Thực thi code từng bước, minimal blast radius
│   │   ├── test-driven-development/    # test-engineer: TDD, unit test, mock, assertion gates
│   │   ├── code-review-and-quality/    # code-reviewer: Review 5 trục chất lượng & clean code
│   │   ├── code-simplification/        # code-simplifier: Tối giản code, dọn nợ kỹ thuật
│   │   ├── security-and-hardening/     # security-auditor: Quét OWASP, auth/authz, secret leaks
│   │   ├── performance-optimization/   # performance-auditor: Tối ưu Core Web Vitals, N+1 query
│   │   ├── debugging-and-error-recovery/# debugger: Cách ly nguyên nhân gốc rễ, phục hồi lỗi
│   │   ├── documentation-and-adrs/     # Tài liệu hóa kiến trúc và quyết định kỹ thuật
│   │   ├── git-workflow-and-versioning/# Quản lý nhánh, commit semantic, PR review
│   │   ├── ci-cd-and-automation/       # Pipeline CI/CD, tự động hóa quality gates
│   │   ├── shipping-and-launch/        # Danh mục kiểm tra tiền phát hành (Pre-launch checks)
│   │   ├── source-driven-development/  # Lập trình dựa trên tài liệu nguồn chính thống
│   │   ├── doubt-driven-development/   # Thẩm định phản biện các quyết định quan trọng
│   │   └── observability-and-instrumentation/ # Giám sát, logging, metrics sản xuất
│   ├── workflows/                 # Danh sách slash commands tích hợp trong Antigravity
│   │   ├── orchestrator.md        # /orchestrator (Khởi tạo phiên điều phối Neon SWE Fleet)
│   │   ├── workflow-pipeline.md   # /workflow-pipeline (Chạy liên hoàn xuyên suốt)
│   │   ├── workflow-spec.md       # /workflow-spec (Stage 1: Gemini 4 Neon / Carbon nếu bảo mật)
│   │   ├── workflow-plan.md       # /workflow-plan (Stage 2: Gemini 4 Neon)
│   │   ├── workflow-build.md      # /workflow-build (Stage 3: Helium <=3f >40% fewer output tokens | Neon >=4f)
│   │   ├── workflow-test.md       # /workflow-test (Stage 4: Gemini 4 Helium kiểm thử)
│   │   ├── workflow-review.md     # /workflow-review (Stage 5: Gemini 4 Neon nghiệm thu 5 trục)
│   │   └── workflow-security.md   # /workflow-security (Stage 6: Gemini 4 Carbon quét bảo mật)
│   └── commands/
│       └── orchestrator.toml      # Cấu hình slash command TOML
└── tests/
    ├── test_orchestrator.py       # Bộ kiểm thử tự động cốt lõi (100% pass)
    ├── test_carbon_evolution.py   # Bộ kiểm thử mở rộng Gemini 4 Carbon, Router & Analytics
    └── test_hydrogen_routing.py   # Bộ kiểm thử toàn diện Gemini 4 Helium, Circuit Breaker & xhigh
```

---

## ⚡ Cài Đặt Nhanh (Quick Start)

### 1. Dành cho Linux / macOS
Mở terminal và chạy lệnh cài đặt tự động:
```bash
git clone https://github.com/your-org/antigravity-orchestrator.git
cd antigravity-orchestrator
chmod +x install.sh
./install.sh
```

Cài đặt vào thư mục mã nguồn dự án mục tiêu:
```bash
./install.sh /path/to/your-project
```

### 2. Dành cho Windows (PowerShell)
Mở PowerShell dưới quyền người dùng:
```powershell
git clone https://github.com/your-org/antigravity-orchestrator.git
cd antigravity-orchestrator
.\install.ps1
```

---

## 🚦 Vận Hành Bộ Công Cụ

### 1. Khởi động Web Dashboard Server
```bash
# Khởi chạy server trên cổng 8484
python3 packages/orchestrator/server.py --port 8484

# Hoặc qua Makefile
make run-server
```
Truy cập giao diện Web:
- **Dashboard UI:** [http://localhost:8484](http://localhost:8484)
- **Luồng dữ liệu SSE:** `http://localhost:8484/events`
- **Mô hình định tuyến:** `http://localhost:8484/api/models`
- **Hàng đợi DAG:** `http://localhost:8484/api/dag/ready`
- **Phân tích tài chính:** `http://localhost:8484/api/analytics/models`
- **Xuất kiểm toán:** `http://localhost:8484/api/audit/export?format=markdown`

### 2. Kích hoạt trong Phiên làm việc Antigravity (`agy`)
Mở terminal tại dự án của bạn và chạy `agy`:
```bash
agy
```
Sau đó trong khung chat Antigravity, gõ:
```
/orchestrator
```
hoặc chạy toàn bộ quy trình liên hoàn:
```
/workflow-pipeline
```

---

## 💻 CLI & SDK Reference (`client.py`)

Bộ công cụ cung cấp giao diện dòng lệnh mạnh mẽ cho subagent và orchestrator:

### 1. Cập nhật trạng thái Task & Đo lường Token
```bash
# Cập nhật task trên Gemini 4 Helium (tiết kiệm >40% output token)
python3 packages/orchestrator/client.py update \
  --task BUILD-01 \
  --agent builder \
  --status running \
  --progress 25 \
  --model gemini-4-helium \
  --reasoning-effort high \
  --complexity medium \
  --group BUILD-PARALLEL \
  --scope "src/components/Dashboard.tsx" \
  --notes "Building UI component with >40% fewer output tokens"
```

Khi hoàn thành task, ghi nhận số lượng token tiêu hao (hưởng chiết khấu 95% cache):
```bash
python3 packages/orchestrator/client.py update \
  --task BUILD-01 \
  --agent builder \
  --status completed \
  --progress 100 \
  --input-tokens 24000 \
  --output-tokens 1800 \
  --cache-tokens 65000 \
  --notes "Implementation passed local build checks"
```

### 2. Đề xuất Model Thông minh (`recommend`)
```bash
# Đề xuất ở chế độ tốc độ cao (speed_first)
python3 packages/orchestrator/client.py recommend \
  --agent builder \
  --complexity medium \
  --budget-mode speed_first \
  --retry-count 0

# Kiểm tra cơ chế ngắt mạch 3 tầng (retry=2 leo thang lên Neon, retry>=3 lên Carbon)
python3 packages/orchestrator/client.py recommend \
  --agent builder \
  --complexity medium \
  --retry-count 2

# Nhiệm vụ bảo mật luôn được ghim chặt vào Gemini 4 Carbon
python3 packages/orchestrator/client.py recommend \
  --agent security-auditor \
  --complexity critical \
  --security-impact
```

### 3. Tìm kiếm Task Sẵn sàng trong DAG (`next-ready`)
```bash
python3 packages/orchestrator/client.py next-ready
```

### 4. Liệt kê Danh mục Model & Đơn giá 5 Tầng (`models`)
```bash
python3 packages/orchestrator/client.py models
```

### 5. Xuất Báo Cáo Kiểm Toán Chiến Dịch (`export`)
```bash
# Xuất định dạng Markdown
python3 packages/orchestrator/client.py export --format markdown --out docs/reports/mission_audit_report.md

# Xuất định dạng JSON
python3 packages/orchestrator/client.py export --format json --out docs/reports/mission_audit_report.json
```

### 6. Gemini Desktop App Worker Bridge & 60% Peer Allocation (`desktop-doctor`, `allocate-dag`, `desktop-ask`, `desktop-jobs`, `desktop-cancel`)
```bash
# 1. Cổng kiểm tra tính sẵn sàng của Gemini Desktop App trên macOS / Windows / Linux / Mock
python3 packages/orchestrator/client.py desktop-doctor --format text

# 2. Tự động phân bổ DAG theo tỷ lệ 60% Desktop Peer / 40% AGY API (tự động fallback 100% API nếu ready == false)
ORCHESTRATOR_DESKTOP_SHARE=0.60 python3 packages/orchestrator/client.py allocate-dag \
  --target-desktop-share 0.60 \
  --apply

#    Ép dùng 100% đội hình API thuần (tắt phân bổ Desktop)
python3 packages/orchestrator/client.py allocate-dag --no-desktop --apply
python3 packages/orchestrator/client.py allocate-dag --api-only --apply

# 3. Đề xuất định tuyến Hybrid Desktop cho tác vụ phân tích chỉ đọc
python3 packages/orchestrator/client.py recommend \
  --agent spec-engineer \
  --complexity high \
  --budget-mode hybrid_desktop \
  --desktop-available \
  --read-only

# 3. Gửi tác vụ phân tích nặng sang Gemini Desktop App ($0.00 chi phí API AGY)
#    Chạy nền im lặng mặc định (--background, background=True): 0% cướp focus & 0 chạm clipboard!
#    Task mode (mặc định) gắn workspace qua Folders (ConnectedFolderNSMenu) — chỉ cần đường dẫn tương đối
python3 packages/orchestrator/client.py desktop-ask \
  --task SPEC-01 \
  --mode task \
  --workspace . \
  --background \
  --prompt "Inspect docs/specs/my_large_spec.md and packages/orchestrator/router.py (read-only, zero edits)." \
  --driver auto \
  --timeout 180

#    Đăng ký thư mục mới chưa có bookmark trên macOS (chỉ cần --allow-foreground đúng 1 lần cho NSOpenPanel "Add new folder…")
python3 packages/orchestrator/client.py desktop-ask \
  --task SPEC-01B \
  --mode task \
  --workspace /path/to/new-project \
  --allow-foreground \
  --prompt "Inspect README.md (read-only)." \
  --driver auto

#    Hoặc Chat mode độc lập không gắn thư mục workspace
python3 packages/orchestrator/client.py desktop-dispatch \
  --task SPEC-02 \
  --mode chat \
  --prompt-file docs/specs/my_large_spec.md \
  --async

# 4. Theo dõi hàng đợi desktop_jobs hoặc hủy job đang chạy
python3 packages/orchestrator/client.py desktop-jobs --limit 20 --format text
python3 packages/orchestrator/client.py desktop-cancel --job-id dsk-20261117-a1b2
```

### 7. OpenCode Go CLI Channel C & Preflight (`preflight`, `opencode-status`, `opencode-dispatch`, `opencode-jobs`, `opencode-cancel`)
```bash
# 1. Turn-1 preflight: tự động phát hiện Desktop + OpenCode (kể cả probe CLI cục bộ khi server unreachable)
#    và chọn execution_mode: TRIPLE_CHANNEL | HYBRID_60_DESKTOP | HYBRID_OPENCODE | API_ONLY_100
python3 packages/orchestrator/client.py preflight --workspace .
python3 packages/orchestrator/client.py preflight --tasks-json tasks.json --apply --workspace .
python3 packages/orchestrator/client.py preflight --budget-mode balanced --opencode-model opencode-go/glm-5.4 --workspace .
python3 packages/orchestrator/client.py preflight --no-opencode --workspace .   # tắt Channel C
python3 packages/orchestrator/client.py preflight --no-desktop --workspace .    # tắt Channel A

# 2. Trạng thái Channel C: pool 4 slot (active_count/max_concurrency), plan (go/go-plus/go-teams),
#    quota tháng theo model, allowance totals, discovered models
python3 packages/orchestrator/client.py opencode-status --format text
python3 packages/orchestrator/client.py opencode-status --json

# 3. Dispatch sync (`--task <ID> --agent <ROLE> --sync`) — chờ OpenCode hoàn tất và đánh thức orchestrator;
#    dùng --async hoặc bỏ --sync để chạy nền. Pool mặc định 4 worker song song trên các file tách biệt.
ORCHESTRATOR_OPENCODE_SHARE=0.45 ORCHESTRATOR_OPENCODE_MAX_CONCURRENCY=4 \
python3 packages/orchestrator/client.py opencode-dispatch \
  --task BUILD-03 \
  --agent builder \
  --model opencode-go/deepseek-v4.1-flash \
  --reasoning-effort high \
  --workspace . \
  --sync \
  --prompt "Execute BUILD-03 from docs/plans/feature.plan.md on strictly disjoint files."

#    Persona mạnh phi bảo mật (spec-engineer/task-planner/code-reviewer/debugger/performance-auditor) dùng Tier-1/Tier-2:
python3 packages/orchestrator/client.py opencode-dispatch \
  --task REVIEW-01 --agent code-reviewer --model opencode-go/glm-5.4 \
  --reasoning-effort high --workspace . --sync --prompt "Review diff (read-only)."

#    Model không có effort variant (vd. mimo-v2.6-pro): bỏ --reasoning-effort, command tự bỏ #variant:
python3 packages/orchestrator/client.py opencode-dispatch \
  --task DEBUG-01 --agent debugger --model opencode-go/mimo-v2.6-pro \
  --workspace . --sync --prompt "Root-cause analysis on <DISJOINT_FILES>."

# 4. Theo dõi job (attempt_count, failover_from_model, failover_reason, synced_to_task, artifact_path) & hủy riêng 1 job
python3 packages/orchestrator/client.py opencode-jobs --limit 20 --format text
python3 packages/orchestrator/client.py opencode-cancel --job-id oc-20261218-a1b2
```

---

## 🌐 Danh Sách REST Endpoints

| Phương thức | Đường dẫn | Chức năng | Tham số / Body |
|---|---|---|---|
| `GET` | `/` | Giao diện Web Console Dark-mode (Cyan, Emerald, Teal Desktop & Amber OpenCode Pill) | Không |
| `GET` | `/events` | Luồng dữ liệu Server-Sent Events (SSE) gồm `task_update`, `desktop_job_*`, `opencode_job_*` (kèm failover fields) | Không |
| `GET` | `/api/state` | Trả về toàn bộ trạng thái tasks, logs, metrics (kèm `desktop_quota_saved_*`, pool slots, token/cost không trùng đếm) | Không |
| `GET` | `/api/models` | Trả về `MODEL_REGISTRY` (3 AGY), `OPENCODE_MODELS` (18 curated), `discovered_opencode_models`, `opencode_allowance_totals` + `external_workers` | Không |
| `POST` | `/api/router/recommend` | Đề xuất model, mức tư duy, Circuit Breaker, `hybrid_desktop` / `hybrid_opencode`, quota/peak rotation | `{"agent_type": "...", "complexity": "...", "budget_mode": "hybrid_desktop", "desktop_available": true, "read_only": true}` |
| `POST` | `/api/router/allocate-dag` | Phân bổ DAG 60% Desktop + 45% OpenCode (`ORCHESTRATOR_OPENCODE_SHARE=0.45`) hoặc fallback theo trạng thái sẵn sàng | `{"target_desktop_share": 0.60, "target_opencode_share": 0.45, "opencode_available": true, "apply": true, "no_desktop": false, "api_only": false}` |
| `GET` | `/api/desktop/status` | Kiểm tra trạng thái Gemini Desktop App theo OS & quota đã tiết kiệm | `?driver=auto&target_os=auto&app_path=...` |
| `POST` | `/api/desktop/dispatch` | Đưa job phân tích (mặc định `mode: "task"`, `background: true` chạy nền không cướp focus, đã scrub secrets & bọc Sentinel) vào hàng đợi Desktop | `{"prompt": "...", "task_id": "...", "mode": "task", "workspace": ".", "background": true, "allow_foreground": false, "driver": "auto", "redact_secrets": true, "async_mode": true}` |
| `GET` | `/api/desktop/jobs` | Liệt kê danh sách `desktop_jobs` & tổng hợp `AGY Quota Saved` | `?job_id=...&status=...&limit=50` |
| `GET` | `/api/desktop/jobs/{job_id}` | Truy xuất chi tiết một desktop job và con trỏ `artifact_path` | Path param `job_id` |
| `POST` | `/api/desktop/cancel` | Hủy job desktop đang chờ hoặc đang chạy (hoặc `POST /api/desktop/jobs/{job_id}/cancel`) | `{"job_id": "..."}` |
| `GET` | `/api/opencode/status` | Trạng thái Channel C: pool `active_count`/`max_concurrency`/`available_slots`, `plan`, `quota_threshold`, `monthly_spend_by_model`, `quota_status`, `allowance_totals`, discovered models | Không |
| `POST` | `/api/opencode/dispatch` | Đưa job vào hàng đợi 4-worker OpenCode (scrub secrets, chọn fallback candidates, sync hoặc async) | `{"prompt": "...", "task_id": "...", "agent_type": "builder", "model": "opencode-go/deepseek-v4.1-flash", "reasoning_effort": "high", "workspace": ".", "async_mode": true}` |
| `GET` | `/api/opencode/jobs` | Liệt kê `opencode_jobs` (status, tokens, cost, `attempt_count`, `failover_from_model`, `failover_reason`, `synced_to_task`, `artifact_path`) | `?job_id=...&status=...&limit=50` |
| `GET` | `/api/opencode/jobs/{job_id}` | Truy xuất chi tiết một OpenCode job & con trỏ `artifact_path` | Path param `job_id` |
| `POST` | `/api/opencode/cancel` | Hủy job OpenCode đang chờ/đang chạy (hoặc `POST /api/opencode/jobs/{job_id}/cancel`) — chỉ dừng subprocess của job đó | `{"job_id": "..."}` |
| `GET` | `/api/dag/ready` | Tính toán các task không bị chặn trong DAG | Không |
| `GET` | `/api/analytics/models` | Báo cáo chi tiêu token, VNĐ theo AGY + 18+discovered OpenCode models & `desktop_saved_usd`, không double-count job đã sync | Không |
| `GET` | `/api/audit/export` | Xuất biên bản kiểm toán nhiệm vụ | `?format=markdown` hoặc `?format=json` |
| `POST` | `/api/tasks` | Tạo mới hoặc cập nhật trạng thái task | `{"task_id": "...", "status": "...", "reasoning_effort": "xhigh", ...}` |
| `POST` | `/api/logs` | Ghi nhận một log telemetry mới | `{"task_id": "...", "level": "info", "message": "..."}` |
| `POST` | `/api/reset` | Xóa sạch trạng thái DB (`tasks`, `logs`, `desktop_jobs`, `opencode_jobs`) | Không |

---

## 🧪 Kiểm Thử Tự Động (Automated Testing)

Chạy toàn bộ bộ kiểm thử để xác nhận tính toàn vẹn hệ thống:
```bash
python3 -m unittest discover tests/ -v
```
Hoặc dùng Makefile:
```bash
make test
```

---

## 👥 Chia Sẻ Cho Đội Ngũ (Team Collaboration)

Để chia sẻ repo này lên hệ thống Git nội bộ:
```bash
git add .
git commit -m "feat: 5-tier Gemini 4 Helium routing, Fast Hands Deep Brain topologies & docs"
git push origin main
```
Thành viên khác chỉ cần `git clone`, chạy `./install.sh`, và khởi động hệ thống điều phối ngay lập tức!
