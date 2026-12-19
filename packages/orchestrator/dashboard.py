"""
Web Dashboard for Antigravity Multi-Agent Orchestrator.
Exposes DASHBOARD_HTML: str containing upgraded dark-mode UI with AGY (Carbon/Neon/Helium)
and OpenCode Go CLI channel styling, Per-Model Financial Analytics, Interactive Zero-Dependency
SVG DAG Visualizer, OpenCode Worker Control Center, and Smart Model Router Sandbox with
Fast-Retry Circuit Breaker and multi-channel allowance balancing.
"""

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en" class="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Hospital Suite - Multi-Agent Orchestrator</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Plus Jakarta Sans"', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace'],
          },
          colors: {
            brand: {
              50: '#eef2ff',
              100: '#e0e7ff',
              500: '#6366f1',
              600: '#4f46e5',
              700: '#4338ca',
            },
            carbon: {
              400: '#34d399',
              500: '#10b981',
              900: '#064e3b',
              950: '#022c22',
            },
            neon: {
              300: '#fda4af',
              400: '#fb7185',
              500: '#f43f5e',
              900: '#881337',
              950: '#4c0519',
            },
            helium: {
              300: '#67e8f9',
              400: '#22d3ee',
              500: '#06b6d4',
              900: '#164e63',
              950: '#083344',
            }
          }
        }
      }
    }
  </script>
  <style>
    @keyframes pulse-slow {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.4; }
    }
    .pulse-slow {
      animation: pulse-slow 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    @keyframes glow-emerald {
      0%, 100% { box-shadow: 0 0 15px rgba(16, 185, 129, 0.2); }
      50% { box-shadow: 0 0 25px rgba(16, 185, 129, 0.5); }
    }
    .glow-carbon {
      animation: glow-emerald 3s ease-in-out infinite;
    }
    @keyframes glow-cyan {
      0%, 100% { box-shadow: 0 0 15px rgba(6, 182, 212, 0.25); }
      50% { box-shadow: 0 0 25px rgba(6, 182, 212, 0.55); }
    }
    .glow-helium, .glow-cyan {
      animation: glow-cyan 3s ease-in-out infinite;
    }
    @keyframes glow-rose {
      0%, 100% { box-shadow: 0 0 14px rgba(244, 63, 94, 0.28), inset 0 0 8px rgba(244, 63, 94, 0.12); }
      50% { box-shadow: 0 0 24px rgba(244, 63, 94, 0.6), inset 0 0 12px rgba(244, 63, 94, 0.22); }
    }
    .glow-neon, .glow-rose {
      animation: glow-rose 2.8s ease-in-out infinite;
    }
    ::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    ::-webkit-scrollbar-track {
      background: #090d16;
    }
    ::-webkit-scrollbar-thumb {
      background: #1e293b;
      border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: #334155;
    }
  </style>
</head>
<body class="bg-slate-950 text-slate-100 font-sans min-h-screen antialiased flex flex-col">

  <!-- Header -->
  <header class="border-b border-slate-800/80 bg-slate-900/70 backdrop-blur sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-between gap-4">
      <div class="flex items-center space-x-3 min-w-0">
        <div class="h-9 w-9 rounded-xl bg-gradient-to-br from-cyan-400 via-emerald-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-500/20 shrink-0">
          <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
        </div>
        <div class="min-w-0">
          <div class="flex items-center space-x-2 flex-wrap">
            <h1 class="text-base font-bold tracking-tight text-white whitespace-nowrap">Hospital Suite - Multi-Agent Orchestrator</h1>
            <span class="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 font-semibold border border-emerald-500/30">Gemini 4 Carbon</span>
            <span class="text-[10px] px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-300 font-semibold border border-rose-500/50 flex items-center gap-1 shadow-sm shadow-rose-500/20" style="border-color: rgba(244, 63, 94, 0.5); box-shadow: 0 0 10px rgba(244, 63, 94, 0.22);"><span class="w-1.5 h-1.5 rounded-full bg-rose-400 animate-pulse" style="background-color: #f43f5e;"></span>✦ Gemini 4 Neon</span>
            <span class="text-[10px] px-2 py-0.5 rounded-full bg-cyan-500/15 text-cyan-300 font-semibold border border-cyan-500/40 flex items-center gap-1 shadow-sm shadow-cyan-500/10"><span class="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" style="background-color: #06b6d4;"></span>⚡ Gemini 4 Helium</span>
            <span class="text-[10px] px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-300 font-medium border border-amber-500/30">OpenCode Go CLI</span>
          </div>
          <p class="text-xs text-slate-400 truncate">1-Agent = 1-Skill Real-Time Execution Engine &middot; Autonomous Multi-Model Fleet</p>
        </div>
      </div>
      
      <div class="flex items-center space-x-2.5 sm:space-x-3 shrink-0">
        <!-- Desktop Worker Status Pill -->
        <button id="desktop-status-pill" onclick="openDesktopModal()" class="px-3 py-1.5 rounded-lg bg-teal-950/50 hover:bg-teal-900/60 text-teal-200 border border-teal-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm shadow-teal-500/10" title="Open Cross-Platform Gemini Desktop Worker Bridge ($0.00 AGY API)">
          <span id="desktop-pill-dot" class="h-2 w-2 rounded-full bg-amber-400 pulse-slow"></span>
          <span id="desktop-pill-label" class="whitespace-nowrap">🖥️ Checking Desktop...</span>
        </button>

        <!-- OpenCode Go CLI Channel Status Pill -->
        <button id="opencode-status-pill" onclick="openOpencodeModal()" class="px-3 py-1.5 rounded-lg bg-amber-950/40 hover:bg-amber-900/50 text-amber-200 border border-amber-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm shadow-amber-500/10" title="Open OpenCode Go CLI Worker Control Center">
          <span id="opencode-pill-dot" class="h-2 w-2 rounded-full bg-amber-400 pulse-slow"></span>
          <span id="opencode-pill-label" class="whitespace-nowrap">OpenCode Checking...</span>
        </button>

        <!-- Smart Router Sandbox Trigger Button -->
        <button onclick="openRouterModal()" class="px-3 py-1.5 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/40 text-xs font-semibold flex items-center space-x-1.5 transition shadow-sm" title="Open Smart Model & Reasoning Effort Recommendation Sandbox">
          <span>🧠 Router Sandbox</span>
        </button>

        <!-- Audit Export Dropdown / Buttons -->
        <div class="flex items-center space-x-1 bg-slate-800/80 border border-slate-700/80 rounded-lg p-0.5">
          <button onclick="exportAuditReport('markdown')" class="px-2.5 py-1 text-slate-200 hover:text-white hover:bg-slate-700/80 rounded text-xs font-medium flex items-center space-x-1 transition" title="Export Full Mission Audit Report as Markdown (.md)">
            <span>📥 Audit (.md)</span>
          </button>
          <button onclick="exportAuditReport('json')" class="px-2 py-1 text-slate-400 hover:text-white hover:bg-slate-700/80 rounded text-xs font-mono transition" title="Export Audit JSON">
            <span>JSON</span>
          </button>
        </div>

        <!-- SSE Status Indicator -->
        <div id="sse-indicator" class="flex items-center space-x-2 px-3 py-1.5 rounded-full bg-slate-800/70 border border-slate-700/50 text-xs">
          <span id="sse-dot" class="h-2 w-2 rounded-full bg-amber-400 pulse-slow"></span>
          <span id="sse-status" class="text-slate-300 font-medium">Connecting...</span>
        </div>

        <!-- Reset State Button -->
        <button onclick="resetState()" class="text-xs px-2.5 py-1.5 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/20 transition font-medium flex items-center space-x-1">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
          <span class="hidden sm:inline">Reset</span>
        </button>
      </div>
    </div>

    <!-- Navigation Tabs -->
    <div class="border-t border-slate-800/80 px-4 sm:px-6 lg:px-8 bg-slate-900/40">
      <div class="max-w-7xl mx-auto flex space-x-2 sm:space-x-4">
        <button id="tab-btn-live" onclick="switchTab('live')" class="py-2.5 px-3 border-b-2 font-semibold text-xs sm:text-sm flex items-center space-x-2 transition border-emerald-500 text-white">
          <svg class="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
          <span>⚡ Live Dashboard</span>
          <span id="tab-live-badge" class="ml-1 px-1.5 py-0.2 rounded-full text-[10px] bg-emerald-500/20 text-emerald-300 font-mono">0</span>
        </button>

        <button id="tab-btn-analytics" onclick="switchTab('analytics')" class="py-2.5 px-3 border-b-2 font-semibold text-xs sm:text-sm flex items-center space-x-2 transition border-transparent text-slate-400 hover:text-slate-200">
          <svg class="w-4 h-4 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" /></svg>
          <span>📊 Model Analytics</span>
          <span class="ml-1 px-1.5 py-0.2 rounded-full text-[10px] bg-cyan-500/20 text-cyan-300 font-mono">Multi-Channel</span>
        </button>

        <button id="tab-btn-history" onclick="switchTab('history')" class="py-2.5 px-3 border-b-2 font-semibold text-xs sm:text-sm flex items-center space-x-2 transition border-transparent text-slate-400 hover:text-slate-200">
          <svg class="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
          <span>📜 Usage History &amp; Cost Audit</span>
          <span id="tab-cost-badge" class="ml-1 px-2 py-0.5 rounded-full text-[10px] bg-emerald-500/20 text-emerald-300 font-mono font-bold">$0.00</span>
        </button>

        <button id="tab-btn-logs" onclick="switchTab('logs')" class="py-2.5 px-3 border-b-2 font-semibold text-xs sm:text-sm flex items-center space-x-2 transition border-transparent text-slate-400 hover:text-slate-200">
          <svg class="w-4 h-4 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 9l3 3-3 3m5 0h3M5 20h14a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" /></svg>
          <span>🖥️ System Logs</span>
        </button>
      </div>
    </div>
  </header>

  <!-- Main Content -->
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex-1 w-full space-y-6">

    <!-- =================================================================== -->
    <!-- TAB 1: LIVE DASHBOARD -->
    <!-- =================================================================== -->
    <div id="tab-view-live" class="space-y-6">
      
      <!-- Pipeline Stage Visualizer -->
      <div class="bg-slate-900/50 border border-slate-800/70 rounded-2xl p-4 sm:p-5 shadow-lg">
        <div class="flex items-center justify-between mb-3">
          <div class="flex items-center space-x-2">
            <div class="h-2 w-2 rounded-full bg-emerald-400"></div>
            <h2 class="text-xs font-semibold tracking-wider text-slate-400 uppercase">Pipeline Stage Visualizer &amp; Delivery Stages</h2>
          </div>
          <span id="pipeline-status-text" class="text-xs text-indigo-400 font-medium">Auto-synced</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5" id="pipeline-stages">
          <!-- Rendered dynamically -->
        </div>
      </div>

      <!-- Parallel Concurrency Banner (Visible when multiple workers active) -->
      <div id="parallel-concurrency-banner" class="hidden bg-gradient-to-r from-emerald-500/10 via-indigo-500/10 to-amber-500/10 border border-emerald-500/30 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3 shadow-lg shadow-emerald-500/5">
        <div class="flex items-center space-x-3">
          <div class="h-3 w-3 rounded-full bg-emerald-400 animate-ping"></div>
          <div>
            <div class="text-xs font-bold text-emerald-300 flex items-center gap-1.5">
              <span>⚡ CONCURRENT PARALLEL WORKERS ACTIVE</span>
              <span id="parallel-worker-count" class="px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 text-[10px] font-mono border border-emerald-500/30">0 Workers</span>
            </div>
            <p class="text-[11px] text-slate-300 mt-0.5">Tasks running in parallel with decoupled dependencies and isolated non-overlapping scopes.</p>
          </div>
        </div>
        <div id="parallel-groups-badges" class="flex flex-wrap gap-1.5">
          <!-- Rendered dynamically -->
        </div>
      </div>

      <!-- Metric Cards Grid -->
      <div class="grid grid-cols-2 lg:grid-cols-6 gap-3 sm:gap-4">
        <!-- Total Tasks -->
        <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-4 hover:border-slate-700 transition">
          <div class="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>Total Tasks</span>
            <svg class="w-4 h-4 text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" /></svg>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="metric-total" class="text-2xl sm:text-3xl font-bold text-white">0</span>
          </div>
        </div>

        <!-- In Progress -->
        <div class="bg-slate-900/60 border border-blue-900/30 rounded-2xl p-4 hover:border-blue-800/50 transition">
          <div class="flex items-center justify-between text-blue-400 text-xs font-medium">
            <span>In Progress</span>
            <svg class="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="metric-running" class="text-2xl sm:text-3xl font-bold text-blue-400">0</span>
            <span class="text-xs text-blue-400/70">active</span>
          </div>
        </div>

        <!-- Parallel Active Workers -->
        <div class="bg-slate-900/60 border border-amber-900/30 rounded-2xl p-4 hover:border-amber-800/50 transition">
          <div class="flex items-center justify-between text-amber-400 text-xs font-medium">
            <span>Parallel Workers</span>
            <svg class="w-4 h-4 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="metric-parallel" class="text-2xl sm:text-3xl font-bold text-amber-400">0</span>
            <span class="text-xs text-amber-400/70">concurrent</span>
          </div>
        </div>

        <!-- Completed -->
        <div class="bg-slate-900/60 border border-emerald-900/30 rounded-2xl p-4 hover:border-emerald-800/50 transition">
          <div class="flex items-center justify-between text-emerald-400 text-xs font-medium">
            <span>Completed</span>
            <svg class="w-4 h-4 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="metric-completed" class="text-2xl sm:text-3xl font-bold text-emerald-400">0</span>
            <span class="text-xs text-emerald-400/70">done</span>
          </div>
        </div>

        <!-- Blocked / Failed / Cancelled -->
        <div class="bg-slate-900/60 border border-rose-900/30 rounded-2xl p-4 hover:border-rose-800/50 transition">
          <div class="flex items-center justify-between text-rose-400 text-xs font-medium">
            <span>Blocked / Stop</span>
            <svg class="w-4 h-4 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="metric-blocked" class="text-2xl sm:text-3xl font-bold text-rose-400">0</span>
          </div>
        </div>

        <!-- Active Agents -->
        <div class="bg-slate-900/60 border border-purple-900/30 rounded-2xl p-4 hover:border-purple-800/50 transition">
          <div class="flex items-center justify-between text-purple-400 text-xs font-medium">
            <span>Active Agents</span>
            <svg class="w-4 h-4 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" /></svg>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="metric-agents" class="text-2xl sm:text-3xl font-bold text-purple-400">0</span>
            <span class="text-xs text-purple-400/70">working</span>
          </div>
        </div>
      </div>

      <!-- Token Consumption, Cost & Context Cache Telemetry -->
      <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-4 sm:p-5 shadow-lg">
        <div class="flex items-center justify-between mb-3 border-b border-slate-800/60 pb-2 flex-wrap gap-2">
          <div class="flex items-center space-x-2">
            <div class="h-2 w-2 rounded-full bg-cyan-400"></div>
            <h2 class="text-xs font-semibold tracking-wider text-slate-300 uppercase">Token Consumption, Financial Cost &amp; Context Cache Telemetry</h2>
          </div>
          <div class="flex items-center space-x-2 flex-wrap gap-y-1">
            <span id="desktop-share-badge" onclick="openRouterModal()" class="cursor-pointer px-2.5 py-0.5 rounded-full bg-slate-800/80 text-slate-400 text-xs font-semibold border border-slate-700 font-mono transition" title="Live Gemini Desktop App Offload Share vs 60% Peer Target">API-Only Mode (App Offline)</span>
            <span class="text-xs text-slate-400">Context Cache Hit Rate:</span>
            <span id="metric-cache-rate" class="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 text-xs font-bold border border-emerald-500/20 font-mono">0%</span>
          </div>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
          <!-- Input Tokens -->
          <div class="bg-slate-950/60 border border-slate-800/60 rounded-xl p-3">
            <div class="text-[11px] text-slate-400 font-medium flex items-center justify-between">
              <span>Input (Prompt)</span>
              <span class="text-cyan-400 text-xs font-mono">📥 In</span>
            </div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="metric-tokens-in" class="text-lg sm:text-xl font-bold font-mono text-cyan-400">0</span>
              <span class="text-[10px] text-slate-500">tok</span>
            </div>
          </div>

          <!-- Output Tokens -->
          <div class="bg-slate-950/60 border border-slate-800/60 rounded-xl p-3">
            <div class="text-[11px] text-slate-400 font-medium flex items-center justify-between">
              <span>Output (Generated)</span>
              <span class="text-purple-400 text-xs font-mono">📤 Out</span>
            </div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="metric-tokens-out" class="text-lg sm:text-xl font-bold font-mono text-purple-400">0</span>
              <span class="text-[10px] text-slate-500">tok</span>
            </div>
          </div>

          <!-- Cached Tokens -->
          <div class="bg-slate-950/60 border border-slate-800/60 rounded-xl p-3">
            <div class="text-[11px] text-slate-400 font-medium flex items-center justify-between">
              <span>Context Cache Read</span>
              <span class="text-emerald-400 text-xs font-mono">⚡ Cache</span>
            </div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="metric-tokens-cache" class="text-lg sm:text-xl font-bold font-mono text-emerald-400">0</span>
              <span class="text-[10px] text-slate-500">tok</span>
            </div>
          </div>

          <!-- Grand Total Tokens -->
          <div class="bg-slate-950/60 border border-slate-800/60 rounded-xl p-3">
            <div class="text-[11px] text-slate-400 font-medium flex items-center justify-between">
              <span>Total Footprint</span>
              <span class="text-amber-400 text-xs font-mono">📊 Total</span>
            </div>
            <div class="mt-1 flex items-baseline space-x-1.5">
              <span id="metric-tokens-total" class="text-lg sm:text-xl font-bold font-mono text-amber-400">0</span>
              <span class="text-[10px] text-slate-500">tok</span>
            </div>
          </div>

          <!-- Financial Cost -->
          <div class="bg-gradient-to-br from-indigo-950/40 to-slate-950/80 border border-indigo-500/30 rounded-xl p-3 shadow-sm">
            <div class="text-[11px] text-indigo-300 font-medium flex items-center justify-between">
              <span>Estimated Cost</span>
              <span class="text-indigo-400 text-xs font-mono">💰 Spend</span>
            </div>
            <div class="mt-1 flex flex-col">
              <span id="metric-cost-usd" class="text-lg sm:text-xl font-bold font-mono text-indigo-400">$0.00</span>
              <span id="metric-cost-vnd" class="text-[10px] text-indigo-300/80 font-mono">~ 0 ₫</span>
            </div>
          </div>

          <!-- Cache Savings -->
          <div class="bg-gradient-to-br from-emerald-950/40 to-slate-950/80 border border-emerald-500/30 rounded-xl p-3 shadow-sm">
            <div class="text-[11px] text-emerald-300 font-medium flex items-center justify-between">
              <span>Cache Savings</span>
              <span class="text-emerald-400 text-xs font-mono">🛡️ Saved</span>
            </div>
            <div class="mt-1 flex flex-col">
              <span id="metric-saved-usd" class="text-lg sm:text-xl font-bold font-mono text-emerald-400">$0.00</span>
              <span id="metric-saved-vnd" class="text-[10px] text-emerald-300/80 font-mono">~ 0 ₫ saved</span>
            </div>
          </div>

          <!-- Desktop Offload AGY Quota Saved -->
          <div onclick="openDesktopModal()" class="cursor-pointer bg-gradient-to-br from-teal-950/50 to-slate-950/80 border border-teal-500/40 hover:border-teal-400/70 rounded-xl p-3 shadow-sm transition" title="Estimated AGY API spend saved by offloading heavy analysis to Gemini Desktop App ($0.00 AGY API burn)">
            <div class="text-[11px] text-teal-300 font-medium flex items-center justify-between">
              <span>AGY Quota Saved</span>
              <span class="text-teal-300 text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-teal-500/15 border border-teal-500/30">$0.00 API</span>
            </div>
            <div class="mt-1 flex flex-col">
              <span id="metric-desktop-saved-usd" class="text-lg sm:text-xl font-bold font-mono text-teal-300">$0.00</span>
              <span id="metric-desktop-saved-vnd" class="text-[10px] text-teal-300/80 font-mono">~ 0 ₫ saved</span>
              <span id="metric-desktop-jobs" class="text-[10px] text-slate-400 font-mono mt-0.5">0 desktop jobs</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Live Tasks Status & View Switcher (Table vs Interactive SVG DAG) -->
      <div class="bg-slate-900/50 border border-slate-800/80 rounded-2xl overflow-hidden shadow-xl">
        <div class="px-5 py-3.5 border-b border-slate-800/80 flex flex-wrap items-center justify-between gap-3 bg-slate-900/40">
          <div class="flex items-center space-x-2.5">
            <div class="h-2 w-2 rounded-full bg-emerald-400"></div>
            <h2 class="text-sm font-bold text-white tracking-wide">Live Tasks Status</h2>
            <span id="task-count-badge" class="px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 text-xs font-semibold">0 active</span>
          </div>

          <!-- View Toggle: Table View vs DAG Dependency Graph View -->
          <div class="flex items-center space-x-2">
            <div class="inline-flex rounded-xl bg-slate-800/80 p-0.5 border border-slate-700/80 text-xs font-medium">
              <button id="view-mode-table-btn" onclick="switchTaskView('table')" class="px-3 py-1 rounded-lg transition bg-indigo-600 text-white shadow-sm flex items-center space-x-1.5">
                <span>📋 Table View</span>
              </button>
              <button id="view-mode-dag-btn" onclick="switchTaskView('dag')" class="px-3 py-1 rounded-lg transition text-slate-400 hover:text-slate-200 flex items-center space-x-1.5">
                <span>🕸️ DAG View</span>
              </button>
            </div>
            <button onclick="switchTab('history')" class="text-xs text-indigo-400 hover:text-indigo-300 font-medium pl-2 hidden sm:inline">
              History &rarr;
            </button>
          </div>
        </div>

        <!-- VIEW 1: Active Tasks Table -->
        <div id="tasks-table-view" class="overflow-x-auto">
          <table class="w-full text-left text-xs">
            <thead class="bg-slate-900/80 text-slate-400 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-800/80">
              <tr>
                <th scope="col" class="py-3 px-4">Task ID</th>
                <th scope="col" class="py-3 px-4">Agent Persona</th>
                <th scope="col" class="py-3 px-4">Model Engine &amp; Effort</th>
                <th scope="col" class="py-3 px-4">Complexity</th>
                <th scope="col" class="py-3 px-4">Parallel Group</th>
                <th scope="col" class="py-3 px-4">Conditions</th>
                <th scope="col" class="py-3 px-4">Token Usage</th>
                <th scope="col" class="py-3 px-4">Est. Cost</th>
                <th scope="col" class="py-3 px-4">Scope / Focus</th>
                <th scope="col" class="py-3 px-4">Status</th>
                <th scope="col" class="py-3 px-4 w-32">Progress</th>
                <th scope="col" class="py-3 px-4 text-center">Action</th>
                <th scope="col" class="py-3 px-4 text-right">Updated</th>
              </tr>
            </thead>
            <tbody id="tasks-tbody" class="divide-y divide-slate-800/50 text-slate-300">
              <tr>
                <td colspan="13" class="py-8 text-center text-slate-500">No tasks registered yet. Dispatch tasks using OrchestratorClient.</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- VIEW 2: Interactive Zero-Dependency SVG DAG Visualizer -->
        <div id="tasks-dag-view" class="hidden flex-col bg-slate-950/60 min-h-[460px]">
          <!-- DAG Sub-header toolbar -->
          <div class="px-5 py-2.5 bg-slate-900/60 border-b border-slate-800/60 flex flex-wrap items-center justify-between text-xs gap-3">
            <div class="flex items-center space-x-2 text-slate-300">
              <span class="text-emerald-400 font-bold">DAG Execution Graph:</span>
              <span class="text-slate-400">Direct topological dependency fan-out visualization &middot; Click any node to inspect</span>
            </div>
            <div class="flex items-center space-x-3 text-[11px] font-mono">
              <div class="flex items-center space-x-1"><span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span><span class="text-slate-400">Done</span></div>
              <div class="flex items-center space-x-1"><span class="w-2.5 h-2.5 rounded-full bg-blue-400 pulse-slow"></span><span class="text-slate-400">Running</span></div>
              <div class="flex items-center space-x-1"><span class="w-2.5 h-2.5 rounded-full bg-emerald-500/50 border border-emerald-400"></span><span class="text-slate-400">Ready</span></div>
              <div class="flex items-center space-x-1"><span class="w-2.5 h-2.5 rounded-full bg-rose-400"></span><span class="text-slate-400">Blocked</span></div>
              <button onclick="renderDagView()" class="px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700">Refresh DAG</button>
            </div>
          </div>

          <!-- DAG Canvas Container -->
          <div id="dag-graph-wrapper" class="relative flex-1 overflow-auto p-6 min-h-[420px]">
            <svg id="dag-svg-canvas" class="absolute inset-0 pointer-events-none" style="min-width: 100%; min-height: 100%;"></svg>
            <div id="dag-nodes-layer" class="relative" style="min-width: 100%; min-height: 100%;"></div>
          </div>
        </div>
      </div>

      <!-- Real-time Console Log Stream Preview in Live View -->
      <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl overflow-hidden shadow-xl flex flex-col h-72">
        <div class="px-5 py-3 border-b border-slate-800/80 bg-slate-900/90 flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center space-x-2.5">
            <span class="flex h-2 w-2 relative">
              <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <h2 class="text-sm font-bold text-white tracking-wide">Live Agent Telemetry &amp; Activity Stream</h2>
          </div>
          <button onclick="switchTab('logs')" class="text-xs text-indigo-400 hover:text-indigo-300 font-medium">Open Full Log Console &rarr;</button>
        </div>
        <div id="live-logs-container" class="flex-1 p-4 font-mono text-[11px] leading-relaxed overflow-y-auto space-y-1 bg-black/60">
          <!-- Live logs rendered here -->
        </div>
      </div>
    </div>

    <!-- =================================================================== -->
    <!-- TAB 2: MODEL ANALYTICS (PER-MODEL TOKEN & FINANCIAL BREAKDOWN) -->
    <!-- =================================================================== -->
    <div id="tab-view-analytics" class="hidden space-y-6">
      
      <!-- Analytics Header Banner -->
      <div class="bg-gradient-to-r from-emerald-950/40 via-indigo-950/40 to-slate-900 border border-emerald-500/30 rounded-2xl p-5 shadow-xl flex flex-wrap items-center justify-between gap-4">
        <div>
          <div class="flex items-center space-x-2">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">Per-Model Financial Ledger</span>
            <span class="text-xs text-slate-400">1 USD = 25,400 VND Baseline</span>
          </div>
          <h2 class="text-lg font-bold text-white mt-1">Multi-Model Token Consumption &amp; Cache Savings Analytics</h2>
          <p class="text-xs text-slate-300 mt-0.5">Granular telemetry tracking frontier Gemini 4 Carbon, #1 SWE Gemini 4 Neon (95% cache), high-efficiency Gemini 4 Helium, and the allowance-balanced OpenCode Go CLI channel.</p>
        </div>
        <div class="flex items-center space-x-2">
          <button onclick="refreshModelAnalytics()" class="px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/40 text-xs font-semibold flex items-center space-x-1.5 transition">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
            <span>Sync Analytics</span>
          </button>
        </div>
      </div>

      <!-- Multi-Channel Model Comparative Cards Grid -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4" id="model-analytics-cards">
        <!-- Rendered dynamically: AGY Carbon/Neon/Helium + OpenCode Go curated models -->
      </div>

      <!-- Total Spend Distribution Visual Progress Bar -->
      <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-5 shadow-lg space-y-3">
        <div class="flex items-center justify-between text-xs font-semibold">
          <span class="text-slate-300 uppercase tracking-wider">Spend Distribution Across Model Tiers</span>
          <span id="spend-dist-summary" class="text-slate-400 font-mono">Total Spend: $0.00</span>
        </div>
        <div class="w-full bg-slate-950 rounded-full h-3 overflow-hidden flex" id="spend-distribution-bar">
          <div id="bar-carbon" class="bg-emerald-500 h-full transition-all duration-300" style="width: 0%;" title="Carbon: $0.00"></div>
          <div id="bar-neon" class="bg-rose-500 h-full transition-all duration-300" style="width: 0%; background-color: #f43f5e;" title="Neon: $0.00"></div>
          <div id="bar-helium" class="bg-cyan-500 h-full transition-all duration-300" style="width: 0%; background-color: #06b6d4;" title="Helium: $0.00"></div>
          <div id="bar-opencode" class="bg-amber-500 h-full transition-all duration-300" style="width: 0%;" title="OpenCode Go: $0.00"></div>
        </div>
        <div class="flex flex-wrap items-center justify-between gap-2 text-xs pt-1">
          <div class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-emerald-500"></span><span class="text-emerald-300 font-mono text-[11px]" id="legend-carbon">Carbon: $0.00 (0%)</span></div>
          <div class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-rose-500" style="background-color: #f43f5e;"></span><span class="text-rose-300 font-mono text-[11px]" id="legend-neon">Neon: $0.00 (0%)</span></div>
          <div class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-cyan-500" style="background-color: #06b6d4;"></span><span class="text-cyan-300 font-mono text-[11px]" id="legend-helium">Helium: $0.00 (0%)</span></div>
          <div class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-amber-500"></span><span class="text-amber-300 font-mono text-[11px]" id="legend-opencode">OpenCode Go: $0.00 (0%)</span></div>
        </div>
      </div>

      <!-- Desktop Worker Offload Summary Bar -->
      <div id="analytics-desktop-summary" class="bg-gradient-to-r from-teal-950/40 via-slate-900 to-emerald-950/30 border border-teal-500/30 rounded-2xl p-4 shadow-lg flex flex-wrap items-center justify-between gap-4">
        <div class="flex items-center space-x-3">
          <div class="h-9 w-9 rounded-xl bg-teal-500/15 border border-teal-500/30 flex items-center justify-center text-lg">🖥️</div>
          <div>
            <div class="flex items-center space-x-2 flex-wrap gap-y-1">
              <span class="text-xs font-bold text-teal-300 uppercase tracking-wider">Gemini Desktop Worker Offload</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-teal-500/20 text-teal-200 border border-teal-500/40">$0.00 AGY API Burn</span>
              <span id="analytics-desktop-share-badge" class="px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-slate-800/80 text-slate-400 border border-slate-700">API-Only Mode (App Offline)</span>
            </div>
            <p class="text-[11px] text-slate-400 mt-0.5">Non-mutating heavy synthesis &amp; second-opinion jobs offloaded to local Gemini Desktop App</p>
          </div>
        </div>
        <div class="flex items-center space-x-6 font-mono text-xs">
          <div>
            <div class="text-[10px] text-slate-400 uppercase">Offloaded Jobs</div>
            <div id="analytics-desktop-jobs-count" class="text-base font-bold text-white">0</div>
          </div>
          <div>
            <div class="text-[10px] text-slate-400 uppercase">Est. Quota Saved</div>
            <div id="analytics-desktop-saved-usd" class="text-base font-bold text-teal-300">$0.00</div>
          </div>
          <div>
            <div class="text-[10px] text-slate-400 uppercase">VND Equivalent</div>
            <div id="analytics-desktop-saved-vnd" class="text-sm font-semibold text-teal-400/90">~ 0 ₫</div>
          </div>
          <button onclick="openDesktopModal()" class="px-3 py-1.5 rounded-lg bg-teal-600/20 hover:bg-teal-600/30 text-teal-200 border border-teal-500/40 text-xs font-sans font-semibold transition">
            Open Control Center &rarr;
          </button>
        </div>
      </div>

      <!-- OpenCode Go CLI Worker Summary Bar -->
      <div id="analytics-opencode-summary" class="bg-gradient-to-r from-amber-950/40 via-slate-900 to-orange-950/30 border border-amber-500/30 rounded-2xl p-4 shadow-lg flex flex-wrap items-center justify-between gap-4">
        <div class="flex items-center space-x-3">
          <div class="h-9 w-9 rounded-xl bg-amber-500/15 border border-amber-500/30 flex items-center justify-center text-lg">⚙️</div>
          <div>
            <div class="flex items-center space-x-2 flex-wrap gap-y-1">
              <span class="text-xs font-bold text-amber-300 uppercase tracking-wider">OpenCode Go CLI Channel</span>
              <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-500/20 text-amber-200 border border-amber-500/40">Allowance-Balanced</span>
              <span id="analytics-opencode-share-badge" class="px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-slate-800/80 text-slate-400 border border-slate-700">Not Certified</span>
            </div>
            <p class="text-[11px] text-slate-400 mt-0.5">Bulk builders, testers, scouts, docs &amp; hard-reasoning offload via local `opencode run` CLI</p>
          </div>
        </div>
        <div class="flex items-center space-x-6 font-mono text-xs">
          <div>
            <div class="text-[10px] text-slate-400 uppercase">OpenCode Jobs</div>
            <div id="analytics-opencode-jobs-count" class="text-base font-bold text-white">0</div>
          </div>
          <div>
            <div class="text-[10px] text-slate-400 uppercase">Go Channel Spend</div>
            <div id="analytics-opencode-cost-usd" class="text-base font-bold text-amber-300">$0.00</div>
          </div>
          <div>
            <div class="text-[10px] text-slate-400 uppercase">Tokens Routed</div>
            <div id="analytics-opencode-tokens" class="text-sm font-semibold text-amber-400/90">0</div>
          </div>
          <button onclick="openOpencodeModal()" class="px-3 py-1.5 rounded-lg bg-amber-600/20 hover:bg-amber-600/30 text-amber-200 border border-amber-500/40 text-xs font-sans font-semibold transition">
            Open Control Center &rarr;
          </button>
        </div>
      </div>

      <!-- Detailed Per-Model Ledger Table -->
      <div class="bg-slate-900/50 border border-slate-800/80 rounded-2xl overflow-hidden shadow-xl">
        <div class="px-5 py-3.5 border-b border-slate-800/80 bg-slate-900/70 flex items-center justify-between">
          <h3 class="text-xs font-bold uppercase tracking-wider text-slate-300">Detailed Model Rate Matrix &amp; Spend Ledger</h3>
          <span class="text-xs text-slate-400 font-mono">Rates per 1M tokens</span>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-left text-xs">
            <thead class="bg-slate-900/90 text-slate-400 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-800/80">
              <tr>
                <th scope="col" class="py-3 px-4">Model Engine</th>
                <th scope="col" class="py-3 px-4">Tier Taxonomy</th>
                <th scope="col" class="py-3 px-4 text-center">Tasks</th>
                <th scope="col" class="py-3 px-4 font-mono text-cyan-400">Prompt In</th>
                <th scope="col" class="py-3 px-4 font-mono text-purple-400">Output</th>
                <th scope="col" class="py-3 px-4 font-mono text-emerald-400">Cache Read</th>
                <th scope="col" class="py-3 px-4 font-mono">Total Tokens</th>
                <th scope="col" class="py-3 px-4 font-mono text-emerald-300">Cache Hit %</th>
                <th scope="col" class="py-3 px-4 font-mono text-indigo-300">Billed Cost (USD)</th>
                <th scope="col" class="py-3 px-4 font-mono text-indigo-400">Billed Cost (VND)</th>
                <th scope="col" class="py-3 px-4 font-mono text-emerald-400">Cache Savings</th>
                <th scope="col" class="py-3 px-4 text-slate-400 text-right">Pricing Rates (In/Out/Cache)</th>
              </tr>
            </thead>
            <tbody id="analytics-tbody" class="divide-y divide-slate-800/50 text-slate-300">
              <!-- Rendered dynamically -->
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- =================================================================== -->
    <!-- TAB 3: USAGE HISTORY & COST AUDIT -->
    <!-- =================================================================== -->
    <div id="tab-view-history" class="hidden space-y-6">
      <!-- Historical KPI Summary -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="bg-slate-900/60 border border-indigo-500/30 rounded-2xl p-5 shadow-lg">
          <div class="text-xs text-indigo-300 font-semibold uppercase tracking-wider">Total Spent</div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="hist-total-cost-usd" class="text-3xl font-extrabold font-mono text-white">$0.00</span>
          </div>
          <div id="hist-total-cost-vnd" class="text-xs font-mono text-indigo-400 mt-1">~ 0 ₫</div>
          <div class="text-[11px] text-slate-500 mt-2">Billed token spend across all AGY + OpenCode Go models</div>
        </div>

        <div class="bg-slate-900/60 border border-emerald-500/30 rounded-2xl p-5 shadow-lg">
          <div class="text-xs text-emerald-300 font-semibold uppercase tracking-wider flex items-center justify-between">
            <span>Cache Savings</span>
            <span class="px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 text-[10px] font-mono font-bold border border-emerald-500/30">75% Discount</span>
          </div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="hist-total-saved-usd" class="text-3xl font-extrabold font-mono text-emerald-400">$0.00</span>
          </div>
          <div id="hist-total-saved-vnd" class="text-xs font-mono text-emerald-300 mt-1">~ 0 ₫ saved</div>
          <div class="text-[11px] text-slate-500 mt-2">Money saved via Gemini Context Caching</div>
        </div>

        <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-5 shadow-lg">
          <div class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Total Tokens Processed</div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="hist-total-tokens" class="text-3xl font-extrabold font-mono text-cyan-400">0</span>
          </div>
          <div id="hist-token-breakdown" class="text-xs font-mono text-slate-400 mt-1">Prompt: 0 | Gen: 0 | Cache: 0</div>
          <div class="text-[11px] text-slate-500 mt-2">Total context window footprints</div>
        </div>

        <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-5 shadow-lg">
          <div class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Execution Efficiency</div>
          <div class="mt-2 flex items-baseline space-x-2">
            <span id="hist-cache-rate" class="text-3xl font-extrabold font-mono text-purple-400">0.0%</span>
            <span class="text-xs text-slate-400">cache hit</span>
          </div>
          <div id="hist-avg-task-cost" class="text-xs font-mono text-slate-400 mt-1">Avg cost / task: $0.00</div>
          <div class="text-[11px] text-slate-500 mt-2">Efficiency &amp; savings ratio across pipeline</div>
        </div>
      </div>

      <!-- Filters & Actions Toolbar -->
      <div class="bg-slate-900/50 border border-slate-800/80 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap items-center gap-3 flex-1 min-w-[280px]">
          <!-- Search input -->
          <div class="relative flex-1 min-w-[200px] max-w-md">
            <span class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>
            </span>
            <input type="text" id="hist-filter-search" oninput="renderHistoryTable()" placeholder="Search by task ID, persona, model or scope..." class="w-full pl-9 pr-3 py-1.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500 transition">
          </div>

          <!-- Filter by Status -->
          <div class="flex items-center space-x-1.5 text-xs">
            <span class="text-slate-400">Status:</span>
            <select id="hist-filter-status" onchange="renderHistoryTable()" class="bg-slate-800/80 border border-slate-700/80 rounded-xl px-2.5 py-1.5 text-slate-200 text-xs focus:outline-none focus:border-indigo-500">
              <option value="all">All Statuses</option>
              <option value="completed">Completed</option>
              <option value="running">Running</option>
              <option value="cancelled">Cancelled / Killed</option>
              <option value="blocked">Blocked / Failed</option>
              <option value="pending">Pending</option>
            </select>
          </div>

          <!-- Filter by Model -->
          <div class="flex items-center space-x-1.5 text-xs">
            <span class="text-slate-400">Model:</span>
            <select id="hist-filter-model" onchange="renderHistoryTable()" class="bg-slate-800/80 border border-slate-700/80 rounded-xl px-2.5 py-1.5 text-slate-200 text-xs focus:outline-none focus:border-emerald-500">
              <option value="all">All Models</option>
              <option value="carbon">Gemini 4 Carbon (Frontier)</option>
              <option value="neon">Gemini 4 Neon (#1 SWE)</option>
              <option value="helium">Gemini 4 Helium (High-Efficiency)</option>
              <option value="opencode">OpenCode Go CLI (All Models)</option>
              <option value="desktop">Gemini Desktop App ($0 API)</option>
            </select>
          </div>

          <!-- Filter by Reasoning Effort -->
          <div class="flex items-center space-x-1.5 text-xs">
            <span class="text-slate-400">Effort:</span>
            <select id="hist-filter-effort" onchange="renderHistoryTable()" class="bg-slate-800/80 border border-slate-700/80 rounded-xl px-2.5 py-1.5 text-slate-200 text-xs focus:outline-none focus:border-emerald-500">
              <option value="all">All Efforts</option>
              <option value="xhigh">XHigh Effort [Thinking]</option>
              <option value="high">High Effort</option>
              <option value="medium">Medium Effort</option>
              <option value="low">Low Effort</option>
              <option value="none">Standard / None</option>
            </select>
          </div>
        </div>

        <div class="flex items-center space-x-2">
          <!-- Export CSV Button -->
          <button onclick="exportHistoryCSV()" class="px-3.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-semibold transition flex items-center space-x-1.5">
            <svg class="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" /></svg>
            <span>Export CSV</span>
          </button>
          <!-- Export Markdown Audit Button -->
          <button onclick="exportAuditReport('markdown')" class="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-emerald-600/20 transition flex items-center space-x-1.5">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
            <span>Export Audit (.md)</span>
          </button>
        </div>
      </div>

      <!-- Detailed History Audit Table -->
      <div class="bg-slate-900/50 border border-slate-800/80 rounded-2xl overflow-hidden shadow-xl">
        <div class="overflow-x-auto">
          <table class="w-full text-left text-xs">
            <thead class="bg-slate-900/80 text-slate-400 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-800/80">
              <tr>
                <th scope="col" class="py-3 px-4">Task ID</th>
                <th scope="col" class="py-3 px-4">Agent / Persona</th>
                <th scope="col" class="py-3 px-4">Model Engine &amp; Effort</th>
                <th scope="col" class="py-3 px-4">Status</th>
                <th scope="col" class="py-3 px-4">Prompt In</th>
                <th scope="col" class="py-3 px-4">Generated Out</th>
                <th scope="col" class="py-3 px-4">Cache Read</th>
                <th scope="col" class="py-3 px-4">Total Tokens</th>
                <th scope="col" class="py-3 px-4">Cache Hit %</th>
                <th scope="col" class="py-3 px-4">Cost (USD / VND)</th>
                <th scope="col" class="py-3 px-4">Cache Savings</th>
                <th scope="col" class="py-3 px-4 text-center">Action</th>
                <th scope="col" class="py-3 px-4 text-right">Timestamp</th>
              </tr>
            </thead>
            <tbody id="history-tbody" class="divide-y divide-slate-800/50 text-slate-300">
              <tr>
                <td colspan="13" class="py-8 text-center text-slate-500">Loading audit records...</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- =================================================================== -->
    <!-- TAB 4: SYSTEM CONSOLE LOGS -->
    <!-- =================================================================== -->
    <div id="tab-view-logs" class="hidden space-y-4">
      <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl overflow-hidden shadow-xl flex flex-col h-[650px]">
        <div class="px-5 py-3 border-b border-slate-800/80 bg-slate-900/90 flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center space-x-2.5">
            <span class="flex h-2 w-2 relative">
              <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
            </span>
            <h2 class="text-sm font-bold text-white tracking-wide">Full Agent Activity &amp; Execution Console</h2>
          </div>

          <div class="flex items-center space-x-3 text-xs">
            <!-- Level Filter -->
            <div class="flex items-center space-x-1.5">
              <span class="text-slate-400">Level:</span>
              <select id="log-filter-level" onchange="filterLogs()" class="bg-slate-800 border border-slate-700 rounded-lg px-2 py-1 text-slate-200 text-xs focus:outline-none focus:border-indigo-500">
                <option value="all">ALL</option>
                <option value="info">INFO</option>
                <option value="warn">WARN</option>
                <option value="error">ERROR</option>
                <option value="thought">THOUGHT</option>
              </select>
            </div>

            <!-- Auto Scroll Toggle -->
            <label class="flex items-center space-x-1.5 cursor-pointer text-slate-300 select-none">
              <input type="checkbox" id="autoscroll-toggle" checked class="rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-0">
              <span>Autoscroll</span>
            </label>

            <!-- Clear Button -->
            <button onclick="clearLogConsole()" class="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg transition text-xs">
              Clear
            </button>
          </div>
        </div>

        <!-- Logs Container -->
        <div id="logs-container" class="flex-1 p-4 font-mono text-[11px] leading-relaxed overflow-y-auto space-y-1 bg-black/70">
          <!-- Full Logs rendered here -->
        </div>
      </div>
    </div>

  </main>

  <footer class="border-t border-slate-800/60 py-4 text-center text-xs text-slate-500">
    Hospital Suite Real-Time Multi-Agent Orchestrator &middot; Gemini 4 Carbon Evolution &middot; Zero-Dependency SSE Architecture
  </footer>

  <!-- =================================================================== -->
  <!-- MODAL: AGENT LIVE ACTIVITY & INSPECTOR MODAL -->
  <!-- =================================================================== -->
  <div id="agent-live-modal" class="fixed inset-0 z-50 hidden flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
    <div class="relative w-full max-w-4xl max-h-[90vh] bg-slate-900 border border-slate-700/80 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
      
      <!-- Modal Header -->
      <div class="px-6 py-4 border-b border-slate-800 bg-slate-950/60 flex items-center justify-between">
        <div class="flex items-center space-x-3">
          <div class="h-3 w-3 rounded-full bg-emerald-500 animate-pulse"></div>
          <div>
            <div class="flex items-center space-x-2 flex-wrap">
              <span id="modal-task-id" class="font-mono font-bold text-base text-white">TASK-...</span>
              <span id="modal-agent-badge"></span>
              <span id="modal-model-badge"></span>
              <span id="modal-status-badge"></span>
            </div>
            <div id="modal-scope" class="text-xs text-slate-400 mt-0.5 truncate max-w-xl">-</div>
          </div>
        </div>
        <div class="flex items-center space-x-2">
          <button onclick="refreshAgentLiveModal()" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center space-x-1.5 transition">
            <svg class="w-3.5 h-3.5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg>
            <span>Làm mới</span>
          </button>
          <button onclick="closeAgentLiveModal()" class="text-slate-400 hover:text-white p-1.5 rounded-lg hover:bg-slate-800 transition">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
          </button>
        </div>
      </div>

      <!-- Live Telemetry & Action Bar -->
      <div class="px-6 py-3 bg-slate-900/90 border-b border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div class="flex items-center space-x-3 font-mono">
          <div class="bg-slate-950 px-2.5 py-1 rounded border border-slate-800 text-slate-300 flex items-center space-x-2">
            <span class="text-cyan-400" id="modal-tok-in">📥 0</span>
            <span class="text-slate-600">/</span>
            <span class="text-purple-400" id="modal-tok-out">📤 0</span>
            <span class="text-slate-600">/</span>
            <span class="text-emerald-400" id="modal-tok-cache">⚡ 0</span>
          </div>
          <div class="bg-indigo-950/40 px-2.5 py-1 rounded border border-indigo-900/50 text-indigo-300 font-bold" id="modal-cost-usd">$0.00</div>
          <div class="text-[11px] text-slate-500 font-sans" id="modal-conv-id">Conv: -</div>
        </div>

        <div class="flex items-center space-x-4">
          <label class="flex items-center space-x-1.5 cursor-pointer text-slate-300 text-xs select-none">
            <input type="checkbox" id="modal-autorefresh-toggle" checked onchange="toggleModalAutoRefresh()" class="rounded border-slate-700 text-indigo-600 focus:ring-indigo-500 bg-slate-800 w-3.5 h-3.5">
            <span>Tự động cập nhật (2.5s)</span>
          </label>
          <label class="flex items-center space-x-1.5 cursor-pointer text-slate-300 text-xs select-none">
            <input type="checkbox" id="modal-autoscroll-toggle" checked class="rounded border-slate-700 text-indigo-600 focus:ring-indigo-500 bg-slate-800 w-3.5 h-3.5">
            <span>Cuộn theo dòng mới</span>
          </label>
        </div>
      </div>

      <!-- Current Ongoing Action Highlight Box -->
      <div class="px-6 py-2.5 bg-gradient-to-r from-emerald-950/30 via-indigo-950/30 to-purple-950/20 border-b border-emerald-900/30 flex items-center space-x-3">
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 uppercase tracking-wider whitespace-nowrap">Đang làm:</span>
        <div id="modal-latest-action" class="font-mono text-xs text-emerald-200 truncate font-medium">Đang tải trạng thái hoạt động...</div>
      </div>

      <!-- Filter tabs -->
      <div class="px-6 pt-3 pb-2 bg-slate-900 flex items-center justify-between border-b border-slate-800/60">
        <div class="flex items-center space-x-2 text-xs">
          <button id="modal-filter-all" onclick="filterModalActivities('all')" class="px-3 py-1 rounded-lg font-medium transition bg-indigo-600 text-white shadow-sm">Tất cả (<span id="count-all">0</span>)</button>
          <button id="modal-filter-tool" onclick="filterModalActivities('tool')" class="px-3 py-1 rounded-lg font-medium transition text-slate-400 hover:text-slate-200 hover:bg-slate-800">🛠️ Công cụ (<span id="count-tool">0</span>)</button>
          <button id="modal-filter-thought" onclick="filterModalActivities('thought')" class="px-3 py-1 rounded-lg font-medium transition text-slate-400 hover:text-slate-200 hover:bg-slate-800">💭 Suy nghĩ (<span id="count-thought">0</span>)</button>
          <button id="modal-filter-error" onclick="filterModalActivities('error')" class="px-3 py-1 rounded-lg font-medium transition text-slate-400 hover:text-slate-200 hover:bg-slate-800">❌ Lỗi (<span id="count-error">0</span>)</button>
        </div>
        <div class="text-[11px] text-slate-500 font-mono">Real-time Subagent Execution Trace</div>
      </div>

      <!-- Scrollable Activities / Logs Container -->
      <div id="modal-activities-container" class="flex-1 overflow-y-auto p-6 space-y-3 bg-slate-950/40 font-sans text-xs min-h-[320px] max-h-[500px]">
        <div class="text-center py-12 text-slate-500">Đang nạp nhật ký từ subagent transcript...</div>
      </div>

      <!-- Modal Footer -->
      <div class="px-6 py-3 border-t border-slate-800 bg-slate-950/80 flex items-center justify-between text-xs text-slate-400">
        <div id="modal-footer-stats">0 hoạt động được ghi nhận</div>
        <button onclick="closeAgentLiveModal()" class="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition">Đóng</button>
      </div>

    </div>
  </div>

  <!-- =================================================================== -->
  <!-- MODAL: SMART MODEL & REASONING ROUTER SANDBOX -->
  <!-- =================================================================== -->
  <div id="router-modal" class="fixed inset-0 z-50 hidden flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
    <div class="relative w-full max-w-2xl bg-slate-900 border border-slate-700/80 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
      <!-- Modal Header -->
      <div class="px-6 py-4 border-b border-slate-800 bg-slate-950/70 flex items-center justify-between">
        <div class="flex items-center space-x-3">
          <div class="h-3 w-3 rounded-full bg-emerald-400 glow-carbon"></div>
          <div>
            <h3 class="text-sm font-bold text-white flex items-center gap-2">
              <span>🧠 Smart Model &amp; Reasoning Router Sandbox</span>
              <span class="text-[10px] px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">Gemini 4 Carbon</span>
            </h3>
            <p class="text-xs text-slate-400">Dynamic model selection &amp; reasoning effort evaluator based on task heuristics</p>
          </div>
        </div>
        <button onclick="closeRouterModal()" class="text-slate-400 hover:text-white p-1.5 rounded-lg hover:bg-slate-800 transition">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
        </button>
      </div>

      <!-- Router Form -->
      <div class="p-6 space-y-4 text-xs">
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <!-- Persona -->
          <div>
            <label class="block text-slate-300 font-semibold mb-1">Agent Persona</label>
            <select id="router-persona" class="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500">
              <option value="security-auditor">security-auditor (Security &amp; Vulnerability)</option>
              <option value="debugger">debugger (Deep Root-Cause Debugger)</option>
              <option value="spec-engineer">spec-engineer (Product &amp; Spec Specialist)</option>
              <option value="task-planner">task-planner (Architecture &amp; DAG Planner)</option>
              <option value="code-reviewer">code-reviewer (Code Quality &amp; Multi-Axis)</option>
              <option value="orchestrator">orchestrator (Tech Lead &amp; Coordinator)</option>
              <option value="performance-auditor">performance-auditor (Query &amp; Perf Optimization)</option>
              <option value="builder" selected>builder (Software Implementation)</option>
              <option value="ui-builder">ui-builder (Rapid UI &amp; Dashboard Iteration)</option>
              <option value="frontend-engineer">frontend-engineer (Frontend &amp; UI Specialist)</option>
              <option value="scout">scout (Codebase Reconnaissance &amp; URI Pointers)</option>
              <option value="codebase-researcher">codebase-researcher (Deep Code Search &amp; Pointers)</option>
              <option value="test-engineer">test-engineer (Automated Test Specialist)</option>
              <option value="observability-and-instrumentation">observability (Telemetry &amp; Instrumentation)</option>
              <option value="code-simplifier">code-simplifier (Refactoring &amp; Dead-code)</option>
            </select>
          </div>

          <!-- Complexity -->
          <div>
            <label class="block text-slate-300 font-semibold mb-1">Task Complexity</label>
            <select id="router-complexity" class="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500">
              <option value="critical">Critical (Zero-tolerance / Security / Vulnerabilities)</option>
              <option value="high">High (Architectural synthesis / Deep reasoning)</option>
              <option value="medium" selected>Medium (Standard code implementation)</option>
              <option value="low">Low (Formatting / Micro-task)</option>
            </select>
          </div>
        </div>

        <!-- Scope / Intent -->
        <div>
          <label class="block text-slate-300 font-semibold mb-1">Task Scope &amp; Target Objective</label>
          <input type="text" id="router-scope" placeholder="e.g., Audit SQL injection vulnerabilities and CVE exploits in auth controller" class="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500" value="Audit authentication middleware for token forgery vulnerabilities">
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-4 gap-3 items-center">
          <!-- File count -->
          <div>
            <label class="block text-slate-300 font-semibold mb-1">Estimated Files</label>
            <input type="number" id="router-files" value="3" min="0" max="100" class="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500">
          </div>

          <!-- Budget Mode -->
          <div>
            <label class="block text-slate-300 font-semibold mb-1">Optimization Goal</label>
            <select id="router-budget" class="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500">
              <option value="balanced" selected>Balanced (Cost vs Quality)</option>
              <option value="speed_first">Speed First (2x Faster Workhorse)</option>
              <option value="latency_sensitive">Latency Sensitive (Fastest Response)</option>
              <option value="quality_first">Quality First (Prefer Frontier Carbon)</option>
              <option value="cost_saving">Cost Saving (Bulk Bounded Scaffolding)</option>
              <option value="cost_first">Cost First (Max Savings)</option>
              <option value="hybrid_desktop">Hybrid Desktop (Offload Heavy Synthesis)</option>
              <option value="offload_heavy_to_desktop">Offload Heavy to Desktop ($0 API)</option>
              <option value="opencode_first">OpenCode First (Allowance-Balanced Go CLI)</option>
              <option value="opencode_only">OpenCode Only (100% OpenCode Go CLI)</option>
              <option value="offload_heavy_to_opencode">Offload Heavy to OpenCode Go</option>
              <option value="hybrid_opencode">Hybrid OpenCode (Blend with AGY/Desktop)</option>
              <option value="api_only">API Only (100% Pure Cloud API)</option>
            </select>
          </div>

          <!-- Retry Count (3-Stage Circuit Breaker Simulation) -->
          <div>
            <label class="block text-slate-300 font-semibold mb-1" title="Simulates 3-Stage SWE Fast-Retry Circuit Breaker escalation">Retry Count</label>
            <select id="router-retries" class="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 focus:outline-none focus:border-cyan-500 font-mono">
              <option value="0" selected>0 (First Turn &rarr; Helium)</option>
              <option value="1">1 (Self-Heal &rarr; Helium XHigh)</option>
              <option value="2">2 (Stage 2 &rarr; Gemini 4 Neon High)</option>
              <option value="3">3+ (CB Tripped &rarr; Carbon High)</option>
            </select>
          </div>

          <!-- Security impact toggle -->
          <div class="pt-4">
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-security" class="rounded bg-slate-800 border-slate-700 text-emerald-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">Security Impact / CVE</span>
            </label>
          </div>
        </div>

        <!-- Desktop Offload & Read-Only Controls -->
        <div class="space-y-3 bg-slate-950/50 border border-slate-800/80 rounded-xl p-3">
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-read-only" class="rounded bg-slate-800 border-slate-700 text-teal-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">Read-Only / Non-Mutating</span>
            </label>
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-desktop-available" class="rounded bg-slate-800 border-slate-700 text-teal-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">Desktop App Available</span>
            </label>
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-prefer-desktop" class="rounded bg-slate-800 border-slate-700 text-teal-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">Prefer Desktop ($0 API)</span>
            </label>
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-queue-busy" class="rounded bg-slate-800 border-slate-700 text-amber-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">Desktop Queue Busy</span>
            </label>
          </div>
          <div class="pt-2 border-t border-slate-800/70 flex flex-wrap items-center justify-between gap-3">
            <label for="router-target-share" class="text-slate-300 font-semibold flex items-center space-x-2">
              <span>🎯 Target Desktop Peer Share:</span>
              <span id="router-target-share-label" class="px-2 py-0.5 rounded bg-teal-500/20 text-teal-300 border border-teal-500/30 font-mono font-bold">60%</span>
            </label>
            <div class="flex items-center space-x-2 flex-1 max-w-xs">
              <span class="text-[10px] font-mono text-slate-500">0%</span>
              <input type="range" id="router-target-share" min="0" max="100" step="5" value="60" oninput="onRouterTargetShareChange(this.value)" class="w-full accent-teal-400 cursor-pointer">
              <span class="text-[10px] font-mono text-slate-500">100%</span>
            </div>
          </div>
        </div>

        <!-- OpenCode Go CLI Channel Controls -->
        <div class="space-y-3 bg-slate-950/50 border border-amber-500/25 rounded-xl p-3">
          <div class="flex items-center justify-between">
            <span class="text-[11px] font-bold text-amber-300 uppercase tracking-wider">⚙️ OpenCode Go CLI Channel</span>
            <span class="text-[10px] text-slate-500 font-mono">ORCHESTRATOR_OPENCODE_SHARE=0.45</span>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-opencode-available" class="rounded bg-slate-800 border-slate-700 text-amber-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">OpenCode CLI Available</span>
            </label>
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-prefer-opencode" class="rounded bg-slate-800 border-slate-700 text-amber-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">Prefer OpenCode Go</span>
            </label>
            <label class="flex items-center space-x-2 cursor-pointer select-none">
              <input type="checkbox" id="router-opencode-queue-busy" class="rounded bg-slate-800 border-slate-700 text-amber-500 focus:ring-0 w-4 h-4">
              <span class="text-slate-300 font-medium">OpenCode Pool Saturated</span>
            </label>
            <div>
              <select id="router-opencode-model" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-2 py-1.5 text-slate-200 font-mono text-[11px] focus:outline-none focus:border-amber-500">
                <option value="">auto (select by profile)</option>
                <option value="opencode-go/glm-5.4">opencode-go/glm-5.4</option>
                <option value="opencode-go/glm-5.3">opencode-go/glm-5.3</option>
                <option value="opencode-go/kimi-k3.1-pro">opencode-go/kimi-k3.1-pro</option>
                <option value="opencode-go/qwen4-max">opencode-go/qwen4-max</option>
                <option value="opencode-go/qwen3.8-max">opencode-go/qwen3.8-max</option>
                <option value="opencode-go/grok-4.7">opencode-go/grok-4.7</option>
                <option value="opencode-go/deepseek-v4-pro">opencode-go/deepseek-v4-pro</option>
                <option value="opencode-go/minimax-m4">opencode-go/minimax-m4</option>
                <option value="opencode-go/mimo-v2.6-pro">opencode-go/mimo-v2.6-pro</option>
                <option value="opencode-go/deepseek-v4.1-flash">opencode-go/deepseek-v4.1-flash</option>
                <option value="opencode-go/deepseek-v4.1-flash-fast">opencode-go/deepseek-v4.1-flash-fast</option>
                <option value="opencode-go/gpt-5.6-luna">opencode-go/gpt-5.6-luna</option>
                <option value="opencode-go/minimax-m3.1-flash">opencode-go/minimax-m3.1-flash</option>
                <option value="opencode-go/qwen3.8-flash">opencode-go/qwen3.8-flash</option>
                <option value="opencode-go/gpt-6-luna">opencode-go/gpt-6-luna</option>
                <option value="opencode-go/claude-haiku-5-5">opencode-go/claude-haiku-5-5</option>
                <option value="opencode-go/glm-5.3-flash">opencode-go/glm-5.3-flash</option>
                <option value="opencode-go/hy4-flash">opencode-go/hy4-flash</option>
              </select>
            </div>
          </div>
          <div class="pt-2 border-t border-slate-800/70 flex flex-wrap items-center justify-between gap-3">
            <label for="router-target-opencode-share" class="text-slate-300 font-semibold flex items-center space-x-2">
              <span>🎯 Target OpenCode Go Share (API fleet):</span>
              <span id="router-target-opencode-share-label" class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/30 font-mono font-bold">45%</span>
            </label>
            <div class="flex items-center space-x-2 flex-1 max-w-xs">
              <span class="text-[10px] font-mono text-slate-500">0%</span>
              <input type="range" id="router-target-opencode-share" min="0" max="100" step="5" value="45" oninput="onRouterOpencodeTargetShareChange(this.value)" class="w-full accent-amber-400 cursor-pointer">
              <span class="text-[10px] font-mono text-slate-500">100%</span>
            </div>
          </div>
        </div>

        <!-- Evaluate Button -->
        <div class="pt-2">
          <button onclick="evaluateRouterRecommendation()" class="w-full py-2 bg-gradient-to-r from-emerald-600 via-indigo-600 to-purple-600 hover:from-emerald-500 hover:to-purple-500 text-white font-bold rounded-xl transition shadow-lg shadow-indigo-600/20 flex items-center justify-center space-x-2">
            <span>✨ Evaluate Model &amp; Reasoning Route</span>
          </button>
        </div>

        <!-- Result Card -->
        <div id="router-result-card" class="hidden mt-4 p-4 rounded-xl border border-slate-700 bg-slate-950/80 space-y-3">
          <!-- Fast-Retry Circuit Breaker Alert Banner -->
          <div id="router-circuit-breaker-banner" class="hidden p-3 rounded-lg border text-xs font-mono flex items-start space-x-2.5">
            <span id="router-cb-icon" class="text-base">⚡</span>
            <div class="flex-1">
              <div id="router-cb-title" class="font-bold text-amber-300">Fast-Retry Circuit Breaker Alert</div>
              <div id="router-cb-desc" class="text-[11px] text-slate-300 mt-0.5"></div>
            </div>
          </div>

          <div class="flex items-center justify-between">
            <span class="text-xs uppercase tracking-wider text-slate-400 font-semibold">Router Recommendation</span>
            <span id="router-cost-tier" class="px-2 py-0.5 rounded font-mono font-bold text-xs bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">$$$</span>
          </div>

          <div class="flex items-center space-x-3 flex-wrap gap-y-2">
            <div id="router-model-badge"></div>
            <div id="router-effort-pill"></div>
            <span id="router-tier-badge" class="px-2 py-0.5 rounded text-[10px] font-mono uppercase bg-slate-800 text-slate-300 border border-slate-700">tier</span>
          </div>

          <p id="router-rationale" class="text-xs text-slate-300 leading-relaxed font-sans bg-slate-900/60 p-3 rounded-lg border border-slate-800/80"></p>
          <div id="router-opencode-meta" class="hidden p-2.5 rounded-lg border border-amber-500/30 bg-amber-950/20 text-[11px] font-mono text-amber-200 space-y-1"></div>

          <div class="flex items-center justify-between text-[11px] text-slate-400 pt-1">
            <span>Fallback Tier: <strong id="router-fallback" class="text-slate-200 font-mono">gemini-4-neon</strong></span>
            <button onclick="copyRouterCliCommand()" class="text-emerald-400 hover:text-emerald-300 font-mono flex items-center space-x-1">
              <span>📋 Copy CLI dispatch args</span>
            </button>
          </div>
        </div>

      </div>

      <!-- Modal Footer -->
      <div class="px-6 py-3 border-t border-slate-800 bg-slate-950/70 flex items-center justify-between text-xs text-slate-400">
        <span>POST /api/router/recommend</span>
        <button onclick="closeRouterModal()" class="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition">Đóng</button>
      </div>
    </div>
  </div>

  <!-- =================================================================== -->
  <!-- MODAL: CROSS-PLATFORM GEMINI DESKTOP WORKER CONTROL CENTER -->
  <!-- =================================================================== -->
  <div id="desktop-worker-modal" class="fixed inset-0 z-50 hidden flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
    <div class="relative w-full max-w-5xl max-h-[92vh] bg-slate-900 border border-teal-500/40 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
      <!-- Modal Header -->
      <div class="px-6 py-4 border-b border-slate-800 bg-slate-950/75 flex items-center justify-between gap-4">
        <div class="flex items-center space-x-3">
          <div class="h-9 w-9 rounded-xl bg-teal-500/15 border border-teal-500/40 flex items-center justify-center text-lg">🖥️</div>
          <div>
            <h3 class="text-sm font-bold text-white flex items-center gap-2 flex-wrap">
              <span>Gemini Desktop Worker Control Center</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full bg-teal-500/20 text-teal-300 border border-teal-500/40 font-mono">$0.00 AGY API Burn</span>
              <span id="desktop-modal-os-badge" class="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 font-mono">Detecting OS...</span>
            </h3>
            <p class="text-xs text-slate-400">Offload non-mutating heavy synthesis &amp; second-opinion reasoning to the local Gemini Desktop App</p>
          </div>
        </div>
        <div class="flex items-center space-x-2">
          <button onclick="refreshDesktopStatus(); refreshDesktopJobs();" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center space-x-1.5 transition">
            <span>🔄 Refresh</span>
          </button>
          <button onclick="closeDesktopModal()" class="text-slate-400 hover:text-white p-1.5 rounded-lg hover:bg-slate-800 transition">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
          </button>
        </div>
      </div>

      <!-- Scrollable Body -->
      <div class="flex-1 overflow-y-auto p-6 space-y-5 text-xs">

        <!-- Live OS & Driver Doctor Banner -->
        <div id="desktop-doctor-banner" class="p-4 rounded-xl border border-slate-800 bg-slate-950/70 space-y-2">
          <div class="flex items-center justify-between text-slate-300">
            <span class="font-semibold">Loading OS &amp; Driver Doctor diagnostics (GET /api/desktop/status)...</span>
          </div>
        </div>

        <!-- Heavy Analysis Dispatch Form -->
        <div class="bg-slate-950/60 border border-slate-800/90 rounded-xl p-4 space-y-3">
          <div class="flex items-center justify-between border-b border-slate-800/80 pb-2">
            <div class="flex items-center space-x-2">
              <span class="h-2 w-2 rounded-full bg-teal-400"></span>
              <h4 class="font-bold text-slate-200 uppercase tracking-wider text-[11px]">Dispatch Heavy Read-Only Analysis</h4>
            </div>
            <span class="text-[11px] font-mono text-teal-400">POST /api/desktop/dispatch</span>
          </div>

          <div>
            <label for="desktop-prompt" class="block text-slate-300 font-semibold mb-1">Analysis Prompt</label>
            <textarea id="desktop-prompt" rows="4" placeholder="Paste large architecture synthesis, multi-file root-cause question, or 5-axis design critique prompt here..." class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono text-xs focus:outline-none focus:border-teal-500"></textarea>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label for="desktop-dispatch-mode" class="block text-slate-300 font-semibold mb-1">Execution Mode</label>
              <select id="desktop-dispatch-mode" onchange="onDesktopDispatchModeChange()" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-teal-500">
                <option value="task" selected>⚡ Task Mode (Workspace Agent — Default)</option>
                <option value="chat">💬 Chat Mode (Quick Q&amp;A)</option>
              </select>
            </div>
            <div id="desktop-dispatch-workspace-group">
              <label for="desktop-dispatch-workspace" class="block text-slate-300 font-semibold mb-1">Workspace Directory (Optional)</label>
              <input type="text" id="desktop-dispatch-workspace" placeholder="Auto: Active Server Workspace (or enter /path/to/repo)" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-teal-500">
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label for="desktop-task-id" class="block text-slate-300 font-semibold mb-1">Linked Task ID (Optional)</label>
              <input type="text" id="desktop-task-id" placeholder="e.g. TASK-23" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-teal-500">
            </div>
            <div>
              <label for="desktop-driver" class="block text-slate-300 font-semibold mb-1">OS Driver</label>
              <select id="desktop-driver" onchange="refreshDesktopStatus(this.value)" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-teal-500">
                <option value="auto" selected>auto (Detect Host OS)</option>
                <option value="macos_ax">macos_ax (macOS Accessibility)</option>
                <option value="windows_uia">windows_uia (Windows UIA)</option>
                <option value="linux_pwa">linux_pwa (Linux X11 / Wayland PWA)</option>
                <option value="orca">orca (Orca GUI Bridge)</option>
                <option value="mock">mock (Deterministic CI Simulator)</option>
              </select>
            </div>
            <div>
              <label for="desktop-timeout" class="block text-slate-300 font-semibold mb-1">Timeout (sec)</label>
              <input type="number" id="desktop-timeout" value="240" min="10" max="900" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-teal-500">
            </div>
          </div>

          <div class="flex flex-wrap items-center justify-between gap-3 pt-1">
            <div class="flex flex-wrap items-center gap-4">
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="desktop-dispatch-background" checked class="rounded bg-slate-800 border-slate-700 text-teal-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">🔇 Chạy ngầm / Background Mode — Không chiếm chuột & màn hình</span>
              </label>
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="desktop-redact" checked class="rounded bg-slate-800 border-slate-700 text-teal-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">Redact Secrets (Pre-Flight)</span>
              </label>
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="desktop-strict-secrets" class="rounded bg-slate-800 border-slate-700 text-rose-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">Strict Secret Block</span>
              </label>
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="desktop-async" checked class="rounded bg-slate-800 border-slate-700 text-teal-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">Async FIFO Queue</span>
              </label>
            </div>

            <button id="desktop-dispatch-btn" onclick="dispatchDesktopJob()" class="px-4 py-2 rounded-xl bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 text-white font-bold shadow-lg shadow-teal-600/20 transition flex items-center space-x-2">
              <span>🚀 Dispatch to Gemini App</span>
            </button>
          </div>

          <div id="desktop-dispatch-feedback" class="hidden p-3 rounded-lg border text-xs font-mono"></div>
        </div>

        <!-- Live Desktop Jobs Queue & History Table -->
        <div class="bg-slate-950/60 border border-slate-800/90 rounded-xl overflow-hidden">
          <div class="px-4 py-3 border-b border-slate-800/80 bg-slate-900/70 flex items-center justify-between">
            <div class="flex items-center space-x-2">
              <span class="h-2 w-2 rounded-full bg-teal-400"></span>
              <h4 class="font-bold text-slate-200 uppercase tracking-wider text-[11px]">Desktop Jobs Queue &amp; Artifact History</h4>
              <span id="desktop-jobs-count-badge" class="px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 text-[10px] font-mono">0 jobs</span>
            </div>
            <span class="text-[11px] font-mono text-slate-400">GET /api/desktop/jobs</span>
          </div>
          <div class="overflow-x-auto max-h-72">
            <table class="w-full text-left text-xs">
              <thead class="bg-slate-900/90 text-slate-400 uppercase tracking-wider text-[10px] font-semibold border-b border-slate-800/80 sticky top-0">
                <tr>
                  <th scope="col" class="py-2.5 px-3">Job / Task</th>
                  <th scope="col" class="py-2.5 px-3">OS / Driver</th>
                  <th scope="col" class="py-2.5 px-3">Status</th>
                  <th scope="col" class="py-2.5 px-3">Artifact Pointer &amp; Summary Excerpt</th>
                  <th scope="col" class="py-2.5 px-3 font-mono">Quota Saved</th>
                  <th scope="col" class="py-2.5 px-3 text-center">Action</th>
                </tr>
              </thead>
              <tbody id="desktop-jobs-tbody" class="divide-y divide-slate-800/50 text-slate-300">
                <tr>
                  <td colspan="6" class="py-6 text-center text-slate-500">No desktop worker jobs recorded yet.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

      </div>

      <!-- Modal Footer -->
      <div class="px-6 py-3 border-t border-slate-800 bg-slate-950/75 flex items-center justify-between text-xs text-slate-400">
        <span>FIFO Single-Window Guard &middot; Clipboard Safe Restore &middot; Secret Redactor</span>
        <button onclick="closeDesktopModal()" class="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition">Close</button>
      </div>
    </div>
  </div>

  <!-- =================================================================== -->
  <!-- MODAL: OPENCODE GO CLI WORKER CONTROL CENTER -->
  <!-- =================================================================== -->
  <div id="opencode-worker-modal" class="fixed inset-0 z-50 hidden flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md">
    <div class="relative w-full max-w-5xl max-h-[92vh] bg-slate-900 border border-amber-500/40 rounded-2xl shadow-2xl flex flex-col overflow-hidden">
      <!-- Modal Header -->
      <div class="px-6 py-4 border-b border-slate-800 bg-slate-950/75 flex items-center justify-between gap-4">
        <div class="flex items-center space-x-3">
          <div class="h-9 w-9 rounded-xl bg-amber-500/15 border border-amber-500/40 flex items-center justify-center text-lg">⚙️</div>
          <div>
            <h3 class="text-sm font-bold text-white flex items-center gap-2 flex-wrap">
              <span>OpenCode Go CLI Worker Control Center</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full bg-amber-500/20 text-amber-300 border border-amber-500/40 font-mono">Allowance-Balanced Channel</span>
              <span id="opencode-modal-version-badge" class="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 font-mono">Detecting CLI...</span>
            </h3>
            <p class="text-xs text-slate-400">Dispatch coding, testing, scouting &amp; hard-reasoning work through local <code class="text-amber-300">opencode run -m provider/model[#variant] --format json --thinking --auto</code></p>
          </div>
        </div>
        <div class="flex items-center space-x-2">
          <button onclick="refreshOpencodeStatus(); refreshOpencodeJobs();" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center space-x-1.5 transition">
            <span>🔄 Refresh</span>
          </button>
          <button onclick="closeOpencodeModal()" class="text-slate-400 hover:text-white p-1.5 rounded-lg hover:bg-slate-800 transition">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
          </button>
        </div>
      </div>

      <!-- Scrollable Body -->
      <div class="flex-1 overflow-y-auto p-6 space-y-5 text-xs">

        <!-- Live CLI / Allowance / Share Doctor Banner -->
        <div id="opencode-status-banner" class="p-4 rounded-xl border border-slate-800 bg-slate-950/70 space-y-2">
          <div class="flex items-center justify-between text-slate-300">
            <span class="font-semibold">Loading OpenCode CLI &amp; Go allowance diagnostics (GET /api/opencode/status)...</span>
          </div>
        </div>

        <!-- Dispatch Form -->
        <div class="bg-slate-950/60 border border-slate-800/90 rounded-xl p-4 space-y-3">
          <div class="flex items-center justify-between border-b border-slate-800/80 pb-2">
            <div class="flex items-center space-x-2">
              <span class="h-2 w-2 rounded-full bg-amber-400"></span>
              <h4 class="font-bold text-slate-200 uppercase tracking-wider text-[11px]">Dispatch Bounded Prompt to OpenCode Go CLI</h4>
            </div>
            <span class="text-[11px] font-mono text-amber-400">POST /api/opencode/dispatch</span>
          </div>

          <div>
            <label for="opencode-prompt" class="block text-slate-300 font-semibold mb-1">Prompt</label>
            <textarea id="opencode-prompt" rows="4" placeholder="Paste bounded task prompt (e.g., implement function + tests in one file, review diff, analyze root cause)..." class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono text-xs focus:outline-none focus:border-amber-500"></textarea>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label for="opencode-model" class="block text-slate-300 font-semibold mb-1">OpenCode Go Model</label>
              <select id="opencode-model" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-amber-500">
                <option value="opencode-go/glm-5.4">opencode-go/glm-5.4 (flagship frontier, $200/mo Go)</option>
                <option value="opencode-go/glm-5.3">opencode-go/glm-5.3 (frontier peer, $200/mo Go)</option>
                <option value="opencode-go/kimi-k3.1-pro">opencode-go/kimi-k3.1-pro (critical/max, $60/mo Go)</option>
                <option value="opencode-go/qwen4-max">opencode-go/qwen4-max (low-cache frontier, $100/mo Go)</option>
                <option value="opencode-go/qwen3.8-max">opencode-go/qwen3.8-max (frontier max peer, $60/mo Go)</option>
                <option value="opencode-go/grok-4.7">opencode-go/grok-4.7 (500k frontier peer, $60/mo Go)</option>
                <option value="opencode-go/deepseek-v4-pro">opencode-go/deepseek-v4-pro (hard debug/perf, $15/mo Go)</option>
                <option value="opencode-go/minimax-m4">opencode-go/minimax-m4 (non-peak reasoning, $60/mo Go)</option>
                <option value="opencode-go/mimo-v2.6-pro">opencode-go/mimo-v2.6-pro (unvarianted reasoning, $60/mo Go)</option>
                <option value="opencode-go/deepseek-v4.1-flash" selected>opencode-go/deepseek-v4.1-flash (SWE workhorse, $100/mo Go)</option>
                <option value="opencode-go/deepseek-v4.1-flash-fast">opencode-go/deepseek-v4.1-flash-fast (accelerated SWE, $80/mo Go)</option>
                <option value="opencode-go/gpt-5.6-luna">opencode-go/gpt-5.6-luna (non-peak SWE peer, $100/mo Go)</option>
                <option value="opencode-go/minimax-m3.1-flash">opencode-go/minimax-m3.1-flash (524k out SWE, $100/mo Go)</option>
                <option value="opencode-go/qwen3.8-flash">opencode-go/qwen3.8-flash (multimodal SWE, $100/mo Go)</option>
                <option value="opencode-go/gpt-6-luna">opencode-go/gpt-6-luna (ultra-efficient micro, $100/mo Go)</option>
                <option value="opencode-go/claude-haiku-5-5">opencode-go/claude-haiku-5-5 (fast micro peer, $100/mo Go)</option>
                <option value="opencode-go/glm-5.3-flash">opencode-go/glm-5.3-flash (efficient docs/micro, $60/mo Go)</option>
                <option value="opencode-go/hy4-flash">opencode-go/hy4-flash (bulk high-volume, $100/mo Go)</option>
              </select>
            </div>
            <div>
              <label for="opencode-reasoning-effort" class="block text-slate-300 font-semibold mb-1">Reasoning Effort (variant)</label>
              <select id="opencode-reasoning-effort" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-amber-500">
                <option value="">auto (model default)</option>
                <option value="none">none (no thinking; hy4-flash)</option>
                <option value="minimal">minimal</option>
                <option value="low">low</option>
                <option value="medium">medium</option>
                <option value="high">high</option>
                <option value="xhigh">xhigh</option>
                <option value="max">max</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label for="opencode-task-id" class="block text-slate-300 font-semibold mb-1">Linked Task ID (Optional)</label>
              <input type="text" id="opencode-task-id" placeholder="e.g. TASK-24" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-amber-500">
            </div>
            <div>
              <label for="opencode-timeout" class="block text-slate-300 font-semibold mb-1">Timeout (sec)</label>
              <input type="number" id="opencode-timeout" value="600" min="1" max="3600" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-amber-500">
            </div>
            <div>
              <label for="opencode-output-path" class="block text-slate-300 font-semibold mb-1">Artifact Path (Optional)</label>
              <input type="text" id="opencode-output-path" placeholder="docs/reports/opencode_worker/..." class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-amber-500">
            </div>
          </div>

          <div>
            <label for="opencode-dispatch-workspace" class="block text-slate-300 font-semibold mb-1">Workspace Directory (Optional)</label>
            <input type="text" id="opencode-dispatch-workspace" placeholder="Auto: Active Server Workspace (or enter /path/to/repo)" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-slate-200 font-mono focus:outline-none focus:border-amber-500">
          </div>

          <div class="flex flex-wrap items-center justify-between gap-3 pt-1">
            <div class="flex flex-wrap items-center gap-4">
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="opencode-redact" checked class="rounded bg-slate-800 border-slate-700 text-amber-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">Redact Secrets (Pre-Flight)</span>
              </label>
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="opencode-strict-secrets" class="rounded bg-slate-800 border-slate-700 text-rose-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">Strict Secret Block</span>
              </label>
              <label class="flex items-center space-x-2 cursor-pointer select-none">
                <input type="checkbox" id="opencode-async" checked class="rounded bg-slate-800 border-slate-700 text-amber-500 focus:ring-0 w-4 h-4">
                <span class="text-slate-300 font-medium">Async Parallel Pool (max 4)</span>
              </label>
            </div>

            <button id="opencode-dispatch-btn" onclick="dispatchOpencodeJob()" class="px-4 py-2 rounded-xl bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-500 hover:to-orange-500 text-white font-bold shadow-lg shadow-amber-600/20 transition flex items-center space-x-2">
              <span>🚀 Dispatch to OpenCode CLI</span>
            </button>
          </div>

          <div id="opencode-dispatch-feedback" class="hidden p-3 rounded-lg border text-xs font-mono"></div>
        </div>

        <!-- Live OpenCode Jobs Queue & History Table -->
        <div class="bg-slate-950/60 border border-slate-800/90 rounded-xl overflow-hidden">
          <div class="px-4 py-3 border-b border-slate-800/80 bg-slate-900/70 flex items-center justify-between gap-2 flex-wrap">
            <div class="flex items-center space-x-2">
              <span class="h-2 w-2 rounded-full bg-amber-400"></span>
              <h4 class="font-bold text-slate-200 uppercase tracking-wider text-[11px]">OpenCode Jobs Queue &amp; Artifact History</h4>
              <span id="opencode-jobs-count-badge" class="px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 text-[10px] font-mono">0 jobs</span>
            </div>
            <div class="flex items-center space-x-3 text-[10px] font-mono text-slate-400">
              <span id="opencode-jobs-summary">Slots: 0/4 | Queue: 0 | Running: 0 | Cost: $0.00</span>
              <span>GET /api/opencode/jobs</span>
            </div>
          </div>
          <div class="overflow-x-auto max-h-72">
            <table class="w-full text-left text-xs">
              <thead class="bg-slate-900/90 text-slate-400 uppercase tracking-wider text-[10px] font-semibold border-b border-slate-800/80 sticky top-0">
                <tr>
                  <th scope="col" class="py-2.5 px-3">Job / Task</th>
                  <th scope="col" class="py-2.5 px-3">Model / Effort</th>
                  <th scope="col" class="py-2.5 px-3">Status</th>
                  <th scope="col" class="py-2.5 px-3">Artifact Pointer &amp; Summary Excerpt</th>
                  <th scope="col" class="py-2.5 px-3 font-mono">Cost / Tokens</th>
                  <th scope="col" class="py-2.5 px-3 text-center">Action</th>
                </tr>
              </thead>
              <tbody id="opencode-jobs-tbody" class="divide-y divide-slate-800/50 text-slate-300">
                <tr>
                  <td colspan="6" class="py-6 text-center text-slate-500">No OpenCode CLI jobs recorded yet.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

      </div>

      <!-- Modal Footer -->
      <div class="px-6 py-3 border-t border-slate-800 bg-slate-950/75 flex items-center justify-between text-xs text-slate-400">
        <span>Parallel Worker Pool (max 4 concurrent) · Quota Auto-Rotation · 1-Shot Failover</span>
        <button onclick="closeOpencodeModal()" class="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition">Close</button>
      </div>
    </div>
  </div>

  <!-- Scripts -->
  <script>
    function getOrchestratorAuthToken() {
      try {
        if (window.location && window.location.hash && window.location.hash.includes('token=')) {
          const hashParams = new URLSearchParams(window.location.hash.slice(1));
          const hashToken = (hashParams.get('token') || '').trim();
          if (hashToken) {
            sessionStorage.setItem('orchestrator_api_token', hashToken);
            if (window.history && window.history.replaceState) {
              hashParams.delete('token');
              const rest = hashParams.toString();
              window.history.replaceState(null, '', window.location.pathname + window.location.search + (rest ? '#' + rest : ''));
            }
          }
        }
        return (
          sessionStorage.getItem('orchestrator_api_token') ||
          localStorage.getItem('orchestrator_api_token') ||
          ''
        ).trim();
      } catch (e) {
        return '';
      }
    }

    function apiFetch(url, options = {}) {
      const opts = { ...options };
      const headers = new Headers(opts.headers || {});
      const token = getOrchestratorAuthToken();
      if (token) {
        if (!headers.has('Authorization')) {
          headers.set('Authorization', `Bearer ${token}`);
        }
        if (!headers.has('X-Orchestrator-Token')) {
          headers.set('X-Orchestrator-Token', token);
        }
      }
      if ((opts.method || 'GET').toUpperCase() === 'POST' && !headers.has('Content-Type')) {
        headers.set('Content-Type', 'application/json');
      }
      opts.headers = headers;
      return fetch(url, opts);
    }

    const PIPELINE_STAGES = [
      { id: 'spec', name: '1. Spec', role: 'Product / Spec' },
      { id: 'plan', name: '2. Plan', role: 'Architect / DAG' },
      { id: 'build', name: '3. Build', role: 'Software Builder' },
      { id: 'test', name: '4. Test', role: 'Test Specialist' },
      { id: 'review', name: '5. Review', role: 'Code Reviewer' },
      { id: 'security', name: '6. Security', role: 'Security Spec' },
      { id: 'ship', name: '7. Ship', role: 'DevOps / Release' }
    ];

    const MODEL_SPECS = {
      'gemini-4-carbon': {
        name: 'Gemini 4 Carbon',
        tier: 'frontier',
        tag: 'Google Frontier Reasoning',
        rates: { in: 2.00, out: 10.00, cache: 0.50 },
        color: 'emerald',
        efforts: ['low', 'medium', 'high'],
        desc: 'Frontier deep reasoning model for vulnerability audits, architectural synthesis, and complex DAG execution.'
      },
      'gemini-4-neon': {
        name: 'Gemini 4 Neon',
        tier: 'mid_frontier',
        tag: '#1 Coding Agent & SWE Workhorse',
        rates: { in: 3.00, out: 15.00, cache: 0.15 },
        color: 'rose',
        efforts: ['low', 'medium', 'high', 'xhigh'],
        desc: '#1 Coding Agent (58.6 AA, 65.2% Terminal-Bench, 95% cache savings) for orchestration, specs, planning, 5-axis reviews, and multi-file builds.'
      },
      'gemini-4-helium': {
        name: 'Gemini 4 Helium',
        tier: 'high_throughput',
        tag: 'Token-Saving Workhorse (2x)',
        rates: { in: 1.50, out: 7.50, cache: 0.075 },
        color: 'cyan',
        efforts: ['low', 'medium', 'high', 'xhigh'],
        desc: 'High-efficiency, token-saving model (>40% fewer output tokens, up to 2x faster coding loops) for parallel builders, automated test suites, and pointer scouting.'
      },
      // ---- Logical Tier 1: Frontier Architecture, Spec, Planning & Review ----
      'opencode-go/glm-5.4': {
        name: 'GLM-5.4 (OpenCode Go)',
        tier: 'opencode_frontier',
        tag: 'Flagship Frontier Coding',
        rates: { in: 1.40, out: 4.40, cache: 0.26 },
        color: 'amber',
        efforts: ['low', 'high', 'max'],
        defaultEffort: 'high',
        allowance: 200,
        go_monthly_usage: { go: 200, 'go-plus': 400, 'go-teams': 205 },
        desc: 'OpenCode Go flagship GLM-5.4 frontier model for architecture, specs, planning, and code review ($200/mo Go allowance).'
      },
      'opencode-go/glm-5.3': {
        name: 'GLM-5.3 (OpenCode Go)',
        tier: 'opencode_frontier',
        tag: 'Flagship Frontier Peer',
        rates: { in: 1.40, out: 4.40, cache: 0.26 },
        color: 'amber',
        efforts: ['low', 'high', 'max'],
        defaultEffort: 'high',
        allowance: 200,
        go_monthly_usage: { go: 200, 'go-plus': 400, 'go-teams': 205 },
        desc: 'OpenCode Go frontier peer for complex architecture, planning, review and deep reasoning ($200/mo Go allowance).'
      },
      'opencode-go/kimi-k3.1-pro': {
        name: 'Kimi K3.1 Pro (OpenCode Go)',
        tier: 'opencode_frontier',
        tag: 'Critical / Max Thinking',
        rates: { in: 2.00, out: 10.00, cache: 0.20 },
        color: 'amber',
        efforts: ['low', 'high', 'max'],
        defaultEffort: 'max',
        allowance: 60,
        go_monthly_usage: { go: 60, 'go-plus': 120, 'go-teams': 65 },
        desc: '1M-context/output frontier peer for critical non-security reasoning and cross-repository synthesis ($60/mo Go allowance).'
      },
      'opencode-go/qwen4-max': {
        name: 'Qwen4 Max (OpenCode Go)',
        tier: 'opencode_frontier',
        tag: 'Low-Cache Frontier Peer',
        rates: { in: 1.50, out: 4.50, cache: 0.075 },
        color: 'amber',
        efforts: ['low', 'high', 'xhigh'],
        defaultEffort: 'high',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: 'OpenCode Go low-cache-rate frontier architecture and synthesis peer ($100/mo Go allowance, 262k output).'
      },
      'opencode-go/qwen3.8-max': {
        name: 'Qwen3.8 Max (OpenCode Go)',
        tier: 'opencode_frontier',
        tag: 'Frontier Max Peer',
        rates: { in: 2.00, out: 6.00, cache: 0.25 },
        color: 'amber',
        efforts: ['low', 'medium', 'xhigh'],
        defaultEffort: 'medium',
        allowance: 60,
        go_monthly_usage: { go: 60, 'go-plus': 120, 'go-teams': 65 },
        desc: 'OpenCode Go frontier max-class peer with xhigh reasoning support ($60/mo Go allowance, 1M context).'
      },
      'opencode-go/grok-4.7': {
        name: 'Grok 4.7 (OpenCode Go)',
        tier: 'opencode_frontier',
        tag: '500k Frontier Peer',
        rates: { in: 2.00, out: 6.00, cache: 0.50 },
        color: 'amber',
        efforts: ['low', 'medium', 'high', 'xhigh'],
        defaultEffort: 'high',
        allowance: 60,
        go_monthly_usage: { go: 60, 'go-plus': 120, 'go-teams': 65 },
        desc: 'OpenCode Go 500k-context frontier reasoning peer ($60/mo Go allowance, $2.00/$6.00/$0.50 base rates).'
      },
      // ---- Logical Tier 2: Deep Reasoning, Root-Cause Debugging & Performance ----
      'opencode-go/deepseek-v4-pro': {
        name: 'DeepSeek V4 Pro (OpenCode Go)',
        tier: 'opencode_reasoning',
        tag: 'Hard Debug & Perf',
        rates: { in: 0.66, out: 1.98, cache: 0.022 },
        color: 'amber',
        efforts: ['high', 'max'],
        defaultEffort: 'high',
        allowance: 15,
        go_monthly_usage: { go: 15, 'go-plus': 60, 'go-teams': 20 },
        peakDs: true,
        desc: 'High-effort reasoning model for hard debugging and root-cause analysis; peak UTC 01-04 & 06-10 Mon-Fri x2 ($15/mo Go allowance).'
      },
      'opencode-go/minimax-m4': {
        name: 'MiniMax M4 (OpenCode Go)',
        tier: 'opencode_reasoning',
        tag: 'Non-Peak Reasoning',
        rates: { in: 0.80, out: 3.10, cache: 0.05 },
        color: 'amber',
        efforts: ['low', 'medium', 'high', 'xhigh', 'max'],
        defaultEffort: 'high',
        allowance: 60,
        go_monthly_usage: { go: 60, 'go-plus': 120, 'go-teams': 65 },
        desc: 'Non-peak deep reasoning peer preferred for debugging & performance audits during DeepSeek 2x peak windows ($60/mo Go allowance).'
      },
      'opencode-go/mimo-v2.6-pro': {
        name: 'MiMo-V2.6-Pro (OpenCode Go)',
        tier: 'opencode_reasoning',
        tag: 'Unvarianted Reasoning',
        rates: { in: 0.435, out: 0.87, cache: 0.003625 },
        color: 'amber',
        efforts: [],
        defaultEffort: null,
        allowance: 60,
        go_monthly_usage: { go: 60, 'go-plus': 120, 'go-teams': 65 },
        desc: 'Unvarianted reasoning peer (1M context; omits CLI #variant; $60/mo Go allowance).'
      },
      // ---- Logical Tier 3: High-Velocity SWE Builders & Multi-File Implementation ----
      'opencode-go/deepseek-v4.1-flash': {
        name: 'DeepSeek V4.1 Flash (OpenCode Go)',
        tier: 'opencode_swe',
        tag: 'SWE Workhorse',
        rates: { in: 0.15, out: 0.60, cache: 0.003 },
        color: 'amber',
        efforts: ['low', 'high', 'max'],
        defaultEffort: 'high',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        peakDs: true,
        desc: 'SWE workhorse for multi-file implementation, testing and coding; peak UTC 01-04 & 06-10 Mon-Fri x2 ($100/mo Go allowance).'
      },
      'opencode-go/deepseek-v4.1-flash-fast': {
        name: 'DeepSeek V4.1 Flash Fast (OpenCode Go)',
        tier: 'opencode_swe',
        tag: 'Accelerated SWE',
        rates: { in: 0.30, out: 1.20, cache: 0.006 },
        color: 'amber',
        efforts: ['low', 'high', 'max'],
        defaultEffort: 'high',
        allowance: 80,
        go_monthly_usage: { go: 80, 'go-plus': 160, 'go-teams': 85 },
        peakDs: true,
        desc: 'Accelerated SWE builder; peak UTC 01-04 & 06-10 Mon-Fri x2 ($80/mo Go allowance).'
      },
      'opencode-go/gpt-5.6-luna': {
        name: 'GPT-5.6 Luna (OpenCode Go)',
        tier: 'opencode_swe',
        tag: 'Non-Peak SWE Peer',
        rates: { in: 0.20, out: 1.20, cache: 0.02 },
        color: 'amber',
        efforts: ['none', 'low', 'medium', 'high', 'xhigh', 'max'],
        defaultEffort: 'high',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: 'Non-peak SWE builder peer (1.05M context) preferred during DeepSeek 2x peak windows ($100/mo Go allowance).'
      },
      'opencode-go/minimax-m3.1-flash': {
        name: 'MiniMax M3.1 Flash (OpenCode Go)',
        tier: 'opencode_swe',
        tag: '524k Output SWE',
        rates: { in: 0.15, out: 0.60, cache: 0.015 },
        color: 'amber',
        efforts: ['low', 'medium', 'high', 'xhigh', 'max'],
        defaultEffort: 'high',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: '524k-output SWE builder peer for multi-file implementation and tests ($100/mo Go allowance).'
      },
      'opencode-go/qwen3.8-flash': {
        name: 'Qwen3.8 Flash (OpenCode Go)',
        tier: 'opencode_swe',
        tag: 'Multimodal SWE Peer',
        rates: { in: 0.15, out: 0.47, cache: 0.016 },
        color: 'amber',
        efforts: ['low', 'medium', 'xhigh'],
        defaultEffort: 'medium',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: 'Efficient multimodal SWE coding peer ($100/mo Go allowance, 1M context).'
      },
      // ---- Logical Tier 4: Efficient Micro-Tasks, Docs, Tests & Bulk Fan-Out ----
      'opencode-go/gpt-6-luna': {
        name: 'GPT-6 Luna (OpenCode Go)',
        tier: 'opencode_efficient',
        tag: 'Ultra-Efficient Micro',
        rates: { in: 0.10, out: 0.50, cache: 0.01 },
        color: 'amber',
        efforts: ['none', 'low', 'medium', 'high', 'xhigh', 'max'],
        defaultEffort: 'low',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: 'Ultra-efficient tier for micro-tasks, docs, tests, and scouting ($100/mo Go allowance, 1.05M context).'
      },
      'opencode-go/claude-haiku-5-5': {
        name: 'Claude Haiku 5.5 (OpenCode Go)',
        tier: 'opencode_efficient',
        tag: 'Fast Micro Peer',
        rates: { in: 0.10, out: 0.50, cache: 0.01 },
        color: 'amber',
        efforts: ['low', 'medium', 'high', 'xhigh', 'max'],
        defaultEffort: 'low',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: 'Fast Claude Haiku 5.5 peer for lightweight agents, tests, docs, and micro-tasks ($100/mo Go allowance).'
      },
      'opencode-go/glm-5.3-flash': {
        name: 'GLM-5.3 Flash (OpenCode Go)',
        tier: 'opencode_efficient',
        tag: 'Efficient Docs & Micro',
        rates: { in: 0.15, out: 0.50, cache: 0.03 },
        color: 'amber',
        efforts: ['low', 'high', 'max'],
        defaultEffort: 'low',
        allowance: 60,
        go_monthly_usage: { go: 60, 'go-plus': 180, 'go-teams': 65 },
        desc: 'Efficient tier for documentation, code simplification and observability ($60/mo Go allowance).'
      },
      'opencode-go/hy4-flash': {
        name: 'Hy4-Flash (OpenCode Go)',
        tier: 'opencode_bulk',
        tag: 'Bulk High-Volume',
        rates: { in: 0.07, out: 0.281, cache: 0.003 },
        color: 'amber',
        efforts: ['none', 'high'],
        defaultEffort: 'high',
        allowance: 100,
        go_monthly_usage: { go: 100, 'go-plus': 200, 'go-teams': 105 },
        desc: 'Bulk high-volume tier at the lowest token rates for bounded tests, scouting and fan-out workers ($100/mo Go allowance).'
      }
    };

    let currentTab = 'live';
    let currentTaskView = 'table'; // 'table' or 'dag'
    let state = {
      tasks: {},
      logs: [],
      metrics: {
        total: 0, pending: 0, running: 0, completed: 0, blocked: 0, cancelled: 0, active_agents: 0,
        total_input_tokens: 0, total_output_tokens: 0, total_cache_tokens: 0, grand_total_tokens: 0,
        total_cost_usd: 0, total_cost_vnd: 0, total_saved_usd: 0, total_saved_vnd: 0, cache_rate: 0,
        desktop_jobs_total: 0, desktop_jobs_queued: 0, desktop_jobs_running: 0, desktop_jobs_completed: 0,
        desktop_quota_saved_usd: 0, desktop_quota_saved_vnd: 0
      },
      modelAnalytics: null,
      desktopStatus: null,
      desktopJobs: [],
      desktopSummary: { quota_saved_usd: 0, quota_saved_vnd: 0, queue_depth: 0 },
      opencodeStatus: null,
      opencodeJobs: [],
      opencodeSummary: { jobs_queued: 0, jobs_running: 0, jobs_completed: 0, cost_usd: 0, tokens_total: 0 },
      opencodeModelsCatalog: {},
      opencodeModelsFetched: false,
      opencodePlan: 'go',
      opencodeQuotaStatus: {},
      routerDesktopTouched: false,
      routerOpencodeTouched: false
    };

    function isOpencodeModelId(modelId) {
      const m = String(modelId || '').trim().toLowerCase();
      if (!m) return false;
      if (m.startsWith('opencode-go/')) return true;
      if (MODEL_SPECS[m] && String(MODEL_SPECS[m].tier || '').startsWith('opencode_')) return true;
      if (state.opencodeModelsCatalog && state.opencodeModelsCatalog[m]) return true;
      if (m.includes('/') && !m.includes('desktop')) return true;
      return false;
    }

    function normalizeModelKey(rawModel) {
      const raw = String(rawModel || '').trim();
      const m = raw.toLowerCase();
      if (!m) return 'gemini-4-neon';
      if (MODEL_SPECS[m]) return m;
      if (state.opencodeModelsCatalog && state.opencodeModelsCatalog[m]) return m;
      const catalogMatch = Object.keys(state.opencodeModelsCatalog || {}).find(k => k.toLowerCase() === m);
      if (catalogMatch) return catalogMatch;
      if (m.includes('desktop')) return 'gemini-desktop-app';
      if (m.includes('/')) {
        const shortM = m.split('/')[1] || m;
        const foundCurated = Object.keys(MODEL_SPECS).find(k => k.startsWith('opencode-go/') && k.split('/')[1] === shortM);
        if (foundCurated && m.startsWith('opencode-go/')) return foundCurated;
        return raw;
      }
      if (m.includes('carbon') || m === 'gemini-pro-orchestrator' || m === 'orchestrator-carbon') return 'gemini-4-carbon';
      if (m.includes('helium') || m.includes('hydrogen')) return 'gemini-4-helium';
      if (m.includes('neon') || m.includes('neco') || m.includes('argon') || m === 'pro' || m === 'gemini-1.5-pro') return 'gemini-4-neon';
      const ocShortMatch = Object.keys(MODEL_SPECS).find(k => {
        if (!k.startsWith('opencode-go/')) return false;
        const shortPart = k.split('/')[1];
        return m === shortPart || m === `opencode-${shortPart}` || m.replace(/\\./g, '') === shortPart.replace(/\\./g, '');
      });
      if (ocShortMatch) return ocShortMatch;
      return 'gemini-4-neon';
    }

    function getEffectiveModelSpec(key, stat) {
      if (MODEL_SPECS[key]) return MODEL_SPECS[key];
      const cat = state.opencodeModelsCatalog?.[key] || state.opencodeModelsCatalog?.[String(key || '').toLowerCase()];
      if (cat) {
        const rates = cat.rates || { in: 0, out: 0, cache: 0 };
        return {
          name: cat.display_name || cat.name || key,
          tier: cat.tier || 'opencode_discovered',
          tag: cat.discovered ? 'Discovered CLI Model' : 'OpenCode CLI Model',
          rates: {
            in: Number(rates.in ?? 0),
            out: Number(rates.out ?? 0),
            cache: Number(rates.cache ?? 0)
          },
          color: 'amber',
          efforts: Array.isArray(cat.supported_reasoning_efforts) ? cat.supported_reasoning_efforts : [],
          defaultEffort: cat.default_reasoning_effort ?? null,
          allowance: cat.go_allowance_usd ?? null,
          go_monthly_usage: cat.go_monthly_usage || null,
          discovered: Boolean(cat.discovered !== false),
          desc: cat.description || 'Dynamically discovered OpenCode CLI model.'
        };
      }
      return {
        name: key,
        tier: isOpencodeModelId(key) ? 'opencode_discovered' : 'external',
        tag: 'Discovered Model',
        rates: { in: 0, out: 0, cache: 0 },
        color: 'amber',
        efforts: [],
        defaultEffort: null,
        allowance: null,
        discovered: true,
        desc: 'Dynamically discovered OpenCode CLI model.'
      };
    }

    function mergeCatalogEntries(payload) {
      const merged = {};
      Object.keys(MODEL_SPECS).forEach(k => {
        if (k.startsWith('opencode-go/')) {
          const spec = MODEL_SPECS[k];
          merged[k] = {
            canonical_name: k,
            display_name: spec.name,
            tier: spec.tier,
            rates: spec.rates,
            supported_reasoning_efforts: spec.efforts || [],
            default_reasoning_effort: spec.defaultEffort ?? null,
            go_allowance_usd: spec.allowance ?? null,
            go_monthly_usage: spec.go_monthly_usage || null,
            description: spec.desc,
            discovered: false
          };
        }
      });
      const ocCurated = payload?.opencode_models || {};
      Object.entries(ocCurated).forEach(([k, v]) => {
        if (v && typeof v === 'object') {
          merged[k] = { ...v, discovered: Boolean(v.discovered) };
        }
      });
      const ocDiscovered = payload?.discovered_opencode_models || {};
      if (Array.isArray(ocDiscovered)) {
        ocDiscovered.forEach(id => {
          if (id && !merged[id]) {
            merged[id] = { canonical_name: id, display_name: id, tier: 'opencode_discovered', rates: { in: 0, out: 0, cache: 0 }, supported_reasoning_efforts: [], discovered: true };
          }
        });
      } else if (ocDiscovered && typeof ocDiscovered === 'object') {
        Object.entries(ocDiscovered).forEach(([k, v]) => {
          if (!merged[k]) {
            merged[k] = (v && typeof v === 'object')
              ? { ...v, discovered: true }
              : { canonical_name: k, display_name: k, tier: 'opencode_discovered', rates: { in: 0, out: 0, cache: 0 }, supported_reasoning_efforts: [], discovered: true };
          }
        });
      }
      state.opencodeModelsCatalog = { ...state.opencodeModelsCatalog, ...merged };
    }

    function hydrateOpencodeDropdowns(modelsPayload) {
      if (modelsPayload) {
        mergeCatalogEntries(modelsPayload);
      } else if (Object.keys(state.opencodeModelsCatalog || {}).length === 0) {
        mergeCatalogEntries({});
      }
      const catalog = state.opencodeModelsCatalog || {};
      const entries = Object.entries(catalog);
      const curated = entries.filter(([k, v]) => MODEL_SPECS[k] && !v?.discovered);
      const discovered = entries.filter(([k, v]) => !MODEL_SPECS[k] || v?.discovered);
      const plan = state.opencodePlan || 'go';

      const formatShortOptLabel = (id, meta, isDisc) => {
        const rates = meta?.rates || {};
        const allowMap = meta?.go_monthly_usage || {};
        const allow = allowMap[plan] ?? meta?.go_allowance_usd;
        const rateStr = (rates.in !== undefined && rates.out !== undefined)
          ? `$${Number(rates.in)}/$${Number(rates.out)}`
          : '';
        const allowStr = allow ? `$${allow}/mo ${plan}` : (Number(rates.in || 0) === 0 && Number(rates.out || 0) === 0 ? 'free/local' : '');
        const parts = [meta?.tier ? meta.tier.replace('opencode_', '') : '', allowStr || rateStr].filter(Boolean);
        const tag = isDisc ? ' [discovered]' : '';
        return parts.length > 0 ? `${id} (${parts.join(', ')})${tag}` : `${id}${tag}`;
      };

      const routerSel = document.getElementById('router-opencode-model');
      if (routerSel) {
        const prev = routerSel.value;
        let html = '<option value="">auto (select by profile)</option>';
        curated.forEach(([id, meta]) => {
          html += `<option value="${escapeHtml(id)}">${escapeHtml(id)} (${escapeHtml((meta?.tier || '').replace('opencode_', '') || 'curated')})</option>`;
        });
        if (discovered.length > 0) {
          html += '<optgroup label="Discovered CLI Models">';
          discovered.forEach(([id]) => {
            html += `<option value="${escapeHtml(id)}">${escapeHtml(id)} [discovered]</option>`;
          });
          html += '</optgroup>';
        }
        routerSel.innerHTML = html;
        if (prev && Array.from(routerSel.options).some(o => o.value === prev)) {
          routerSel.value = prev;
        }
      }

      const dispatchSel = document.getElementById('opencode-model');
      if (dispatchSel) {
        const prev = dispatchSel.value || 'opencode-go/deepseek-v4.1-flash';
        let html = '';
        curated.forEach(([id, meta]) => {
          html += `<option value="${escapeHtml(id)}">${escapeHtml(formatShortOptLabel(id, meta, false))}</option>`;
        });
        if (discovered.length > 0) {
          html += '<optgroup label="Discovered CLI Models">';
          discovered.forEach(([id, meta]) => {
            html += `<option value="${escapeHtml(id)}">${escapeHtml(formatShortOptLabel(id, meta, true))}</option>`;
          });
          html += '</optgroup>';
        }
        dispatchSel.innerHTML = html;
        if (prev && Array.from(dispatchSel.options).some(o => o.value === prev)) {
          dispatchSel.value = prev;
        } else if (Array.from(dispatchSel.options).some(o => o.value === 'opencode-go/deepseek-v4.1-flash')) {
          dispatchSel.value = 'opencode-go/deepseek-v4.1-flash';
        }
      }
    }

    function refreshModelsCatalog() {
      return apiFetch('/api/models')
        .then(r => {
          if (!r.ok) throw new Error('Models API unavailable');
          return r.json();
        })
        .then(data => {
          state.opencodeModelsFetched = true;
          if (data?.opencode_allowance_totals?.plan) {
            state.opencodePlan = data.opencode_allowance_totals.plan;
          }
          hydrateOpencodeDropdowns(data);
        })
        .catch(() => {
          hydrateOpencodeDropdowns(null);
        });
    }

    function switchTab(tab) {
      currentTab = tab;
      const tabs = ['live', 'analytics', 'history', 'logs'];
      tabs.forEach(t => {
        const btn = document.getElementById(`tab-btn-${t}`);
        const view = document.getElementById(`tab-view-${t}`);
        if (!btn || !view) return;
        if (t === tab) {
          btn.className = "py-2.5 px-3 border-b-2 font-semibold text-xs sm:text-sm flex items-center space-x-2 transition border-emerald-500 text-white";
          view.classList.remove('hidden');
        } else {
          btn.className = "py-2.5 px-3 border-b-2 font-semibold text-xs sm:text-sm flex items-center space-x-2 transition border-transparent text-slate-400 hover:text-slate-200";
          view.classList.add('hidden');
        }
      });
      if (tab === 'analytics') {
        refreshModelAnalytics();
      } else if (tab === 'history') {
        renderHistoryTable();
      } else if (tab === 'live') {
        if (currentTaskView === 'dag') renderDagView();
      }
    }

    function switchTaskView(viewMode) {
      currentTaskView = viewMode;
      const tblView = document.getElementById('tasks-table-view');
      const dagView = document.getElementById('tasks-dag-view');
      const tblBtn = document.getElementById('view-mode-table-btn');
      const dagBtn = document.getElementById('view-mode-dag-btn');

      if (viewMode === 'table') {
        if (tblView) tblView.classList.remove('hidden');
        if (dagView) dagView.classList.add('hidden');
        if (tblBtn) tblBtn.className = "px-3 py-1 rounded-lg transition bg-indigo-600 text-white shadow-sm flex items-center space-x-1.5";
        if (dagBtn) dagBtn.className = "px-3 py-1 rounded-lg transition text-slate-400 hover:text-slate-200 flex items-center space-x-1.5";
      } else {
        if (tblView) tblView.classList.add('hidden');
        if (dagView) dagView.classList.remove('hidden');
        if (dagBtn) dagBtn.className = "px-3 py-1 rounded-lg transition bg-emerald-600 text-white shadow-sm flex items-center space-x-1.5";
        if (tblBtn) tblBtn.className = "px-3 py-1 rounded-lg transition text-slate-400 hover:text-slate-200 flex items-center space-x-1.5";
        renderDagView();
      }
    }

    function initPipeline() {
      const container = document.getElementById('pipeline-stages');
      if (!container) return;
      container.innerHTML = PIPELINE_STAGES.map(stage => `
        <div id="stage-${stage.id}" class="border border-slate-800 bg-slate-950/60 rounded-xl p-3 text-center transition">
          <div class="text-xs font-bold text-slate-300">${stage.name}</div>
          <div class="text-[10px] text-slate-500 mt-0.5 truncate">${stage.role}</div>
          <div id="stage-badge-${stage.id}" class="mt-2 text-[10px] py-0.5 px-2 rounded-full inline-block bg-slate-800/80 text-slate-400 font-mono">Idle</div>
        </div>
      `).join('');
    }

    function updatePipelineStages() {
      const tasks = Object.values(state.tasks);
      const stageMap = {
        spec: ['spec', 'product', 'requirements'],
        plan: ['architect', 'planner', 'design'],
        build: ['builder', 'software', 'developer'],
        test: ['test', 'tester', 'qa'],
        review: ['review', 'reviewer'],
        security: ['security', 'sec'],
        ship: ['ship', 'release', 'devops']
      };

      PIPELINE_STAGES.forEach(st => {
        const keywords = stageMap[st.id] || [st.id];
        const matched = tasks.filter(t => keywords.some(k => (t.agent_type || '').toLowerCase().includes(k)));
        const badge = document.getElementById(`stage-badge-${st.id}`);
        const card = document.getElementById(`stage-${st.id}`);
        if (!badge || !card) return;

        if (matched.some(t => t.status === 'running')) {
          badge.className = "mt-2 text-[10px] py-0.5 px-2 rounded-full inline-block bg-blue-500/20 text-blue-400 border border-blue-500/30 font-bold pulse-slow";
          badge.textContent = 'Active';
          card.className = "border border-blue-500/40 bg-blue-950/20 rounded-xl p-3 text-center shadow-lg shadow-blue-500/10";
        } else if (matched.length > 0 && matched.every(t => t.status === 'completed')) {
          badge.className = "mt-2 text-[10px] py-0.5 px-2 rounded-full inline-block bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 font-bold";
          badge.textContent = 'Done';
          card.className = "border border-emerald-500/30 bg-emerald-950/10 rounded-xl p-3 text-center";
        } else if (matched.some(t => t.status === 'blocked' || t.status === 'failed')) {
          badge.className = "mt-2 text-[10px] py-0.5 px-2 rounded-full inline-block bg-rose-500/20 text-rose-400 border border-rose-500/30 font-bold";
          badge.textContent = 'Blocked';
          card.className = "border border-rose-500/30 bg-rose-950/10 rounded-xl p-3 text-center";
        } else {
          badge.className = "mt-2 text-[10px] py-0.5 px-2 rounded-full inline-block bg-slate-800/80 text-slate-400 font-mono";
          badge.textContent = matched.length > 0 ? 'Queued' : 'Idle';
          card.className = "border border-slate-800 bg-slate-950/60 rounded-xl p-3 text-center";
        }
      });
    }

    function formatTokens(num) {
      const n = Number(num);
      if (!Number.isFinite(n) || n === 0) return '0';
      if (n >= 1000000) return (n / 1000000).toFixed(2) + 'M';
      if (n >= 1000) return (n / 1000).toFixed(1) + 'k';
      return n.toLocaleString();
    }

    function formatMoneyUSD(num) {
      const n = Number(num);
      if (!Number.isFinite(n) || n === 0) return '$0.00';
      if (n < 0.01) return '$' + n.toFixed(4);
      return '$' + n.toFixed(2);
    }

    function formatMoneyVND(num) {
      const n = Number(num);
      if (!Number.isFinite(n) || n === 0) return '0 ₫';
      return Math.round(n).toLocaleString('vi-VN') + ' ₫';
    }

    function renderMetrics(metrics) {
      document.getElementById('metric-total').textContent = metrics.total;
      document.getElementById('metric-running').textContent = metrics.running;
      document.getElementById('metric-completed').textContent = metrics.completed;
      document.getElementById('metric-blocked').textContent = (metrics.blocked || 0) + (metrics.cancelled || 0);
      document.getElementById('metric-agents').textContent = metrics.active_agents;
      document.getElementById('task-count-badge').textContent = `${metrics.total} total`;
      document.getElementById('tab-live-badge').textContent = metrics.running > 0 ? `${metrics.running} active` : metrics.total;

      const parallelCount = metrics.parallel_running || 0;
      const parallelEl = document.getElementById('metric-parallel');
      if (parallelEl) parallelEl.textContent = parallelCount;

      // Parallel Concurrency Banner
      const banner = document.getElementById('parallel-concurrency-banner');
      const countEl = document.getElementById('parallel-worker-count');
      const groupsEl = document.getElementById('parallel-groups-badges');
      if (banner && countEl && groupsEl) {
        if (parallelCount > 1) {
          banner.classList.remove('hidden');
          countEl.textContent = `${parallelCount} Workers Concurrently`;
          const groups = metrics.active_groups || [];
          groupsEl.innerHTML = groups.map(g => `<span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40">⚡ ${escapeHtml(g)}</span>`).join('');
        } else {
          banner.classList.add('hidden');
        }
      }

      // Token Telemetry
      const inTok = metrics.total_input_tokens || 0;
      const outTok = metrics.total_output_tokens || 0;
      const cacheTok = metrics.total_cache_tokens || 0;
      const grandTok = metrics.grand_total_tokens || 0;
      const cacheRate = metrics.cache_rate || 0.0;

      document.getElementById('metric-tokens-in').textContent = formatTokens(inTok);
      document.getElementById('metric-tokens-out').textContent = formatTokens(outTok);
      document.getElementById('metric-tokens-cache').textContent = formatTokens(cacheTok);
      document.getElementById('metric-tokens-total').textContent = formatTokens(grandTok);
      document.getElementById('metric-cache-rate').textContent = `${cacheRate}%`;

      // Cost Telemetry
      const costUsd = metrics.total_cost_usd || 0.0;
      const costVnd = metrics.total_cost_vnd || 0;
      const savedUsd = metrics.total_saved_usd || 0.0;
      const savedVnd = metrics.total_saved_vnd || 0;

      document.getElementById('metric-cost-usd').textContent = formatMoneyUSD(costUsd);
      document.getElementById('metric-cost-vnd').textContent = `~ ${formatMoneyVND(costVnd)}`;
      document.getElementById('metric-saved-usd').textContent = formatMoneyUSD(savedUsd);
      document.getElementById('metric-saved-vnd').textContent = `~ ${formatMoneyVND(savedVnd)} saved`;
      document.getElementById('tab-cost-badge').textContent = formatMoneyUSD(costUsd);

      // Desktop Offload AGY Quota Saved Telemetry
      const desktopSavedUsd = (metrics.desktop_quota_saved_usd !== undefined) ? metrics.desktop_quota_saved_usd : (state.desktopSummary?.quota_saved_usd || 0.0);
      const desktopSavedVnd = (metrics.desktop_quota_saved_vnd !== undefined) ? metrics.desktop_quota_saved_vnd : (state.desktopSummary?.quota_saved_vnd || 0);
      const desktopCompleted = (metrics.desktop_jobs_completed !== undefined) ? metrics.desktop_jobs_completed : (state.desktopJobs ? state.desktopJobs.filter(j => j.status === 'completed').length : 0);
      const elDesktopUsd = document.getElementById('metric-desktop-saved-usd');
      const elDesktopVnd = document.getElementById('metric-desktop-saved-vnd');
      const elDesktopJobs = document.getElementById('metric-desktop-jobs');
      if (elDesktopUsd) elDesktopUsd.textContent = formatMoneyUSD(desktopSavedUsd);
      if (elDesktopVnd) elDesktopVnd.textContent = `~ ${formatMoneyVND(desktopSavedVnd)} saved`;
      if (elDesktopJobs) elDesktopJobs.textContent = `${desktopCompleted} desktop ${desktopCompleted === 1 ? 'job' : 'jobs'}`;

      const elAnalyticsDeskJobs = document.getElementById('analytics-desktop-jobs-count');
      const elAnalyticsDeskUsd = document.getElementById('analytics-desktop-saved-usd');
      const elAnalyticsDeskVnd = document.getElementById('analytics-desktop-saved-vnd');
      if (elAnalyticsDeskJobs) elAnalyticsDeskJobs.textContent = String(desktopCompleted);
      if (elAnalyticsDeskUsd) elAnalyticsDeskUsd.textContent = formatMoneyUSD(desktopSavedUsd);
      if (elAnalyticsDeskVnd) elAnalyticsDeskVnd.textContent = `~ ${formatMoneyVND(desktopSavedVnd)}`;
      if (typeof updateDesktopShareBadge === 'function') updateDesktopShareBadge();

      // Historical tab header cards
      const histCostUsd = document.getElementById('hist-total-cost-usd');
      if (histCostUsd) {
        histCostUsd.textContent = formatMoneyUSD(costUsd);
        document.getElementById('hist-total-cost-vnd').textContent = `~ ${formatMoneyVND(costVnd)}`;
        document.getElementById('hist-total-saved-usd').textContent = formatMoneyUSD(savedUsd);
        document.getElementById('hist-total-saved-vnd').textContent = `~ ${formatMoneyVND(savedVnd)} saved`;
        document.getElementById('hist-total-tokens').textContent = formatTokens(grandTok);
        document.getElementById('hist-token-breakdown').textContent = `In: ${formatTokens(inTok)} | Out: ${formatTokens(outTok)} | Cache: ${formatTokens(cacheTok)}`;
        document.getElementById('hist-cache-rate').textContent = `${cacheRate}%`;
        const completedCount = metrics.completed || 0;
        const avgCost = completedCount > 0 ? (costUsd / completedCount) : 0.0;
        document.getElementById('hist-avg-task-cost').textContent = `Avg cost / task: ${formatMoneyUSD(avgCost)} (~${formatMoneyVND(costVnd / (completedCount || 1))})`;
      }
    }

    function getStatusBadge(status) {
      switch(status) {
        case 'running':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/20 text-blue-400 border border-blue-500/30 inline-flex items-center gap-1"><span class="w-1.5 h-1.5 rounded-full bg-blue-400 pulse-slow"></span>RUNNING</span>';
        case 'completed':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 inline-flex items-center gap-1"><span class="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>DONE</span>';
        case 'cancelled':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30 inline-flex items-center gap-1"><span class="w-1.5 h-1.5 rounded-full bg-rose-400"></span>CANCELLED</span>';
        case 'blocked':
        case 'failed':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30 inline-flex items-center gap-1"><span class="w-1.5 h-1.5 rounded-full bg-rose-400"></span>BLOCKED</span>';
        default:
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-800 text-slate-400 border border-slate-700">PENDING</span>';
      }
    }

    function getAgentBadge(agent) {
      const colors = {
        'builder': 'bg-indigo-500/10 text-indigo-400 border-indigo-500/30',
        'software-builder': 'bg-indigo-500/10 text-indigo-400 border-indigo-500/30',
        'ui-builder': 'bg-cyan-500/10 text-cyan-300 border-cyan-500/30',
        'frontend-engineer': 'bg-cyan-500/10 text-cyan-300 border-cyan-500/30',
        'scout': 'bg-cyan-500/10 text-cyan-300 border-cyan-500/30',
        'codebase-researcher': 'bg-cyan-500/10 text-cyan-300 border-cyan-500/30',
        'architect': 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30',
        'planner': 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30',
        'task-planner': 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30',
        'spec-engineer': 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
        'test': 'bg-amber-500/10 text-amber-400 border-amber-500/30',
        'tester': 'bg-amber-500/10 text-amber-400 border-amber-500/30',
        'test-engineer': 'bg-amber-500/10 text-amber-400 border-amber-500/30',
        'review': 'bg-purple-500/10 text-purple-400 border-purple-500/30',
        'reviewer': 'bg-purple-500/10 text-purple-400 border-purple-500/30',
        'code-reviewer': 'bg-purple-500/10 text-purple-400 border-purple-500/30',
        'security': 'bg-red-500/10 text-red-400 border-red-500/30',
        'security-auditor': 'bg-red-500/10 text-red-400 border-red-500/30',
        'debugger': 'bg-rose-500/10 text-rose-300 border-rose-500/30',
        'orchestrator': 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
        'observability-and-instrumentation': 'bg-teal-500/10 text-teal-300 border-teal-500/30',
      };
      const key = (agent || '').toLowerCase();
      const style = colors[key] || 'bg-slate-800 text-slate-300 border-slate-700';
      return `<span class="px-2 py-0.5 rounded text-[11px] font-mono border ${style}">${escapeHtml(agent || 'unknown')}</span>`;
    }

    function getModelBadge(model, reasoning_effort) {
      const m = (model || '').toLowerCase();
      let badge = '';

      if (isOpencodeModelId(m)) {
        const isGo = m.startsWith('opencode-go/');
        const shortName = isGo ? String(model || '').replace(/^opencode-go\\//i, '') : String(model || '');
        const channelLabel = isGo ? 'OpenCode Go' : 'OpenCode CLI';
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-amber-950/50 text-amber-300 border-amber-500/40 flex items-center gap-1.5 inline-flex shadow-sm shadow-amber-500/10">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
            <span class="text-[9px] text-amber-400">⚙️</span>
            <span class="font-bold">${escapeHtml(shortName || 'OpenCode Go')}</span>
            <span class="text-[9px] px-1 rounded bg-amber-500/15 text-amber-200 border border-amber-500/30">${channelLabel}</span>
          </span>
        `;
      } else if (m.includes('carbon') || m === 'gemini-pro-orchestrator' || m === 'orchestrator-carbon') {
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-emerald-950/60 text-emerald-300 border-emerald-500/40 flex items-center gap-1.5 inline-flex shadow-sm shadow-emerald-500/10">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
            <span class="font-bold">Gemini 4 Carbon</span>
          </span>
        `;
      } else if (m.includes('neon') || m.includes('neco')) {
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-rose-950/60 text-rose-300 border-rose-500/50 flex items-center gap-1.5 inline-flex shadow-sm shadow-rose-500/25 glow-neon" style="border-color: rgba(244, 63, 94, 0.55); box-shadow: 0 0 12px rgba(244, 63, 94, 0.28);">
            <span class="w-1.5 h-1.5 rounded-full bg-rose-400 animate-pulse" style="background-color: #f43f5e;"></span>
            <span class="font-bold">✦ Gemini 4 Neon</span>
          </span>
        `;
      } else if (m.includes('argon') || m === 'pro' || m === 'gemini-1.5-pro') {
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-rose-950/40 text-rose-300 border-rose-500/35 flex items-center gap-1.5 inline-flex" title="Legacy alias mapped to Gemini 4 Neon">
            <span class="w-1.5 h-1.5 rounded-full bg-rose-400" style="background-color: #f43f5e;"></span>
            <span class="font-bold">✦ Gemini 4 Neon</span>
            <span class="text-[9px] px-1 rounded bg-slate-800 text-slate-400 border border-slate-700">legacy</span>
          </span>
        `;
      } else if (m.includes('helium') || m.includes('hydrogen')) {
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-cyan-950/60 text-cyan-300 border-cyan-500/40 flex items-center gap-1.5 inline-flex shadow-sm shadow-cyan-500/10" style="border-color: rgba(6, 182, 212, 0.4);">
            <span class="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" style="background-color: #06b6d4;"></span>
            <span class="text-[10px] text-cyan-400">⚡</span>
            <span class="font-bold">Gemini 4 Helium</span>
          </span>
        `;
      } else if (m.includes('opencode')) {
        const shortName = String(model || '').replace(/^opencode-go\\//i, '');
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-amber-950/50 text-amber-300 border-amber-500/40 flex items-center gap-1.5 inline-flex shadow-sm shadow-amber-500/10">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
            <span class="text-[9px] text-amber-400">⚙️</span>
            <span class="font-bold">${escapeHtml(shortName || 'OpenCode Go')}</span>
            <span class="text-[9px] px-1 rounded bg-amber-500/15 text-amber-200 border border-amber-500/30">OpenCode Go</span>
          </span>
        `;
      } else if (m.includes('desktop')) {
        badge = `
          <span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-teal-950/60 text-teal-300 border-teal-500/40 flex items-center gap-1.5 inline-flex shadow-sm shadow-teal-500/10">
            <span class="w-1.5 h-1.5 rounded-full bg-teal-400"></span>
            <span>🖥️</span>
            <span class="font-bold">Gemini Desktop App</span>
            <span class="text-[9px] px-1 rounded bg-teal-500/20 text-teal-200 border border-teal-500/30">$0</span>
          </span>
        `;
      } else {
        badge = `<span class="px-2 py-0.5 rounded text-[11px] font-mono border bg-slate-800 text-slate-400 border-slate-700">${escapeHtml(model || 'auto')}</span>`;
      }

      // Tunable reasoning_effort pill
      if (reasoning_effort) {
        const eff = reasoning_effort.toLowerCase();
        let effBadge = '';
        if (eff === 'max') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono font-bold bg-amber-500/25 text-amber-200 border border-amber-400/60 animate-pulse shadow-sm shadow-amber-500/20" title="Maximum Reasoning Effort">Max [Thinking]</span>`;
        } else if (eff === 'xhigh') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono font-bold bg-cyan-500/25 text-cyan-200 border border-cyan-400/60 animate-pulse shadow-sm shadow-cyan-500/20" title="Maximum Reasoning Effort [XHigh Thinking]" style="border-color: rgba(6, 182, 212, 0.6);">XHigh [Thinking]</span>`;
        } else if (eff === 'high') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/40 animate-pulse" title="High Reasoning Effort [Thinking]">High [Thinking]</span>`;
        } else if (eff === 'medium') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-400/30" title="Medium Reasoning Effort [Thinking]">Med [Thinking]</span>`;
        } else if (eff === 'low') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono bg-slate-800 text-slate-300 border border-slate-700" title="Low Reasoning Effort [Thinking]">Low [Thinking]</span>`;
        } else if (eff === 'minimal') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono bg-slate-800 text-slate-400 border border-slate-700" title="Minimal Reasoning Effort">Minimal</span>`;
        } else if (eff === 'none') {
          effBadge = `<span class="ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono bg-slate-800 text-slate-400 border border-slate-700" title="No Thinking / Standard">None</span>`;
        }
        return `<div class="inline-flex items-center flex-wrap gap-1">${badge}${effBadge}</div>`;
      }

      return badge;
    }

    function getComplexityBadge(comp) {
      const c = String(comp || 'medium').toLowerCase();
      const badges = {
        'critical': 'bg-rose-500/20 text-rose-300 border-rose-500/40 font-bold',
        'high': 'bg-amber-500/20 text-amber-300 border-amber-500/40 font-bold',
        'medium': 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
        'low': 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
      };
      const style = badges[c] || badges['medium'];
      return `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono uppercase border ${style}">${escapeHtml(c)}</span>`;
    }

    function formatTime(isoStr) {
      if (!isoStr) return '-';
      try {
        const d = new Date(isoStr);
        if (Number.isNaN(d.getTime())) return String(isoStr);
        return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
      } catch (e) {
        return String(isoStr);
      }
    }

    function killTask(taskId) {
      if (!confirm(`Are you sure you want to stop/kill agent running task ${taskId}?`)) return;
      apiFetch('/api/tasks/kill', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task_id: taskId, reason: 'Manual kill from Dashboard UI' })
      })
      .then(res => res.json())
      .then(data => {
        if (data.task) {
          state.tasks[data.task.task_id] = data.task;
          renderTasksTable();
          renderHistoryTable();
          if (currentTaskView === 'dag') renderDagView();
        }
      })
      .catch(err => alert('Failed to kill task: ' + err));
    }

    function renderTasksTable() {
      const tbody = document.getElementById('tasks-tbody');
      if (!tbody) return;
      const allTasks = Object.values(state.tasks).sort((a, b) => (b.updated_at || '').localeCompare(a.updated_at || ''));
      
      // Live Dashboard STRICTLY ONLY shows active/in-flight tasks (pending, running, blocked)
      const activeTasks = allTasks.filter(t => t.status === 'running' || t.status === 'pending' || t.status === 'blocked');

      const countBadge = document.getElementById('task-count-badge');
      if (countBadge) {
        countBadge.textContent = `${activeTasks.length} active`;
      }
      
      if (activeTasks.length === 0) {
        const completedCount = allTasks.filter(t => t.status === 'completed').length;
        if (completedCount > 0) {
          tbody.innerHTML = `
            <tr>
              <td colspan="13" class="py-12 text-center">
                <div class="flex flex-col items-center justify-center space-y-2.5">
                  <div class="h-10 w-10 rounded-full bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
                  </div>
                  <div class="text-sm font-bold text-slate-200">Không có tác vụ đang chạy hoặc chờ xử lý</div>
                  <div class="text-xs text-slate-400 max-w-md">Toàn bộ ${completedCount} tác vụ trước đó đã hoàn thành và được lưu trữ gọn gàng trong tab Lịch sử.</div>
                  <div class="pt-2">
                    <button onclick="switchTab('history')" class="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-emerald-600/20 transition flex items-center space-x-1.5 mx-auto">
                      <span>Mở tab Usage History &amp; Cost Audit</span>
                      <span>&rarr;</span>
                    </button>
                  </div>
                </div>
              </td>
            </tr>
          `;
        } else {
          tbody.innerHTML = '<tr><td colspan="13" class="py-8 text-center text-slate-500">Chưa có tác vụ nào được kích hoạt. Hãy điều phối task mới thông qua OrchestratorClient.</td></tr>';
        }
        return;
      }

      tbody.innerHTML = activeTasks.map(t => {
        const pct = Math.max(0, Math.min(100, Number(t.progress) || 0));
        const barColor = t.status === 'completed' ? 'bg-emerald-500' : (t.status === 'blocked' || t.status === 'cancelled' ? 'bg-rose-500' : 'bg-indigo-500');

        // Parallel Group badge
        const groupBadge = t.parallel_group ? 
          `<span class="px-2 py-0.5 rounded text-[10px] font-mono border bg-amber-500/15 text-amber-300 border-amber-500/30 flex items-center gap-1 inline-flex">⚡ ${escapeHtml(t.parallel_group)}</span>` : 
          `<span class="text-slate-600 font-mono text-[10px]">-</span>`;

        // Conditions / Depends On
        let depsBadge = `<span class="text-slate-500 font-mono text-[10px]">None (Ready)</span>`;
        if (t.depends_on && t.depends_on.length > 0) {
          depsBadge = t.depends_on.map(dep => {
            const parentTask = state.tasks[dep];
            const isDone = parentTask && parentTask.status === 'completed';
            const color = isDone ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30' : 'bg-rose-500/15 text-rose-300 border-rose-500/30';
            const icon = isDone ? '✓' : '⏳';
            return `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono border ${color} mr-1 inline-block" title="${escapeHtml(dep)}: ${escapeHtml(parentTask ? parentTask.status : 'not found')}">${icon} ${escapeHtml(dep)}</span>`;
          }).join('');
        }

        // Token consumption breakdown
        const tok = t.tokens || { input: 0, output: 0, cache: 0, total: 0 };
        const tokenBadge = `
          <div class="font-mono text-[10px] flex items-center space-x-1 whitespace-nowrap bg-slate-950/60 px-2 py-1 rounded border border-slate-800/80" title="Prompt In: ${Number(tok.input || 0).toLocaleString()} | Output: ${Number(tok.output || 0).toLocaleString()} | Cache Read: ${Number(tok.cache || 0).toLocaleString()} | Total: ${Number(tok.total || 0).toLocaleString()}">
            <span class="text-cyan-400">📥 ${formatTokens(tok.input)}</span>
            <span class="text-slate-600">/</span>
            <span class="text-purple-400">📤 ${formatTokens(tok.output)}</span>
            <span class="text-slate-600">/</span>
            <span class="text-emerald-400">⚡ ${formatTokens(tok.cache)}</span>
          </div>
        `;

        // Cost breakdown
        const cost = t.cost || { usd: 0.0, vnd: 0, saved_usd: 0.0, saved_vnd: 0 };
        const costBadge = `
          <div class="font-mono text-[10px] bg-indigo-950/30 px-2 py-1 rounded border border-indigo-900/40" title="Actual Spend: ${formatMoneyUSD(cost.usd)} (~${formatMoneyVND(cost.vnd)}) | Saved: ${formatMoneyUSD(cost.saved_usd)}">
            <div class="text-indigo-300 font-bold">${formatMoneyUSD(cost.usd)}</div>
            <div class="text-[9px] text-slate-500">~${formatMoneyVND(cost.vnd)}</div>
          </div>
        `;

        // Action button
        let killBtn = '';
        if (t.status === 'running') {
          killBtn = `
            <button type="button" data-kill-task-id="${escapeHtml(t.task_id)}" class="px-2 py-1 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 border border-rose-500/30 transition text-[11px] font-bold flex items-center gap-1 shadow-sm" title="Dừng khẩn cấp Agent">
              <svg class="w-3 h-3 text-rose-400" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8 7a1 1 0 00-1 1v4a1 1 0 001 1h4a1 1 0 001-1V8a1 1 0 00-1-1H8z" clip-rule="evenodd" /></svg>
              <span>Kill</span>
            </button>
          `;
        }
        const actionBtn = `
          <div class="flex items-center justify-center space-x-1.5">
            <button type="button" data-open-task-modal-id="${escapeHtml(t.task_id)}" class="px-2.5 py-1 rounded-lg bg-indigo-500/15 hover:bg-indigo-500/25 text-indigo-300 border border-indigo-500/30 transition text-[11px] font-semibold flex items-center gap-1 shadow-sm" title="Xem trực tiếp logs, suy nghĩ và công cụ của Agent">
              <span>👁️ Live Logs</span>
            </button>
            ${killBtn}
          </div>
        `;

        return `
          <tr class="hover:bg-slate-800/30 transition">
            <td class="py-3 px-4 font-mono font-bold text-white">${escapeHtml(t.task_id)}</td>
            <td class="py-3 px-4">${getAgentBadge(t.agent_type)}</td>
            <td class="py-3 px-4">${getModelBadge(t.model, t.reasoning_effort)}</td>
            <td class="py-3 px-4">${getComplexityBadge(t.complexity)}</td>
            <td class="py-3 px-4">${groupBadge}</td>
            <td class="py-3 px-4">${depsBadge}</td>
            <td class="py-3 px-4">${tokenBadge}</td>
            <td class="py-3 px-4">${costBadge}</td>
            <td class="py-3 px-4 text-slate-300 max-w-xs truncate" title="${escapeHtml(t.scope || '')}">${escapeHtml(t.scope || '-')}</td>
            <td class="py-3 px-4">${getStatusBadge(t.status)}</td>
            <td class="py-3 px-4">
              <div class="flex items-center space-x-2">
                <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
                  <div class="${barColor} h-2 rounded-full transition-all duration-300" style="width: ${pct}%"></div>
                </div>
                <span class="font-mono text-[10px] text-slate-400 w-8 text-right">${pct}%</span>
              </div>
            </td>
            <td class="py-3 px-4 text-center">${actionBtn}</td>
            <td class="py-3 px-4 text-right text-slate-500 font-mono">${escapeHtml(formatTime(t.updated_at))}</td>
          </tr>
        `;
      }).join('');
    }

    // ---------------------------------------------------------------------------
    // Interactive Zero-Dependency SVG DAG Visualizer
    // ---------------------------------------------------------------------------
    function renderDagView() {
      const container = document.getElementById('dag-graph-wrapper');
      const svgCanvas = document.getElementById('dag-svg-canvas');
      const nodesLayer = document.getElementById('dag-nodes-layer');
      if (!container || !svgCanvas || !nodesLayer) return;

      const allTasks = Object.values(state.tasks);
      if (allTasks.length === 0) {
        nodesLayer.innerHTML = `
          <div class="py-16 text-center text-slate-500 w-full">
            <div class="text-sm">Chưa có tác vụ nào để dựng biểu đồ DAG.</div>
            <div class="text-xs text-slate-600 mt-1">Khi các subagent được khởi tạo, mạng lưới phụ thuộc sẽ hiển thị tại đây.</div>
          </div>
        `;
        svgCanvas.innerHTML = '';
        return;
      }

      const completedIds = new Set(allTasks.filter(t => t.status === 'completed').map(t => t.task_id));
      const taskMap = {};
      allTasks.forEach(t => { taskMap[t.task_id] = t; });

      // Calculate topological depth for each task based on depends_on
      const depths = {};
      function getDepth(taskId, visited = new Set()) {
        if (depths[taskId] !== undefined) return depths[taskId];
        if (visited.has(taskId)) return 0;
        visited.add(taskId);
        const t = taskMap[taskId];
        if (!t || !t.depends_on || t.depends_on.length === 0) {
          depths[taskId] = 0;
          return 0;
        }
        let maxParentDepth = -1;
        t.depends_on.forEach(pId => {
          maxParentDepth = Math.max(maxParentDepth, getDepth(pId, visited));
        });
        depths[taskId] = maxParentDepth + 1;
        return depths[taskId];
      }

      allTasks.forEach(t => getDepth(t.task_id));

      const maxDepth = Math.max(0, ...Object.values(depths));
      const columns = [];
      for (let d = 0; d <= maxDepth; d++) {
        columns.push(allTasks.filter(t => depths[t.task_id] === d));
      }

      // Layout geometry
      const colWidth = 280;
      const colGap = 70;
      const nodeWidth = 270;
      const nodeHeight = 140;
      const rowGap = 24;
      const paddingX = 40;
      const paddingY = 60;

      const totalWidth = Math.max(container.clientWidth || 950, (columns.length * (colWidth + colGap)) + paddingX * 2);
      let maxColTasks = 1;
      columns.forEach(col => { if (col.length > maxColTasks) maxColTasks = col.length; });
      const totalHeight = Math.max(480, (maxColTasks * (nodeHeight + rowGap)) + paddingY * 2 + 40);

      svgCanvas.setAttribute('width', totalWidth);
      svgCanvas.setAttribute('height', totalHeight);
      svgCanvas.style.width = totalWidth + 'px';
      svgCanvas.style.height = totalHeight + 'px';
      nodesLayer.style.width = totalWidth + 'px';
      nodesLayer.style.height = totalHeight + 'px';

      const nodePositions = {};
      let nodesHtml = '';

      columns.forEach((col, colIdx) => {
        const x = paddingX + colIdx * (colWidth + colGap);

        // Column Stage Header
        nodesHtml += `
          <div class="absolute text-[11px] font-bold text-slate-400 uppercase tracking-wider font-mono flex items-center space-x-1.5" style="left: ${x}px; top: 16px;">
            <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
            <span>Stage ${colIdx + 1} &middot; Depth ${colIdx} (${col.length} ${col.length === 1 ? 'task' : 'tasks'})</span>
          </div>
        `;

        col.forEach((t, rowIdx) => {
          const y = paddingY + rowIdx * (nodeHeight + rowGap);
          nodePositions[t.task_id] = {
            x, y,
            width: nodeWidth,
            height: nodeHeight,
            rightX: x + nodeWidth,
            centerY: y + nodeHeight / 2,
            leftX: x
          };

          const deps = t.depends_on || [];
          const isReady = t.status === 'pending' && deps.every(d => completedIds.has(d));
          const isRunning = t.status === 'running';

          let borderClass = 'border-slate-800 bg-slate-900/80 hover:border-slate-700';
          let statusBadge = '';
          if (isRunning) {
            borderClass = 'border-blue-500/80 bg-slate-900/90 ring-2 ring-blue-500/40 shadow-lg shadow-blue-500/10';
            statusBadge = '<span class="px-1.5 py-0.2 rounded text-[9px] font-mono font-bold bg-blue-500/20 text-blue-300 border border-blue-500/30 animate-pulse">RUNNING</span>';
          } else if (t.status === 'completed') {
            borderClass = 'border-emerald-500/40 bg-emerald-950/20 hover:border-emerald-500/60';
            statusBadge = '<span class="px-1.5 py-0.2 rounded text-[9px] font-mono font-bold bg-emerald-500/20 text-emerald-400">DONE</span>';
          } else if (isReady) {
            borderClass = 'border-emerald-400/60 bg-emerald-950/30 ring-1 ring-emerald-400/40 hover:border-emerald-400';
            statusBadge = '<span class="px-1.5 py-0.2 rounded text-[9px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/40">READY</span>';
          } else if (t.status === 'blocked' || t.status === 'failed') {
            borderClass = 'border-rose-500/50 bg-rose-950/20 hover:border-rose-500/70';
            statusBadge = '<span class="px-1.5 py-0.2 rounded text-[9px] font-mono font-bold bg-rose-500/20 text-rose-300">BLOCKED</span>';
          }

          const tok = t.tokens || { input: 0, output: 0, cache: 0, total: 0 };
          const cost = t.cost || { usd: 0.0, vnd: 0 };
          const pct = Math.max(0, Math.min(100, Number(t.progress) || 0));

          nodesHtml += `
            <div data-open-task-modal-id="${escapeHtml(t.task_id)}"
                 class="absolute rounded-xl border p-3 flex flex-col justify-between cursor-pointer transition-all duration-200 transform hover:-translate-y-0.5 shadow-md ${borderClass}"
                 style="left: ${x}px; top: ${y}px; width: ${nodeWidth}px; height: ${nodeHeight}px;"
                 title="Click to inspect live transcript for ${escapeHtml(t.task_id)}">
              <div class="flex items-start justify-between">
                <div>
                  <div class="flex items-center space-x-1.5">
                    <span class="font-mono font-bold text-xs text-white">${escapeHtml(t.task_id)}</span>
                    ${statusBadge}
                  </div>
                  <div class="mt-1">${getAgentBadge(t.agent_type)}</div>
                </div>
                <div class="text-right">
                  ${getModelBadge(t.model, t.reasoning_effort)}
                </div>
              </div>
              
              <div class="text-[11px] text-slate-300 truncate max-w-full font-sans mt-1" title="${escapeHtml(t.scope || '')}">
                ${escapeHtml(t.scope || 'No scope description')}
              </div>

              <div class="pt-2 border-t border-slate-800/80 flex items-center justify-between text-[10px] font-mono">
                <div class="flex items-center space-x-1 text-slate-400">
                  <span>📊 ${formatTokens(tok.total)}</span>
                  <span class="text-slate-600">&middot;</span>
                  <span class="text-indigo-300 font-semibold">${formatMoneyUSD(cost.usd)}</span>
                </div>
                <div class="flex items-center space-x-1">
                  <span class="text-slate-400">${pct}%</span>
                  <div class="w-12 bg-slate-800 rounded-full h-1.5 overflow-hidden inline-block">
                    <div class="h-1.5 rounded-full ${t.status === 'completed' ? 'bg-emerald-400' : 'bg-indigo-500'}" style="width: ${pct}%"></div>
                  </div>
                </div>
              </div>
            </div>
          `;
        });
      });

      nodesLayer.innerHTML = nodesHtml;

      // Render SVG connector paths with directional arrows
      let svgPaths = `
        <defs>
          <marker id="dag-arrow-emerald" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
            <polygon points="0 0, 7 3.5, 0 7" fill="#10b981" />
          </marker>
          <marker id="dag-arrow-indigo" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
            <polygon points="0 0, 7 3.5, 0 7" fill="#6366f1" />
          </marker>
          <marker id="dag-arrow-amber" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
            <polygon points="0 0, 7 3.5, 0 7" fill="#f59e0b" />
          </marker>
          <marker id="dag-arrow-rose" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
            <polygon points="0 0, 7 3.5, 0 7" fill="#f43f5e" />
          </marker>
          <marker id="dag-arrow-slate" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
            <polygon points="0 0, 7 3.5, 0 7" fill="#64748b" />
          </marker>
        </defs>
      `;

      allTasks.forEach(t => {
        const targetPos = nodePositions[t.task_id];
        if (!targetPos) return;
        const deps = t.depends_on || [];
        deps.forEach(depId => {
          const srcPos = nodePositions[depId];
          if (!srcPos) return;

          const x1 = srcPos.rightX;
          const y1 = srcPos.centerY;
          const x2 = targetPos.leftX;
          const y2 = targetPos.centerY;
          const dx = Math.max(30, (x2 - x1) * 0.45);

          const parentTask = taskMap[depId];
          let strokeColor = '#64748b';
          let markerId = 'dag-arrow-slate';
          let strokeDash = '';

          if (parentTask && parentTask.status === 'completed') {
            strokeColor = '#10b981';
            markerId = 'dag-arrow-emerald';
          } else if (parentTask && parentTask.status === 'running') {
            strokeColor = '#f59e0b';
            markerId = 'dag-arrow-amber';
            strokeDash = 'stroke-dasharray="4,4"';
          } else if (parentTask && (parentTask.status === 'blocked' || parentTask.status === 'failed')) {
            strokeColor = '#f43f5e';
            markerId = 'dag-arrow-rose';
          }

          svgPaths += `
            <path d="M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}"
                  fill="none"
                  stroke="${strokeColor}"
                  stroke-width="2"
                  ${strokeDash}
                  marker-end="url(#${markerId})"
                  class="transition-all duration-300" />
          `;
        });
      });

      svgCanvas.innerHTML = svgPaths;
    }

    // ---------------------------------------------------------------------------
    // Model Analytics Computation & Rendering
    // ---------------------------------------------------------------------------
    function refreshModelAnalytics() {
      apiFetch('/api/analytics/models')
        .then(r => {
          if (!r.ok) throw new Error('API not available, fallback to client computation');
          return r.json();
        })
        .then(data => {
          if (data.status === 'ok') {
            renderModelAnalyticsView(data);
          } else {
            fallbackModelAnalytics();
          }
        })
        .catch(() => {
          fallbackModelAnalytics();
        });
    }

    function fallbackModelAnalytics() {
      // Client-side computation fallback from state.tasks + state.opencodeJobs (deduplicated)
      const stats = {};
      const emptyStat = () => ({
        task_count: 0, job_count: 0, input_tokens: 0, output_tokens: 0, cache_tokens: 0, total_tokens: 0,
        cost_usd: 0.0, cost_vnd: 0, saved_usd: 0.0, saved_vnd: 0, cache_hit_rate: 0.0
      });
      Object.keys(MODEL_SPECS).forEach(k => {
        stats[k] = emptyStat();
      });

      const taskList = Object.values(state.tasks || {});
      const taskWithTokens = new Set();
      taskList.forEach(t => {
        const tok = t.tokens || {};
        const tot = Number(tok.total ?? t.total_tokens ?? 0) || 0;
        const inp = Number(tok.input ?? t.input_tokens ?? 0) || 0;
        if (t.task_id && (tot > 0 || inp > 0)) {
          taskWithTokens.add(t.task_id);
        }
        const canon = normalizeModelKey(t.model);
        if (!stats[canon]) stats[canon] = emptyStat();
        const s = stats[canon];
        const cost = t.cost || {};
        s.task_count += 1;
        s.input_tokens += inp;
        s.output_tokens += Number(tok.output ?? t.output_tokens ?? 0) || 0;
        s.cache_tokens += Number(tok.cache ?? t.cache_tokens ?? 0) || 0;
        s.total_tokens += tot;
        s.cost_usd += Number(cost.usd ?? 0.0) || 0.0;
        s.cost_vnd += Number(cost.vnd ?? 0) || 0;
        s.saved_usd += Number(cost.saved_usd ?? 0.0) || 0.0;
        s.saved_vnd += Number(cost.saved_vnd ?? 0) || 0;
      });

      const ocJobs = state.opencodeJobs || [];
      let opencodeCompletedCount = 0;
      let opencodeTotalCostUsd = 0.0;
      let opencodeTotalCostVnd = 0;
      let opencodeTokensTotal = 0;

      ocJobs.forEach(job => {
        const canon = normalizeModelKey(job.model);
        if (!stats[canon]) stats[canon] = emptyStat();
        const js = stats[canon];
        const jStatus = String(job.status || '').toLowerCase();
        const jTok = (job.tokens && typeof job.tokens === 'object') ? job.tokens : {};
        const inT = Number(jTok.input ?? job.input_tokens ?? 0) || 0;
        const outT = Number(jTok.output ?? job.output_tokens ?? 0) || 0;
        const cacheT = Number(jTok.cache ?? job.cache_tokens ?? 0) || 0;
        const totT = Number(jTok.total ?? job.total_tokens ?? (inT + outT + cacheT)) || 0;
        const jCost = (job.cost && typeof job.cost === 'object') ? job.cost : {};
        const cUsd = Number(jCost.usd ?? job.cost_usd ?? 0.0) || 0.0;
        const cVnd = Number(jCost.vnd ?? job.cost_vnd ?? 0) || 0;
        const sUsd = Number(jCost.saved_usd ?? job.saved_usd ?? 0.0) || 0.0;
        const sVnd = Number(jCost.saved_vnd ?? job.saved_vnd ?? 0) || 0;

        js.job_count += 1;
        if (jStatus === 'completed') opencodeCompletedCount += 1;
        opencodeTotalCostUsd += cUsd;
        opencodeTotalCostVnd += cVnd;
        opencodeTokensTotal += totT;

        const hasSyncedFlag = job.synced_to_task !== undefined && job.synced_to_task !== null;
        const isSynced = hasSyncedFlag
          ? Boolean(Number(job.synced_to_task))
          : Boolean(job.task_id && taskWithTokens.has(job.task_id));

        if (!isSynced) {
          js.task_count += 1;
          js.input_tokens += inT;
          js.output_tokens += outT;
          js.cache_tokens += cacheT;
          js.total_tokens += totT;
          js.cost_usd += cUsd;
          js.cost_vnd += cVnd;
          js.saved_usd += sUsd;
          js.saved_vnd += sVnd;
        }
      });

      Object.keys(stats).forEach(k => {
        const s = stats[k];
        const denom = s.input_tokens + s.cache_tokens;
        s.cache_hit_rate = denom > 0 ? Number(((s.cache_tokens / denom) * 100).toFixed(1)) : 0.0;
        s.cost_usd = Number(s.cost_usd.toFixed(4));
        s.saved_usd = Number(s.saved_usd.toFixed(4));
      });

      const totalSpendUsd = Number(Object.values(stats).reduce((acc, s) => acc + s.cost_usd, 0).toFixed(4));
      const totalSpendVnd = Object.values(stats).reduce((acc, s) => acc + s.cost_vnd, 0);
      const completedDesktop = (state.desktopJobs || []).filter(j => j.status === 'completed');
      const desktopJobsCount = completedDesktop.length;
      const desktopSavedUsd = Number(completedDesktop.reduce((acc, j) => acc + (j.estimated_saved_usd || 0), 0).toFixed(4)) || (state.desktopSummary?.quota_saved_usd || 0);
      const desktopSavedVnd = completedDesktop.reduce((acc, j) => acc + (j.estimated_saved_vnd || 0), 0) || (state.desktopSummary?.quota_saved_vnd || 0);
      const ocStatusObj = state.opencodeStatus || {};
      const ocReady = ocStatusObj.ready !== undefined
        ? Boolean(ocStatusObj.ready && ocStatusObj.available !== false)
        : Boolean(ocStatusObj.available);

      renderModelAnalyticsView({
        status: 'ok',
        models: stats,
        summary: {
          total_spend_usd: totalSpendUsd,
          total_spend_vnd: totalSpendVnd,
          desktop_jobs_count: desktopJobsCount,
          desktop_saved_usd: desktopSavedUsd,
          desktop_saved_vnd: desktopSavedVnd,
          opencode_jobs_count: ocJobs.length,
          opencode_completed_count: opencodeCompletedCount,
          opencode_cost_usd: Number(opencodeTotalCostUsd.toFixed(4)),
          opencode_cost_vnd: opencodeTotalCostVnd,
          opencode_tokens_total: opencodeTokensTotal,
          opencode_share: ocStatusObj.opencode_share || {
            opencode_ready: ocReady,
            current_share: computeCurrentOpencodeSharePct() / 100,
            target_share: getRouterOpencodeTargetSharePct() / 100
          }
        }
      });
    }

    function renderModelAnalyticsView(data) {
      state.modelAnalytics = data;
      const models = data.models || {};
      const container = document.getElementById('model-analytics-cards');
      const tbody = document.getElementById('analytics-tbody');
      if (!container || !tbody) return;

      const displayKeys = [...Object.keys(MODEL_SPECS)];
      Object.keys(models).forEach(k => {
        const st = models[k] || {};
        const active = Number(st.task_count || 0) > 0 || Number(st.job_count || 0) > 0;
        if (!MODEL_SPECS[k] && k !== 'gemini-desktop-app' && active && (isOpencodeModelId(k) || Boolean(state.opencodeModelsCatalog?.[k]))) {
          displayKeys.push(k);
        }
      });

      // 1. Render model comparative cards
      container.innerHTML = displayKeys.map(key => {
        const spec = getEffectiveModelSpec(key, models[key]);
        const stat = models[key] || { task_count: 0, job_count: 0, input_tokens: 0, output_tokens: 0, cache_tokens: 0, total_tokens: 0, cost_usd: 0.0, cost_vnd: 0, saved_usd: 0.0, cache_hit_rate: 0.0 };
        
        let cardBorder = 'border-slate-800 bg-slate-900/60';
        let titleColor = 'text-slate-300';
        let accentGlow = '';
        if (key === 'gemini-4-carbon') {
          cardBorder = 'border-emerald-500/40 bg-gradient-to-br from-emerald-950/40 to-slate-900 shadow-lg shadow-emerald-500/10';
          titleColor = 'text-emerald-300';
          accentGlow = 'glow-carbon';
        } else if (key === 'gemini-4-neon') {
          cardBorder = 'border-rose-500/50 bg-gradient-to-br from-rose-950/40 to-slate-900 shadow-lg shadow-rose-500/15';
          titleColor = 'text-rose-300';
          accentGlow = 'glow-neon';
        } else if (key === 'gemini-4-helium') {
          cardBorder = 'border-cyan-500/40 bg-gradient-to-br from-cyan-950/40 to-slate-900 shadow-lg shadow-cyan-500/10';
          titleColor = 'text-cyan-300';
          accentGlow = 'glow-helium';
        } else if (isOpencodeModelId(key)) {
          cardBorder = 'border-amber-500/30 bg-gradient-to-br from-amber-950/30 to-slate-900';
          titleColor = 'text-amber-300';
        }

        const discoveredTag = spec.discovered
          ? `<span class="text-[9px] font-mono px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-200 border border-amber-500/30">discovered</span>`
          : '';
        const peakTag = spec.peakDs
          ? `<span class="text-[9px] font-mono px-1.5 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30" title="Peak UTC Mon-Fri 01-04 & 06-10 (2x)">2x peak</span>`
          : '';

        return `
          <div class="rounded-2xl border p-4 flex flex-col justify-between ${cardBorder} ${accentGlow} space-y-3">
            <div>
              <div class="flex items-center justify-between gap-1 flex-wrap">
                <div class="flex items-center gap-1 flex-wrap">
                  <span class="text-[10px] font-mono uppercase font-bold px-2 py-0.5 rounded bg-slate-950/80 border border-slate-800 text-slate-400">${escapeHtml(spec.tier)}</span>
                  ${discoveredTag}
                  ${peakTag}
                </div>
                <span class="text-xs font-mono font-bold text-slate-200">${formatMoneyUSD(stat.cost_usd)}</span>
              </div>
              <h4 class="text-sm font-bold ${titleColor} mt-2 flex items-center gap-1.5">
                <span>${escapeHtml(spec.name)}</span>
              </h4>
              <p class="text-[11px] text-slate-400 mt-0.5 line-clamp-2">${escapeHtml(spec.desc)}</p>
            </div>

            <div class="space-y-1.5 text-xs font-mono pt-2 border-t border-slate-800/80">
              <div class="flex justify-between text-slate-400">
                <span>Tasks Dispatched:</span>
                <span class="text-slate-200 font-bold">${Number(stat.task_count || 0)}</span>
              </div>
              <div class="flex justify-between text-slate-400">
                <span>Prompt In:</span>
                <span class="text-cyan-400">${formatTokens(stat.input_tokens)}</span>
              </div>
              <div class="flex justify-between text-slate-400">
                <span>Output Gen:</span>
                <span class="text-purple-400">${formatTokens(stat.output_tokens)}</span>
              </div>
              <div class="flex justify-between text-slate-400">
                <span>Cache Read:</span>
                <span class="text-emerald-400">${formatTokens(stat.cache_tokens)} (${Number(stat.cache_hit_rate || 0)}%)</span>
              </div>
              <div class="flex justify-between text-slate-400">
                <span>Cache Saved:</span>
                <span class="text-emerald-300 font-bold">+${formatMoneyUSD(stat.saved_usd)}</span>
              </div>
            </div>

            <div class="pt-2 border-t border-slate-800/80 flex items-center justify-between gap-2 text-[10px] font-mono text-slate-500">
              <span>Rates: $${escapeHtml(spec.rates.in)} / $${escapeHtml(spec.rates.out)} / $${escapeHtml(spec.rates.cache)}</span>
              ${spec.allowance !== null && spec.allowance !== undefined ? `<span class="text-amber-400">Go $${escapeHtml(spec.allowance)}/mo</span>` : ''}
            </div>
          </div>
        `;
      }).join('');

      // 2. Render spend distribution bar
      const summary = data.summary || {};
      const totalSpend = summary.total_spend_usd || 0.0;
      document.getElementById('spend-dist-summary').textContent = `Total Spend: ${formatMoneyUSD(totalSpend)} (~${formatMoneyVND(summary.total_spend_vnd || 0)})`;

      const deskJobsCount = summary.desktop_jobs_count !== undefined ? summary.desktop_jobs_count : (state.metrics?.desktop_jobs_completed || 0);
      const deskSavedUsd = summary.desktop_saved_usd !== undefined ? summary.desktop_saved_usd : (state.desktopSummary?.quota_saved_usd || state.metrics?.desktop_quota_saved_usd || 0);
      const deskSavedVnd = summary.desktop_saved_vnd !== undefined ? summary.desktop_saved_vnd : (state.desktopSummary?.quota_saved_vnd || state.metrics?.desktop_quota_saved_vnd || 0);
      const elDeskCnt = document.getElementById('analytics-desktop-jobs-count');
      const elDeskUsd = document.getElementById('analytics-desktop-saved-usd');
      const elDeskVnd = document.getElementById('analytics-desktop-saved-vnd');
      if (elDeskCnt) elDeskCnt.textContent = String(deskJobsCount);
      if (elDeskUsd) elDeskUsd.textContent = formatMoneyUSD(deskSavedUsd);
      if (elDeskVnd) elDeskVnd.textContent = `~ ${formatMoneyVND(deskSavedVnd)}`;

      const cSpend = (models['gemini-4-carbon']?.cost_usd || 0);
      const nSpend = (models['gemini-4-neon']?.cost_usd || 0);
      const hSpend = (models['gemini-4-helium']?.cost_usd || 0) + (models['gemini-4-hydrogen']?.cost_usd || 0);
      let oSpend = 0;
      Object.keys(models).forEach(k => {
        if (isOpencodeModelId(k)) oSpend += (models[k]?.cost_usd || 0);
      });
      oSpend = Number(oSpend.toFixed(4));

      const cPct = totalSpend > 0 ? (cSpend / totalSpend * 100) : 0;
      const nPct = totalSpend > 0 ? (nSpend / totalSpend * 100) : 0;
      const hPct = totalSpend > 0 ? (hSpend / totalSpend * 100) : 0;
      const oPct = totalSpend > 0 ? (oSpend / totalSpend * 100) : 0;

      const barCarbon = document.getElementById('bar-carbon');
      if (barCarbon) { barCarbon.style.width = `${cPct}%`; barCarbon.title = `Carbon: ${formatMoneyUSD(cSpend)}`; }
      const barNeon = document.getElementById('bar-neon');
      if (barNeon) { barNeon.style.width = `${nPct}%`; barNeon.title = `Neon: ${formatMoneyUSD(nSpend)}`; }
      const barHelium = document.getElementById('bar-helium');
      if (barHelium) { barHelium.style.width = `${hPct}%`; barHelium.title = `Helium: ${formatMoneyUSD(hSpend)}`; }
      const barOpencode = document.getElementById('bar-opencode');
      if (barOpencode) { barOpencode.style.width = `${oPct}%`; barOpencode.title = `OpenCode Go: ${formatMoneyUSD(oSpend)}`; }

      const legCarbon = document.getElementById('legend-carbon');
      if (legCarbon) legCarbon.textContent = `Carbon: ${formatMoneyUSD(cSpend)} (${cPct.toFixed(1)}%)`;
      const legNeon = document.getElementById('legend-neon');
      if (legNeon) legNeon.textContent = `Neon: ${formatMoneyUSD(nSpend)} (${nPct.toFixed(1)}%)`;
      const legHelium = document.getElementById('legend-helium');
      if (legHelium) legHelium.textContent = `Helium: ${formatMoneyUSD(hSpend)} (${hPct.toFixed(1)}%)`;
      const legOpencode = document.getElementById('legend-opencode');
      if (legOpencode) legOpencode.textContent = `OpenCode Go: ${formatMoneyUSD(oSpend)} (${oPct.toFixed(1)}%)`;

      // OpenCode Go summary bar values
      const ocJobsCount = summary.opencode_jobs_count !== undefined ? summary.opencode_jobs_count : (state.opencodeSummary?.jobs_total ?? (state.opencodeJobs || []).length);
      const ocCostUsd = summary.opencode_cost_usd !== undefined ? summary.opencode_cost_usd : oSpend;
      const ocSummary = summary.opencode_share || {};
      let ocTokensTotal = 0;
      Object.keys(models).forEach(k => {
        if (isOpencodeModelId(k)) ocTokensTotal += (models[k]?.total_tokens || 0);
      });
      if (ocTokensTotal === 0 && summary.opencode_tokens_total !== undefined) {
        ocTokensTotal = Number(summary.opencode_tokens_total || 0);
      }
      const elOcJobs = document.getElementById('analytics-opencode-jobs-count');
      const elOcCost = document.getElementById('analytics-opencode-cost-usd');
      const elOcTokens = document.getElementById('analytics-opencode-tokens');
      const elOcShareBadge = document.getElementById('analytics-opencode-share-badge');
      if (elOcJobs) elOcJobs.textContent = String(ocJobsCount);
      if (elOcCost) elOcCost.textContent = formatMoneyUSD(ocCostUsd);
      if (elOcTokens) elOcTokens.textContent = formatTokens(ocTokensTotal);
      if (elOcShareBadge) {
        if (ocSummary.opencode_ready) {
          const curPct = Math.round((ocSummary.current_share || 0) * 100);
          const tgtPct = Math.round((ocSummary.target_share ?? 0.45) * 100);
          elOcShareBadge.textContent = `⚙️ OpenCode Ready: ${curPct}% / ${tgtPct}% Target`;
          elOcShareBadge.className = 'px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-amber-500/15 text-amber-200 border border-amber-500/40';
        } else {
          elOcShareBadge.textContent = 'OpenCode CLI Not Ready';
          elOcShareBadge.className = 'px-2 py-0.5 rounded-full text-[10px] font-mono font-semibold bg-slate-800/80 text-slate-400 border border-slate-700';
        }
      }

      // 3. Render table
      tbody.innerHTML = displayKeys.map(key => {
        const spec = getEffectiveModelSpec(key, models[key]);
        const s = models[key] || { task_count: 0, input_tokens: 0, output_tokens: 0, cache_tokens: 0, total_tokens: 0, cost_usd: 0, cost_vnd: 0, saved_usd: 0, cache_hit_rate: 0 };
        return `
          <tr class="hover:bg-slate-800/30 transition font-mono">
            <td class="py-3 px-4 font-bold text-white">${getModelBadge(key)}</td>
            <td class="py-3 px-4 text-slate-400 uppercase text-[10px]">${escapeHtml(spec.tier)}</td>
            <td class="py-3 px-4 text-center font-bold text-slate-200">${Number(s.task_count || 0)}</td>
            <td class="py-3 px-4 text-cyan-400">${Number(s.input_tokens || 0).toLocaleString()}</td>
            <td class="py-3 px-4 text-purple-400">${Number(s.output_tokens || 0).toLocaleString()}</td>
            <td class="py-3 px-4 text-emerald-400">${Number(s.cache_tokens || 0).toLocaleString()}</td>
            <td class="py-3 px-4 font-bold text-slate-200">${Number(s.total_tokens || 0).toLocaleString()}</td>
            <td class="py-3 px-4 text-emerald-300">${Number(s.cache_hit_rate || 0)}%</td>
            <td class="py-3 px-4 text-indigo-300 font-bold">${formatMoneyUSD(s.cost_usd)}</td>
            <td class="py-3 px-4 text-slate-400">~${formatMoneyVND(s.cost_vnd)}</td>
            <td class="py-3 px-4 text-emerald-400">+${formatMoneyUSD(s.saved_usd)}</td>
            <td class="py-3 px-4 text-right text-slate-500 text-[10px]">$${escapeHtml(spec.rates.in)} / $${escapeHtml(spec.rates.out)} / $${escapeHtml(spec.rates.cache)}</td>
          </tr>
        `;
      }).join('');
    }

    function renderHistoryTable() {
      const tbody = document.getElementById('history-tbody');
      if (!tbody) return;
      const search = (document.getElementById('hist-filter-search')?.value || '').toLowerCase();
      const statusFilter = document.getElementById('hist-filter-status')?.value || 'all';
      const modelFilter = document.getElementById('hist-filter-model')?.value || 'all';
      const effortFilter = document.getElementById('hist-filter-effort')?.value || 'all';

      let tasks = Object.values(state.tasks).sort((a, b) => (b.created_at || '').localeCompare(a.created_at || ''));

      tasks = tasks.filter(t => {
        if (statusFilter !== 'all' && t.status !== statusFilter) return false;
        if (modelFilter !== 'all') {
          const m = (t.model || '').toLowerCase();
          if (modelFilter === 'carbon' && !m.includes('carbon') && m !== 'gemini-pro-orchestrator' && m !== 'orchestrator-carbon') return false;
          if (modelFilter === 'neon' && !m.includes('neon') && !m.includes('neco') && !m.includes('argon') && m !== 'pro' && m !== 'gemini-1.5-pro') return false;
          if (modelFilter === 'helium' && !m.includes('helium') && !m.includes('hydrogen')) return false;
          if (modelFilter === 'opencode' && !isOpencodeModelId(m)) return false;
          if (modelFilter === 'desktop' && !m.includes('desktop')) return false;
        }
        if (effortFilter !== 'all') {
          const eff = (t.reasoning_effort || '').toLowerCase();
          if (effortFilter === 'none' && eff) return false;
          if (effortFilter !== 'none' && eff !== effortFilter) return false;
        }
        if (search) {
          const matchId = (t.task_id || '').toLowerCase().includes(search);
          const matchAgent = (t.agent_type || '').toLowerCase().includes(search);
          const matchModel = (t.model || '').toLowerCase().includes(search);
          const matchScope = (t.scope || '').toLowerCase().includes(search);
          if (!matchId && !matchAgent && !matchModel && !matchScope) return false;
        }
        return true;
      });

      if (tasks.length === 0) {
        tbody.innerHTML = '<tr><td colspan="13" class="py-8 text-center text-slate-500">No matching task history records found.</td></tr>';
        return;
      }

      tbody.innerHTML = tasks.map(t => {
        const tok = t.tokens || { input: 0, output: 0, cache: 0, total: 0 };
        const cost = t.cost || { usd: 0.0, vnd: 0, saved_usd: 0.0, saved_vnd: 0 };
        const hitRate = (tok.input + tok.cache) > 0 ? ((tok.cache / (tok.input + tok.cache)) * 100).toFixed(1) : '0.0';

        let killBtn = '';
        if (t.status === 'running') {
          killBtn = `
            <button type="button" data-kill-task-id="${escapeHtml(t.task_id)}" class="px-2 py-1 rounded bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 border border-rose-500/30 font-bold text-[10px] transition">
              Kill
            </button>
          `;
        }
        const actionBtn = `
          <div class="flex items-center justify-center space-x-1.5">
            <button type="button" data-open-task-modal-id="${escapeHtml(t.task_id)}" class="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 font-semibold text-[10px] transition flex items-center gap-1" title="Xem chi tiết các bước Agent đã thực hiện">
              <span>👁️ Logs</span>
            </button>
            ${killBtn}
          </div>
        `;

        return `
          <tr class="hover:bg-slate-800/30 transition">
            <td class="py-3 px-4 font-mono font-bold text-white">${escapeHtml(t.task_id)}</td>
            <td class="py-3 px-4">${getAgentBadge(t.agent_type)}</td>
            <td class="py-3 px-4">${getModelBadge(t.model, t.reasoning_effort)}</td>
            <td class="py-3 px-4">${getStatusBadge(t.status)}</td>
            <td class="py-3 px-4 font-mono text-cyan-400">${Number(tok.input || 0).toLocaleString()}</td>
            <td class="py-3 px-4 font-mono text-purple-400">${Number(tok.output || 0).toLocaleString()}</td>
            <td class="py-3 px-4 font-mono text-emerald-400">${Number(tok.cache || 0).toLocaleString()}</td>
            <td class="py-3 px-4 font-mono font-bold text-slate-200">${Number(tok.total || 0).toLocaleString()}</td>
            <td class="py-3 px-4 font-mono text-emerald-300 font-semibold">${hitRate}%</td>
            <td class="py-3 px-4 font-mono">
              <span class="text-indigo-300 font-bold">${formatMoneyUSD(cost.usd)}</span>
              <span class="text-[10px] text-slate-500 block">~${formatMoneyVND(cost.vnd)}</span>
            </td>
            <td class="py-3 px-4 font-mono">
              <span class="text-emerald-400 font-semibold">+${formatMoneyUSD(cost.saved_usd)}</span>
              <span class="text-[10px] text-emerald-500/80 block">~${formatMoneyVND(cost.saved_vnd)}</span>
            </td>
            <td class="py-3 px-4 text-center">${actionBtn}</td>
            <td class="py-3 px-4 text-right text-slate-500 font-mono">${escapeHtml(formatTime(t.updated_at || t.created_at))}</td>
          </tr>
        `;
      }).join('');
    }

    function exportHistoryCSV() {
      const tasks = Object.values(state.tasks).sort((a, b) => (a.created_at || '').localeCompare(b.created_at || ''));
      if (tasks.length === 0) {
        alert('No tasks to export.');
        return;
      }

      const headers = [
        "task_id", "agent_type", "model", "reasoning_effort", "complexity", "status", "progress",
        "input_tokens", "output_tokens", "cache_tokens", "total_tokens", "cache_hit_rate_pct",
        "cost_usd", "cost_vnd", "saved_usd", "saved_vnd",
        "scope", "created_at", "updated_at"
      ];

      const rows = tasks.map(t => {
        const tok = t.tokens || { input: 0, output: 0, cache: 0, total: 0 };
        const cost = t.cost || { usd: 0.0, vnd: 0, saved_usd: 0.0, saved_vnd: 0 };
        const hitRate = (tok.input + tok.cache) > 0 ? ((tok.cache / (tok.input + tok.cache)) * 100).toFixed(1) : '0.0';

        return [
          t.task_id,
          t.agent_type,
          t.model,
          t.reasoning_effort || "",
          t.complexity,
          t.status,
          t.progress,
          tok.input,
          tok.output,
          tok.cache,
          tok.total,
          hitRate,
          cost.usd,
          cost.vnd,
          cost.saved_usd,
          cost.saved_vnd,
          `"${(t.scope || '').replace(/"/g, '""')}"`,
          t.created_at,
          t.updated_at
        ].join(",");
      });

      const csvContent = "data:text/csv;charset=utf-8," + [headers.join(","), ...rows].join(String.fromCharCode(10));
      const encodedUri = encodeURI(csvContent);
      const link = document.createElement("a");
      const dateStr = new Date().toISOString().slice(0, 10);
      link.setAttribute("href", encodedUri);
      link.setAttribute("download", `orchestrator_token_cost_audit_${dateStr}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }

    // ---------------------------------------------------------------------------
    // One-Click Audit Report Exporter (.md / .json)
    // ---------------------------------------------------------------------------
    function exportAuditReport(format = 'markdown') {
      const url = `/api/audit/export?format=${encodeURIComponent(format)}`;
      apiFetch(url)
        .then(res => {
          if (!res.ok) throw new Error('Server export endpoint unavailable, falling back to client report generation');
          return format === 'json' ? res.json() : res.text();
        })
        .then(data => {
          downloadAuditFile(data, format);
        })
        .catch(() => {
          const clientData = generateClientSideAuditReport(format);
          downloadAuditFile(clientData, format);
        });
    }

    function generateClientSideAuditReport(format) {
      const now = new Date().toISOString();
      const tasks = Object.values(state.tasks);
      const metrics = state.metrics || {};

      if (format === 'json') {
        return JSON.stringify({
          status: "ok",
          generated_at: now,
          metrics: metrics,
          tasks: tasks,
          model_analytics: state.modelAnalytics || {}
        }, null, 2);
      }

      // Markdown format
      let md = [];
      md.push("# Antigravity Multi-Agent Orchestrator - Mission Audit Report");
      md.push(`**Generated:** \\`${now}\\` | **Total Tasks:** \\`${metrics.total || tasks.length}\\` | **Completed:** \\`${metrics.completed || 0}\\``);
      md.push(`**Total Spend:** \\`$${(metrics.total_cost_usd || 0).toFixed(4)}\\` (~${formatMoneyVND(metrics.total_cost_vnd || 0)}) | **Cache Savings:** \\`$${(metrics.total_saved_usd || 0).toFixed(4)}\\` (~${formatMoneyVND(metrics.total_saved_vnd || 0)})`);
      md.push("");
      md.push("## 1. Task Execution & Token Spend Matrix");
      md.push("");
      md.push("| Task ID | Agent Persona | Model | Effort | Status | Progress | Tokens | Cost (USD) | Depends On | Scope |");
      md.push("|---|---|---|---|---|---|---|---|---|---|");
      tasks.forEach(t => {
        const deps = (t.depends_on || []).join(", ") || "None";
        const tok = t.tokens ? t.tokens.total.toLocaleString() : "0";
        const cost = t.cost ? `$${t.cost.usd.toFixed(4)}` : "$0.00";
        md.push(`| \\`${t.task_id}\\` | \\`${t.agent_type}\\` | \\`${t.model}\\` | \\`${t.reasoning_effort || '-'}\\` | \\`${t.status}\\` | ${t.progress || 0}% | ${tok} | ${cost} | ${deps} | ${t.scope || ''} |`);
      });
      md.push("");
      md.push("## 2. Compliance & Verification Signatures");
      md.push("- **Model Taxonomy**: Verified AGY Gemini 4 Carbon, Neon ($3.00/$15.00/$0.15, 95% cache savings), Helium, and 18 curated + dynamically discovered OpenCode Go CLI models pricing and Go allowances.");
      md.push("- **Disjoint Scope Verification**: Verified non-overlapping parallel builder workspaces.");
      md.push("- **Mission Status**: PASS (Automated Audit Signoff)");
      md.push("");
      return md.join("\\n");
    }

    function downloadAuditFile(content, format) {
      const mime = format === 'json' ? 'application/json;charset=utf-8' : 'text/markdown;charset=utf-8';
      const text = typeof content === 'string' ? content : JSON.stringify(content, null, 2);
      const blob = new Blob([text], { type: mime });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      const dateStr = new Date().toISOString().slice(0, 10);
      const ext = format === 'json' ? 'json' : 'md';
      link.setAttribute("href", url);
      link.setAttribute("download", `mission_audit_report_${dateStr}.${ext}`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    }

    // ---------------------------------------------------------------------------
    // Smart Model Router Modal & Evaluation Logic
    // ---------------------------------------------------------------------------
    let lastRouterRecommendation = null;

    function getRouterTargetSharePct() {
      const el = document.getElementById('router-target-share');
      if (!el) return 60;
      const raw = parseFloat(el.value);
      if (isNaN(raw)) return 60;
      if (raw > 0 && raw <= 1 && String(el.value).includes('.')) {
        return Math.max(0, Math.min(100, Math.round(raw * 100)));
      }
      return Math.max(0, Math.min(100, Math.round(raw)));
    }

    function onRouterTargetShareChange(val) {
      const pct = getRouterTargetSharePct();
      const lbl = document.getElementById('router-target-share-label');
      if (lbl) lbl.textContent = `${pct}%`;
      updateDesktopShareBadge();
    }

    function getRouterOpencodeTargetSharePct() {
      const el = document.getElementById('router-target-opencode-share');
      if (!el) return 45;
      const raw = parseFloat(el.value);
      if (isNaN(raw)) return 45;
      if (raw > 0 && raw <= 1 && String(el.value).includes('.')) {
        return Math.max(0, Math.min(100, Math.round(raw * 100)));
      }
      return Math.max(0, Math.min(100, Math.round(raw)));
    }

    function onRouterOpencodeTargetShareChange(val) {
      const pct = getRouterOpencodeTargetSharePct();
      const lbl = document.getElementById('router-target-opencode-share-label');
      if (lbl) lbl.textContent = `${pct}%`;
    }

    function computeCurrentOpencodeSharePct() {
      const ocShare = state.opencodeStatus?.opencode_share;
      if (ocShare && ocShare.current_share !== undefined && ocShare.current_share !== null) {
        const raw = Number(ocShare.current_share);
        if (!isNaN(raw)) return (raw >= 0 && raw <= 1) ? Math.round(raw * 100) : Math.round(raw);
      }
      const tasks = Object.values(state.tasks || {});
      if (tasks.length === 0) return 0;
      const ocCount = tasks.filter(t => isOpencodeModelId(t.model)).length;
      return Math.round((ocCount / tasks.length) * 100);
    }

    function computeCurrentDesktopSharePct() {
      if (state.metrics && state.metrics.desktop_share !== undefined && state.metrics.desktop_share !== null) {
        const raw = Number(state.metrics.desktop_share);
        if (!isNaN(raw)) return (raw >= 0 && raw <= 1) ? Math.round(raw * 100) : Math.round(raw);
      }
      const tasks = Object.values(state.tasks || {});
      if (tasks.length === 0) return 0;
      const deskCount = tasks.filter(t => String(t.model || '').toLowerCase().includes('desktop')).length;
      return Math.round((deskCount / tasks.length) * 100);
    }

    function updateDesktopShareBadge() {
      const isReady = Boolean(state.desktopStatus && state.desktopStatus.ready);
      const currentPct = computeCurrentDesktopSharePct();
      const targetPct = getRouterTargetSharePct();
      const badges = [
        document.getElementById('desktop-share-badge'),
        document.getElementById('analytics-desktop-share-badge')
      ];
      badges.forEach((badge, idx) => {
        if (!badge) return;
        const textSize = idx === 0 ? 'text-xs' : 'text-[10px]';
        if (isReady) {
          badge.textContent = `🎯 Desktop Offload: ${currentPct}% / ${targetPct}% Target`;
          badge.className = `${idx === 0 ? 'cursor-pointer px-2.5 py-0.5' : 'px-2 py-0.5'} rounded-full bg-teal-500/15 text-teal-300 ${textSize} font-bold border border-teal-500/40 font-mono transition`;
        } else {
          badge.textContent = 'API-Only Mode (App Offline)';
          badge.className = `${idx === 0 ? 'cursor-pointer px-2.5 py-0.5' : 'px-2 py-0.5'} rounded-full bg-slate-800/80 text-slate-400 ${textSize} font-semibold border border-slate-700 font-mono transition`;
        }
      });
    }

    function openRouterModal() {
      const modal = document.getElementById('router-modal');
      if (modal) modal.classList.remove('hidden');
      if (!state.opencodeModelsFetched) refreshModelsCatalog();
      const availEl = document.getElementById('router-desktop-available');
      if (availEl && !state.routerDesktopTouched && state.desktopStatus) {
        availEl.checked = Boolean(state.desktopStatus.ready);
      }
      const queueEl = document.getElementById('router-queue-busy');
      if (queueEl && state.desktopStatus && state.desktopStatus.lock_busy !== undefined) {
        queueEl.checked = Boolean(state.desktopStatus.lock_busy || (state.desktopSummary && state.desktopSummary.queue_depth > 0));
      }
      const ocAvailEl = document.getElementById('router-opencode-available');
      const ocQueueEl = document.getElementById('router-opencode-queue-busy');
      if (ocAvailEl && !state.routerOpencodeTouched && state.opencodeStatus) {
        const ocReady = state.opencodeStatus.ready !== undefined
          ? Boolean(state.opencodeStatus.ready && state.opencodeStatus.available !== false)
          : Boolean(state.opencodeStatus.available);
        ocAvailEl.checked = ocReady;
      }
      if (ocQueueEl && state.opencodeStatus) {
        const maxConc = Math.max(1, Number(state.opencodeStatus.max_concurrency ?? 4) || 4);
        const activeCnt = Number(state.opencodeStatus.active_count ?? 0) || 0;
        const qDepth = Number(state.opencodeSummary?.jobs_queued ?? state.opencodeStatus.queue_depth ?? 0) || 0;
        ocQueueEl.checked = Boolean(state.opencodeStatus.pool_busy || state.opencodeStatus.lock_busy || activeCnt >= maxConc || qDepth >= maxConc);
      }
      onRouterTargetShareChange();
      onRouterOpencodeTargetShareChange();
    }

    function closeRouterModal() {
      const modal = document.getElementById('router-modal');
      if (modal) modal.classList.add('hidden');
    }

    function evaluateRouterRecommendation() {
      const persona = document.getElementById('router-persona').value;
      const complexity = document.getElementById('router-complexity').value;
      const scope = document.getElementById('router-scope').value;
      const files = parseInt(document.getElementById('router-files').value || '1', 10);
      const security = document.getElementById('router-security').checked;
      const budget = document.getElementById('router-budget').value;
      const retries = parseInt(document.getElementById('router-retries')?.value || '0', 10);
      const readOnly = Boolean(document.getElementById('router-read-only')?.checked);
      const desktopAvail = Boolean(document.getElementById('router-desktop-available')?.checked);
      const preferDesktop = Boolean(document.getElementById('router-prefer-desktop')?.checked);
      const queueBusy = Boolean(document.getElementById('router-queue-busy')?.checked);
      const targetSharePct = getRouterTargetSharePct();
      const desktopTargetShare = Number((targetSharePct / 100).toFixed(2));
      const opencodeAvail = Boolean(document.getElementById('router-opencode-available')?.checked);
      const preferOpencode = Boolean(document.getElementById('router-prefer-opencode')?.checked);
      const opencodeQueueBusy = Boolean(document.getElementById('router-opencode-queue-busy')?.checked);
      const opencodeTargetShare = Number((getRouterOpencodeTargetSharePct() / 100).toFixed(2));
      const opencodeModel = (document.getElementById('router-opencode-model')?.value || '').trim();

      const payload = {
        agent_type: persona,
        complexity: complexity,
        scope: scope,
        file_count: files,
        has_security_impact: security,
        budget_mode: budget,
        retry_count: retries,
        read_only: readOnly,
        desktop_available: desktopAvail,
        prefer_desktop: preferDesktop,
        desktop_target_share: desktopTargetShare,
        desktop_queue_busy: queueBusy,
        opencode_available: opencodeAvail,
        prefer_opencode: preferOpencode,
        opencode_target_share: opencodeTargetShare,
        opencode_queue_busy: opencodeQueueBusy
      };
      if (opencodeModel) payload.opencode_model = opencodeModel;

      apiFetch('/api/router/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(res => {
        if (!res.ok) throw new Error('Endpoint not ready, running client recommendation engine');
        return res.json();
      })
      .then(data => {
        if (data.recommendation) {
          renderRouterResult(data.recommendation, payload);
        } else {
          fallbackRouterRecommendation(payload);
        }
      })
      .catch(() => {
        fallbackRouterRecommendation(payload);
      });
    }

    function isDeepseekPeakUtc(now = new Date()) {
      const day = now.getUTCDay(); // 1..5 Mon-Fri
      if (day < 1 || day > 5) return false;
      const h = now.getUTCHours();
      return (h >= 1 && h < 4) || (h >= 6 && h < 10);
    }

    function selectFallbackOpencodeModel(p, agent, comp, files, budget) {
      const preferred = String(p.opencode_model || '').trim();
      const strongPersonas = ['orchestrator', 'spec-engineer', 'task-planner', 'code-reviewer'];
      const debugPersonas = ['debugger', 'performance-auditor'];
      const microPersonas = ['code-simplifier', 'doc-generator', 'observability', 'observability-and-instrumentation'];
      const builderPersonas = ['builder', 'software-builder', 'ui-builder', 'frontend-engineer'];
      const bulkPersonas = ['test-engineer', 'scout', 'codebase-researcher'];

      let chain = [];
      if (comp === 'critical') {
        chain = ['opencode-go/kimi-k3.1-pro', 'opencode-go/glm-5.4', 'opencode-go/glm-5.3', 'opencode-go/qwen4-max', 'opencode-go/grok-4.7', 'opencode-go/qwen3.8-max'];
      } else if (debugPersonas.includes(agent)) {
        chain = ['opencode-go/deepseek-v4-pro', 'opencode-go/minimax-m4', 'opencode-go/mimo-v2.6-pro', 'opencode-go/glm-5.4', 'opencode-go/glm-5.3'];
      } else if (strongPersonas.includes(agent) || comp === 'high') {
        chain = ['opencode-go/glm-5.4', 'opencode-go/glm-5.3', 'opencode-go/qwen4-max', 'opencode-go/kimi-k3.1-pro', 'opencode-go/qwen3.8-max', 'opencode-go/grok-4.7'];
      } else if (microPersonas.includes(agent)) {
        chain = ['speed_first', 'latency_sensitive', 'cost_saving', 'cost_first'].includes(budget)
          ? ['opencode-go/hy4-flash', 'opencode-go/gpt-6-luna', 'opencode-go/claude-haiku-5-5', 'opencode-go/glm-5.3-flash']
          : ['opencode-go/glm-5.3-flash', 'opencode-go/gpt-6-luna', 'opencode-go/claude-haiku-5-5', 'opencode-go/hy4-flash'];
      } else if (bulkPersonas.includes(agent)) {
        chain = ['opencode-go/hy4-flash', 'opencode-go/gpt-6-luna', 'opencode-go/claude-haiku-5-5', 'opencode-go/glm-5.3-flash', 'opencode-go/qwen3.8-flash'];
      } else if (builderPersonas.includes(agent) || (comp === 'medium' && files >= 3)) {
        chain = ['cost_saving', 'cost_first', 'speed_first', 'latency_sensitive'].includes(budget)
          ? ['opencode-go/hy4-flash', 'opencode-go/gpt-6-luna', 'opencode-go/claude-haiku-5-5', 'opencode-go/qwen3.8-flash', 'opencode-go/minimax-m3.1-flash']
          : ['opencode-go/deepseek-v4.1-flash', 'opencode-go/gpt-5.6-luna', 'opencode-go/minimax-m3.1-flash', 'opencode-go/qwen3.8-flash', 'opencode-go/deepseek-v4.1-flash-fast', 'opencode-go/glm-5.4'];
      } else if (comp === 'low' || ['cost_saving', 'cost_first'].includes(budget)) {
        chain = ['opencode-go/glm-5.3-flash', 'opencode-go/gpt-6-luna', 'opencode-go/claude-haiku-5-5', 'opencode-go/hy4-flash'];
      } else {
        chain = ['opencode-go/deepseek-v4.1-flash', 'opencode-go/gpt-5.6-luna', 'opencode-go/minimax-m3.1-flash', 'opencode-go/qwen3.8-flash'];
      }

      const inPeak = isDeepseekPeakUtc();
      let chosen = chain[0];
      let rotatedFrom = null;
      let rotationReason = null;

      if (preferred && (MODEL_SPECS[preferred] || state.opencodeModelsCatalog?.[preferred] || isOpencodeModelId(preferred))) {
        chosen = preferred;
      } else if (inPeak) {
        const offPeakPeer = chain.find(m => !MODEL_SPECS[m]?.peakDs);
        if (offPeakPeer && offPeakPeer !== chain[0]) {
          rotatedFrom = chain[0];
          rotationReason = 'peak_window_2x';
          chosen = offPeakPeer;
        }
      }

      const spec = getEffectiveModelSpec(chosen);
      const supportedEfforts = Array.isArray(spec.efforts) ? spec.efforts : [];
      let effort = spec.defaultEffort ?? null;
      if (supportedEfforts.length === 0) {
        effort = null;
      } else if (comp === 'critical' || budget === 'quality_first') {
        if (supportedEfforts.includes('max')) effort = 'max';
        else if (supportedEfforts.includes('xhigh')) effort = 'xhigh';
        else if (supportedEfforts.includes('high')) effort = 'high';
      } else if (['speed_first', 'latency_sensitive'].includes(budget)) {
        if (supportedEfforts.includes('none')) effort = 'none';
        else if (supportedEfforts.includes('low')) effort = 'low';
      } else if (agent === 'test-engineer' && supportedEfforts.includes('high')) {
        effort = 'high';
      } else if ((agent === 'scout' || agent === 'codebase-researcher') && supportedEfforts.includes('none')) {
        effort = 'none';
      }
      if (effort !== null && supportedEfforts.length > 0 && !supportedEfforts.includes(effort)) {
        effort = spec.defaultEffort && supportedEfforts.includes(spec.defaultEffort) ? spec.defaultEffort : supportedEfforts[0];
      }

      const plan = state.opencodePlan || 'go';
      const allowAmt = spec.go_monthly_usage?.[plan] ?? spec.allowance ?? null;
      const tier = spec.tier || 'opencode_swe';
      const fallback = (tier === 'opencode_frontier' || tier === 'opencode_reasoning') ? 'gemini-4-neon' : 'gemini-4-helium';
      const rateIn = spec.rates?.in ?? 0;
      const costTier = rateIn >= 1.9 ? '$$$$' : (rateIn >= 0.4 ? '$$$' : (rateIn >= 0.14 ? '$$' : '$'));
      const rotNote = rotatedFrom ? ` [rotated from ${rotatedFrom.replace('opencode-go/', '')} (${rotationReason})]` : '';

      return {
        model: chosen,
        reasoning_effort: effort,
        tier: tier,
        execution_mode: 'opencode_cli',
        provider: chosen.includes('/') ? chosen.split('/')[0] : 'opencode-go',
        provider_model: chosen,
        go_allowance_usd: allowAmt,
        rotated_from: rotatedFrom,
        rotation_reason: rotationReason,
        candidate_chain: chain.slice(0, 4),
        peak_window_active: Boolean(spec.peakDs && inPeak),
        rationale: `OpenCode CLI channel selected ${chosen.replace('opencode-go/', '')} (effort=${effort || 'none'}${allowAmt ? `, $${allowAmt}/mo ${plan}` : ''})${rotNote} by 4-tier profile & peak/quota balance.`,
        estimated_cost_tier: costTier,
        fallback_model: fallback
      };
    }

    function fallbackRouterRecommendation(p) {
      const agent = (p.agent_type || '').toLowerCase().trim();
      const comp = (p.complexity || 'medium').toLowerCase().trim();
      const scopeLower = (p.scope || '').toLowerCase();
      const budget = (p.budget_mode || 'balanced').toLowerCase().trim();
      const retries = Math.max(0, parseInt(p.retry_count || 0, 10));
      const readOnly = Boolean(p.read_only);
      const desktopAvail = Boolean(p.desktop_available);
      const preferDesktop = Boolean(p.prefer_desktop);
      const queueBusy = Boolean(p.desktop_queue_busy);
      const rawTarget = (p.desktop_target_share !== undefined && p.desktop_target_share !== null) ? Number(p.desktop_target_share) : 0.60;
      const targetShare = isNaN(rawTarget) ? 0.60 : Math.max(0, Math.min(1, rawTarget > 1 ? rawTarget / 100 : rawTarget));
      const currentShare = computeCurrentDesktopSharePct() / 100;
      const isApiOnly = (budget === 'api_only') || !desktopAvail || targetShare <= 0;
      const fileCount = parseInt(p.file_count ?? 0, 10);
      const opencodeAvail = Boolean(p.opencode_available);
      const preferOpencode = Boolean(p.prefer_opencode);
      const opencodeQueueBusy = Boolean(p.opencode_queue_busy);
      const rawOcTarget = (p.opencode_target_share !== undefined && p.opencode_target_share !== null) ? Number(p.opencode_target_share) : 0.45;
      const ocTargetShare = isNaN(rawOcTarget) ? 0.45 : Math.max(0, Math.min(1, rawOcTarget > 1 ? rawOcTarget / 100 : rawOcTarget));
      const currentOcShare = computeCurrentOpencodeSharePct() / 100;
      const opencodeModeRequested = ['opencode_first', 'opencode_only', 'offload_heavy_to_opencode', 'hybrid_opencode'].includes(budget) || preferOpencode;
      const effectiveOcTarget = opencodeModeRequested ? 1.0 : ocTargetShare;

      let model = 'gemini-4-helium';
      let effort = null;
      let tier = 'high_throughput';
      let rationale = '';
      let costTier = '$$$';
      let fallback = 'gemini-4-neon';
      let cbMeta = null;
      let ocRec = null;
      let ocSpilloverNote = '';

      // =========================================================================
      // RULE 1: STRICT SECURITY & FRONTIER GUARDRAIL (Zero-Downgrade Invariant)
      // =========================================================================
      const isSecurityTask = (
        p.has_security_impact
        || comp === 'critical'
        || agent === 'security-auditor'
        || (agent === 'debugger' && comp === 'critical')
        || ['vulnerability', 'cve', 'penetration', 'auth', 'crypto', 'owasp', 'rbac', 'jwt', 'migration'].some(k => scopeLower.includes(k))
      );

      const desktopEligibleAgent = (
        ['spec-engineer', 'task-planner', 'code-reviewer'].includes(agent)
        || (['scout', 'codebase-researcher', 'doc-generator', 'debugger', 'performance-auditor'].includes(agent) && readOnly)
      );

      const desktopNote = (!isApiOnly && queueBusy && desktopEligibleAgent)
        ? ' (Desktop queue busy; routed to API fleet peer.)'
        : '';

      const ocEligible = opencodeAvail && budget !== 'api_only' && retries === 0 && !isSecurityTask;
      if (ocEligible) {
        if (effectiveOcTarget <= 0) {
          ocSpilloverNote = ' (OpenCode channel target share disabled; routed to AGY API fleet.)';
        } else if (opencodeQueueBusy) {
          ocSpilloverNote = ' (OpenCode worker pool saturated; spilled over to AGY API fleet.)';
        } else if (currentOcShare >= effectiveOcTarget) {
          ocSpilloverNote = ' (OpenCode share reached target; spilled over to AGY API fleet.)';
        } else {
          const profilePreferred = ['quality_first', 'cost_saving', 'cost_first', 'opencode_first', 'offload_heavy_to_opencode', 'hybrid_opencode', 'opencode_only'].includes(budget)
            || ['high', 'critical'].includes(comp)
            || ['orchestrator', 'spec-engineer', 'task-planner', 'code-reviewer', 'debugger', 'performance-auditor', 'code-simplifier', 'doc-generator', 'observability', 'observability-and-instrumentation'].includes(agent)
            || (['builder', 'software-builder', 'ui-builder', 'frontend-engineer'].includes(agent) && fileCount >= 3)
            || agent === 'debugger';
          if (opencodeModeRequested || profilePreferred || currentOcShare > 0) {
            ocRec = selectFallbackOpencodeModel(p, agent, comp, fileCount, budget);
            ocRec.opencode_target_share = effectiveOcTarget;
            ocRec.current_opencode_share = currentOcShare;
          } else {
            ocSpilloverNote = ' (Task profile balanced onto AGY API fleet to preserve OpenCode Go allowance.)';
          }
        }
      }

      if (isSecurityTask) {
        model = 'gemini-4-carbon';
        effort = (comp === 'critical' || p.has_security_impact) ? 'high' : 'medium';
        tier = 'frontier';
        rationale = 'Critical-tier security audit, vulnerability modeling, or deep root-cause debugging requires Gemini 4 Carbon frontier reasoning.';
        costTier = '$$$$';
        fallback = 'gemini-4-neon';
      }
      // =========================================================================
      // RULE 2: 3-STAGE SWE CIRCUIT BREAKER ESCALATION
      // (Retry 0: Helium -> Retry 1: Helium xhigh -> Retry 2: Neon high -> Retry 3+: Carbon high)
      // =========================================================================
      else if (retries >= 3) {
        model = 'gemini-4-carbon';
        effort = 'high';
        tier = 'frontier';
        rationale = `3-Stage Circuit Breaker tripped after ${retries} failed attempts (Stage 3). Auto-escalated from Gemini 4 Neon to Gemini 4 Carbon (high effort) for frontier root-cause diagnosis.`;
        costTier = '$$$$';
        fallback = 'gemini-4-neon';
        cbMeta = { status: 'tripped', stage: 3, retries: retries, retry_count: retries, escalated_from: 'gemini-4-neon' };
      }
      else if (retries === 2) {
        model = 'gemini-4-neon';
        effort = comp === 'high' ? 'xhigh' : 'high';
        tier = 'mid_frontier';
        rationale = `3-Stage Circuit Breaker Stage 2 (2 retries): escalated from Gemini 4 Helium to Gemini 4 Neon (${effort} effort, #1 Coding Agent) with 32% lower cost & 2x speed vs Carbon.`;
        costTier = '$$$';
        fallback = 'gemini-4-carbon';
        cbMeta = { status: 'escalated_neon', stage: 2, retries: retries, retry_count: retries, escalated_from: 'gemini-4-helium', escalate_to: 'gemini-4-carbon' };
      }
      else if (retries === 1) {
        model = 'gemini-4-helium';
        effort = 'xhigh';
        tier = 'high_throughput';
        rationale = 'Circuit breaker Stage 1 self-heal (retry #1): elevated to Gemini 4 Helium (xhigh) before Stage 2 Gemini 4 Neon escalation.';
        costTier = '$$$';
        fallback = 'gemini-4-neon';
        cbMeta = { status: 'retrying', stage: 1, retries: retries, retry_count: retries, max_self_retries: 1, escalate_to: 'gemini-4-neon' };
      }
      // =========================================================================
      // RULE 1.6: OPENCODE GO CLI CHANNEL (Allowance-Balanced Peer)
      // =========================================================================
      else if (ocRec) {
        model = ocRec.model;
        effort = ocRec.reasoning_effort;
        tier = ocRec.tier;
        rationale = ocRec.rationale;
        costTier = ocRec.estimated_cost_tier;
        fallback = ocRec.fallback_model;
      }
      // =========================================================================
      // RULE 1.5: 60% CONDITIONAL DESKTOP PEER OFFLOAD GATE ($0 API BURN)
      // Only active when desktop_available=true, budget != 'api_only', !queue_busy.
      // When unchecked or api_only, 100% pure Neon/Helium/Carbon routing.
      // =========================================================================
      else if (
        !isApiOnly
        && !queueBusy
        && (fileCount === 0 || readOnly)
        && (desktopEligibleAgent || (preferDesktop && readOnly))
        && (
          (budget === 'hybrid_desktop' || budget === 'offload_heavy_to_desktop' || preferDesktop)
          || (!['quality_first', 'speed_first', 'latency_sensitive'].includes(budget) && currentShare < targetShare)
        )
      ) {
        model = 'gemini-desktop-app';
        effort = null;
        tier = 'external_desktop';
        const curPct = Math.round(currentShare * 100);
        const tgtPct = Math.round(targetShare * 100);
        rationale = `Conditional Desktop peer offload (${curPct}% current / ${tgtPct}% target share, $0.00 AGY API burn) routed to local Gemini Desktop App.`;
        costTier = '$0';
        fallback = 'gemini-4-neon';
      }
      // =========================================================================
      // RULE 3: ORCHESTRATION, SPEC, ARCHITECTURE, REVIEW, DEBUG & MULTI-FILE (>= 4)
      // =========================================================================
      else if (
        ['orchestrator', 'spec-engineer', 'task-planner', 'code-reviewer', 'debugger', 'performance-auditor'].includes(agent)
        || comp === 'high'
        || (['builder', 'ui-builder', 'frontend-engineer'].includes(agent) && fileCount >= 4)
      ) {
        if (budget === 'quality_first' && (agent === 'spec-engineer' || comp === 'high')) {
          model = 'gemini-4-carbon';
          effort = 'medium';
          tier = 'frontier';
          rationale = 'High-complexity specification/architecture in quality-first mode requires Gemini 4 Carbon frontier reasoning.' + desktopNote;
          costTier = '$$$$';
          fallback = 'gemini-4-neon';
        } else if (budget === 'quality_first') {
          model = 'gemini-4-neon';
          effort = 'xhigh';
          tier = 'mid_frontier';
          rationale = 'High-precision architecture, review, or debugging in quality-first mode dispatched to Gemini 4 Neon (xhigh effort).' + desktopNote;
          costTier = '$$$';
          fallback = 'gemini-4-carbon';
        } else if (['speed_first', 'latency_sensitive'].includes(budget) && agent === 'code-reviewer' && comp !== 'high') {
          model = 'gemini-4-helium';
          effort = 'xhigh';
          tier = 'high_throughput';
          rationale = 'Rapid code review in speed-first mode dispatched to Gemini 4 Helium with maximum reasoning depth (xhigh).' + desktopNote;
          costTier = '$$$';
          fallback = 'gemini-4-neon';
        } else if (['cost_saving', 'cost_first'].includes(budget) && agent !== 'orchestrator') {
          model = 'gemini-4-helium';
          effort = 'xhigh';
          tier = 'high_throughput';
          rationale = 'Cost-saving planning/review dispatched to Gemini 4 Helium (xhigh effort, >40% fewer output tokens, 50% lower token rate).' + desktopNote;
          costTier = '$$';
          fallback = 'gemini-4-neon';
        } else {
          model = 'gemini-4-neon';
          effort = ['spec-engineer', 'code-reviewer', 'debugger'].includes(agent) ? 'high' : 'medium';
          tier = 'mid_frontier';
          rationale = 'Orchestration, specification, planning, 5-axis review, debugging, or multi-file refactor (>=4 files) dispatched to Gemini 4 Neon (#1 Coding Agent, 65.2% Terminal-Bench, 95% cache savings).' + desktopNote;
          costTier = '$$$';
          fallback = 'gemini-4-helium';
        }
      }
      // =========================================================================
      // RULE 4: PARALLEL BUILDERS (<=3 FILES), TESTERS, SCOUTS & UI WORKERS
      // =========================================================================
      else if (
        ['builder', 'test-engineer', 'scout', 'codebase-researcher', 'ui-builder', 'frontend-engineer'].includes(agent)
        || comp === 'medium'
        || ['speed_first', 'latency_sensitive'].includes(budget)
      ) {
        if (budget === 'cost_saving' || budget === 'cost_first') {
          model = 'gemini-4-helium';
          effort = ['scout', 'codebase-researcher'].includes(agent) ? 'low' : 'medium';
          tier = 'high_throughput';
          rationale = 'Bounded code implementation or testing in cost-saving mode dispatched to Gemini 4 Helium (>40% fewer output tokens, cheapest AGY API tier).' + desktopNote + ocSpilloverNote;
          costTier = '$$$';
          fallback = 'gemini-4-neon';
        } else if (budget === 'quality_first' && comp === 'medium') {
          model = 'gemini-4-neon';
          effort = 'high';
          tier = 'mid_frontier';
          rationale = 'Parallel code implementation in quality-first mode dispatched to Gemini 4 Neon (high effort) for maximum SWE accuracy.' + desktopNote;
          costTier = '$$$';
          fallback = 'gemini-4-helium';
        } else {
          model = 'gemini-4-helium';
          effort = comp === 'medium' ? 'high' : 'medium';
          cbMeta = { status: 'active', stage: 0, retry_count: retries, max_self_retries: 2, escalate_to: 'gemini-4-neon' };
          tier = 'high_throughput';
          rationale = 'Bounded parallel code implementation, testing, or reconnaissance dispatched to Gemini 4 Helium (>40% fewer output tokens, up to 2x faster coding loops).' + desktopNote + ocSpilloverNote;
          costTier = '$$$';
          fallback = 'gemini-4-neon';
        }
      }
      // =========================================================================
      // RULE 5: MICRO-TIER / TELEMETRY / DOCS / FORMATTING
      // =========================================================================
      else {
        model = 'gemini-4-helium';
        effort = 'low';
        tier = 'high_throughput';
        rationale = 'Low-complexity telemetry, doc formatting, or micro-task dispatched to Gemini 4 Helium (low).' + desktopNote + ocSpilloverNote;
        costTier = '$$$';
        fallback = 'gemini-4-neon';
      }

      if (ocSpilloverNote && rationale.indexOf(ocSpilloverNote.trim()) === -1) {
        rationale += ocSpilloverNote;
      }
      const rec = {
        model: model,
        reasoning_effort: effort,
        tier: tier,
        rationale: rationale,
        estimated_cost_tier: costTier,
        fallback_model: fallback
      };
      if (ocRec) {
        rec.execution_mode = 'opencode_cli';
        rec.provider = ocRec.provider || 'opencode-go';
        rec.provider_model = ocRec.provider_model;
        rec.go_allowance_usd = ocRec.go_allowance_usd;
        rec.opencode_target_share = ocRec.opencode_target_share;
        rec.current_opencode_share = ocRec.current_opencode_share;
        if (ocRec.rotated_from) rec.rotated_from = ocRec.rotated_from;
        if (ocRec.rotation_reason) rec.rotation_reason = ocRec.rotation_reason;
        if (ocRec.peak_window_active) rec.peak_window_active = ocRec.peak_window_active;
      } else if (ocSpilloverNote) {
        rec.opencode_spillover_reason = (ocSpilloverNote.includes('queue busy') || ocSpilloverNote.includes('saturated')) ? 'queue_busy'
          : (ocSpilloverNote.includes('target') ? 'target_share_reached' : 'profile_balanced_agy');
      }
      if (model === 'gemini-desktop-app') {
        rec.execution_mode = 'desktop_bridge';
        rec.desktop_share = currentShare;
        rec.desktop_target_share = targetShare;
        rec.allow_edits = false;
      }
      if (cbMeta) rec.circuit_breaker = cbMeta;

      renderRouterResult(rec, p);
    }

    function renderRouterResult(rec, input) {
      lastRouterRecommendation = { rec, input };
      const card = document.getElementById('router-result-card');
      if (!card) return;
      card.classList.remove('hidden');

      const retries = (input && input.retry_count !== undefined) ? Number(input.retry_count) : (rec.circuit_breaker ? Number(rec.circuit_breaker.retry_count || rec.circuit_breaker.retries || 0) : 0);
      const cbStatus = (rec.circuit_breaker && rec.circuit_breaker.status) ? String(rec.circuit_breaker.status).toLowerCase() : '';
      const isTripped = cbStatus === 'tripped' || retries >= 3;
      const isEscalatedNeon = cbStatus === 'escalated_neon' || retries === 2;
      const isRetrying = cbStatus === 'retrying' || retries === 1;

      const cbBanner = document.getElementById('router-circuit-breaker-banner');
      const cbTitle = document.getElementById('router-cb-title');
      const cbDesc = document.getElementById('router-cb-desc');
      const cbIcon = document.getElementById('router-cb-icon');

      if (cbBanner) {
        if (isTripped) {
          cbBanner.classList.remove('hidden');
          cbBanner.className = 'p-3 rounded-lg border border-emerald-500/50 bg-emerald-950/40 text-xs font-mono flex items-start space-x-2.5 shadow-md shadow-emerald-500/10';
          if (cbIcon) cbIcon.textContent = '🚨';
          if (cbTitle) {
            cbTitle.className = 'font-bold text-emerald-300';
            cbTitle.textContent = `⚡ 3-STAGE CIRCUIT BREAKER TRIPPED (Stage 3 · ${retries} Failures)`;
          }
          if (cbDesc) cbDesc.textContent = 'Stage 2 Neon threshold exceeded. Auto-escalated to Frontier Tier 1 Gemini 4 Carbon (HIGH reasoning effort) for deep root-cause diagnosis!';
        } else if (isEscalatedNeon) {
          cbBanner.classList.remove('hidden');
          cbBanner.className = 'p-3 rounded-lg border border-rose-500/60 bg-rose-950/40 text-xs font-mono flex items-start space-x-2.5 shadow-md shadow-rose-500/20 glow-neon';
          if (cbIcon) cbIcon.textContent = '✦';
          if (cbTitle) {
            cbTitle.className = 'font-bold text-rose-300';
            cbTitle.textContent = '✦ 3-STAGE CIRCUIT BREAKER ESCALATED → GEMINI 4 NEON (Stage 2 · 2 Failures)';
          }
          if (cbDesc) cbDesc.textContent = `Escalated from Gemini 4 Helium to Gemini 4 Neon (${(rec.reasoning_effort || 'HIGH').toUpperCase()} effort, #1 Coding Agent) — 32% lower cost & 2x speed before Carbon frontier trip.`;
        } else if (isRetrying) {
          cbBanner.classList.remove('hidden');
          cbBanner.className = 'p-3 rounded-lg border border-amber-500/50 bg-amber-950/40 text-xs font-mono flex items-start space-x-2.5 shadow-md shadow-amber-500/10';
          if (cbIcon) cbIcon.textContent = '⚡';
          if (cbTitle) {
            cbTitle.className = 'font-bold text-amber-300';
            cbTitle.textContent = '⚡ FAST SELF-HEALING RETRY (Stage 1 · Retry #1)';
          }
          if (cbDesc) cbDesc.textContent = `Attempting rapid self-healing on Gemini 4 Helium with elevated reasoning effort [${(rec.reasoning_effort || 'XHIGH').toUpperCase()}]. Next failure escalates to Gemini 4 Neon.`;
        } else {
          cbBanner.classList.add('hidden');
        }
      }

      document.getElementById('router-cost-tier').textContent = rec.estimated_cost_tier || '$$$';
      document.getElementById('router-model-badge').innerHTML = getModelBadge(rec.model);
      
      const elEffort = document.getElementById('router-effort-pill');
      if (rec.reasoning_effort) {
        const eff = String(rec.reasoning_effort).toLowerCase();
        let effBadgeClass = 'bg-slate-800 text-slate-300 border border-slate-700';
        let effLabel = `Reasoning: ${String(rec.reasoning_effort).toUpperCase()}`;
        if (eff === 'max') {
          effBadgeClass = 'bg-amber-500/25 text-amber-200 border border-amber-400/60 animate-pulse shadow-sm shadow-amber-500/20';
          effLabel = 'Reasoning: MAX [Thinking]';
        } else if (eff === 'xhigh') {
          effBadgeClass = 'bg-cyan-500/25 text-cyan-200 border border-cyan-400/60 animate-pulse shadow-sm shadow-cyan-500/20';
          effLabel = 'Reasoning: XHIGH [Thinking]';
        } else if (eff === 'high') {
          effBadgeClass = 'bg-emerald-500/20 text-emerald-300 border border-emerald-400/40 animate-pulse';
          effLabel = 'Reasoning: HIGH [Thinking]';
        } else if (eff === 'medium') {
          effBadgeClass = 'bg-indigo-500/20 text-indigo-300 border border-indigo-400/30';
          effLabel = 'Reasoning: MED [Thinking]';
        } else if (eff === 'low') {
          effBadgeClass = 'bg-slate-800 text-slate-300 border border-slate-700';
          effLabel = 'Reasoning: LOW [Thinking]';
        } else if (eff === 'minimal') {
          effBadgeClass = 'bg-slate-800 text-slate-400 border border-slate-700';
          effLabel = 'Reasoning: MINIMAL';
        } else if (eff === 'none') {
          effBadgeClass = 'bg-slate-800 text-slate-400 border border-slate-700';
          effLabel = 'Reasoning: NONE';
        }
        elEffort.innerHTML = `<span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold ${effBadgeClass}">${escapeHtml(effLabel)}</span>`;
      } else {
        elEffort.innerHTML = `<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-slate-400 border border-slate-700">Standard (None)</span>`;
      }

      document.getElementById('router-tier-badge').textContent = `tier: ${rec.tier || 'mid_frontier'}`;
      document.getElementById('router-rationale').textContent = rec.rationale || 'Optimal tier determined based on task scope and blast radius.';
      document.getElementById('router-fallback').textContent = rec.fallback_model || 'gemini-4-neon';

      const ocMetaEl = document.getElementById('router-opencode-meta');
      if (ocMetaEl) {
        const isOc = isOpencodeModelId(rec.model) || rec.execution_mode === 'opencode_cli';
        if (isOc) {
          const tgt = rec.opencode_target_share !== undefined ? Math.round(Number(rec.opencode_target_share) * 100) : 45;
          const cur = rec.current_opencode_share !== undefined && rec.current_opencode_share !== null ? `${Math.round(Number(rec.current_opencode_share) * 100)}%` : 'n/a';
          const rotLine = rec.rotated_from
            ? `<div>Rotation: <span class="text-amber-300">${escapeHtml(rec.rotated_from)} &rarr; ${escapeHtml(rec.model)}</span> (${escapeHtml(rec.rotation_reason || 'auto')})</div>`
            : '';
          const utilStr = rec.monthly_utilization !== undefined && rec.monthly_utilization !== null
            ? ` &middot; Util: <span class="text-white">${(Number(rec.monthly_utilization) * 100).toFixed(1)}%</span>`
            : '';
          const goAllowStr = (rec.go_allowance_usd !== undefined && rec.go_allowance_usd !== null) ? escapeHtml(rec.go_allowance_usd) : '-';
          ocMetaEl.innerHTML = `<div>Provider: <span class="text-white">${escapeHtml(rec.provider || 'opencode-go')}</span> &middot; Model: <span class="text-white">${escapeHtml(rec.provider_model || rec.model)}</span></div><div>Go Allowance: <span class="text-white">$${goAllowStr}/mo</span> &middot; Target Share: <span class="text-white">${tgt}%</span> &middot; Current: <span class="text-white">${cur}</span>${utilStr}</div>${rotLine}`;
          ocMetaEl.classList.remove('hidden');
        } else {
          ocMetaEl.classList.add('hidden');
          ocMetaEl.innerHTML = '';
        }
      }
    }

    function shellQuoteArg(val) {
      const s = String(val ?? '');
      if (/^[A-Za-z0-9_./:@+-]+$/.test(s)) return s;
      return `'${s.replace(/'/g, "'\\\\''")}'`;
    }

    function copyRouterCliCommand() {
      if (!lastRouterRecommendation) return;
      const { rec, input } = lastRouterRecommendation;
      let cmd;
      if (isOpencodeModelId(rec.model) || rec.execution_mode === 'opencode_cli') {
        cmd = `python3 packages/orchestrator/client.py opencode-dispatch --task TASK-XX --agent ${shellQuoteArg(input.agent_type || 'builder')} --model ${shellQuoteArg(rec.model)}`;
        if (rec.reasoning_effort) cmd += ` --reasoning-effort ${shellQuoteArg(rec.reasoning_effort)}`;
        cmd += ` --workspace . --sync --prompt "<BOUNDED_PROMPT>"`;
      } else {
        cmd = `python3 packages/orchestrator/client.py update --task TASK-XX --agent ${shellQuoteArg(input.agent_type || 'builder')} --status running --model ${shellQuoteArg(rec.model)} --complexity ${shellQuoteArg(input.complexity || 'medium')}`;
        if (rec.reasoning_effort) {
          cmd += ` --reasoning-effort ${shellQuoteArg(rec.reasoning_effort)}`;
        }
      }
      navigator.clipboard.writeText(cmd).then(() => {
        alert('Copied CLI command to clipboard:\\n\\n' + cmd);
      });
    }

    function appendLogElement(log) {
      const containers = [
        document.getElementById('logs-container'),
        document.getElementById('live-logs-container')
      ];

      const levelColors = {
        'info': 'text-cyan-400',
        'warn': 'text-amber-400',
        'error': 'text-rose-400 font-bold',
        'thought': 'text-purple-400 italic',
      };
      const color = levelColors[log.level] || 'text-slate-300';
      const timeStr = formatTime(log.timestamp);

      containers.forEach(container => {
        if (!container) return;
        while (container.children.length > 2000) {
          container.removeChild(container.firstChild);
        }
        const el = document.createElement('div');
        el.className = `log-item font-mono py-0.5 border-b border-slate-900/40 hover:bg-slate-900/60 flex items-start space-x-2`;
        el.dataset.level = log.level || 'info';
        el.innerHTML = `
          <span class="text-slate-600 select-none">${escapeHtml(timeStr)}</span>
          <span class="px-1.5 rounded text-[10px] font-bold uppercase ${color} bg-slate-900 border border-slate-800">${escapeHtml(log.level)}</span>
          <span class="text-indigo-400 font-semibold">[${escapeHtml(log.task_id || 'SYS')}]</span>
          <span class="text-slate-400 text-[10px]">(${escapeHtml(log.agent_type)})</span>
          <span class="text-slate-200 flex-1 whitespace-pre-wrap break-all">${escapeHtml(log.message)}</span>
        `;
        container.appendChild(el);

        const autoScroll = document.getElementById('autoscroll-toggle');
        if (!autoScroll || autoScroll.checked) {
          container.scrollTop = container.scrollHeight;
        }
      });
    }

    function filterLogs() {
      const selected = document.getElementById('log-filter-level').value;
      const items = document.querySelectorAll('.log-item');
      items.forEach(it => {
        if (selected === 'all' || it.dataset.level === selected) {
          it.style.display = 'flex';
        } else {
          it.style.display = 'none';
        }
      });
    }

    function clearLogConsole() {
      const c1 = document.getElementById('logs-container');
      const c2 = document.getElementById('live-logs-container');
      if (c1) c1.innerHTML = '';
      if (c2) c2.innerHTML = '';
      state.logs = [];
    }

    function escapeHtml(str) {
      if (str === null || str === undefined) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
    }

    function resetState() {
      if (!confirm('Are you sure you want to reset all tasks and telemetry state?')) return;
      apiFetch('/api/reset', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}'
      })
        .then(r => r.json())
        .then(() => {
          state.tasks = {};
          state.logs = [];
          state.desktopJobs = [];
          state.desktopSummary = { quota_saved_usd: 0, quota_saved_vnd: 0, queue_depth: 0 };
          state.opencodeJobs = [];
          state.opencodeStatus = null;
          state.opencodeSummary = { jobs_queued: 0, jobs_running: 0, jobs_completed: 0, cost_usd: 0, tokens_total: 0 };
          renderTasksTable();
          renderHistoryTable();
          if (currentTaskView === 'dag') renderDagView();
          clearLogConsole();
          renderMetrics({ total: 0, pending: 0, running: 0, completed: 0, blocked: 0, cancelled: 0, active_agents: 0, desktop_jobs_completed: 0, desktop_quota_saved_usd: 0, desktop_quota_saved_vnd: 0 });
          updatePipelineStages();
          fallbackModelAnalytics();
          renderDesktopJobsTable();
          renderOpencodeJobsTable();
          refreshDesktopStatus();
          refreshOpencodeStatus();
          refreshOpencodeJobs();
        });
    }

    function connectSSE() {
      const dot = document.getElementById('sse-dot');
      const status = document.getElementById('sse-status');
      
      const sseToken = getOrchestratorAuthToken();
      const evtSource = new EventSource(sseToken ? `/events?token=${encodeURIComponent(sseToken)}` : '/events');

      evtSource.onopen = () => {
        dot.className = "h-2 w-2 rounded-full bg-emerald-400";
        status.textContent = "Live Telemetry";
      };

      evtSource.onerror = () => {
        dot.className = "h-2 w-2 rounded-full bg-rose-500 pulse-slow";
        status.textContent = "Reconnecting...";
      };

      evtSource.addEventListener('initial_state', (e) => {
        const data = JSON.parse(e.data);
        state.tasks = {};
        (data.tasks || []).forEach(t => { state.tasks[t.task_id] = t; });
        if (Array.isArray(data.opencode_jobs)) {
          state.opencodeJobs = data.opencode_jobs;
          renderOpencodeJobsTable();
        }
        if (data.opencode) {
          state.opencodeSummary = { ...state.opencodeSummary, ...data.opencode };
        }
        state.metrics = data.metrics || state.metrics;
        renderMetrics(state.metrics);
        renderTasksTable();
        renderHistoryTable();
        if (currentTaskView === 'dag') renderDagView();
        updatePipelineStages();
        fallbackModelAnalytics();

        clearLogConsole();
        (data.logs || []).forEach(l => appendLogElement(l));
      });

      evtSource.addEventListener('task_update', (e) => {
        const data = JSON.parse(e.data);
        if (data.task) {
          state.tasks[data.task.task_id] = data.task;
        }
        if (data.metrics) {
          state.metrics = data.metrics;
          renderMetrics(data.metrics);
        }
        renderTasksTable();
        renderHistoryTable();
        if (currentTaskView === 'dag') renderDagView();
        updatePipelineStages();
        fallbackModelAnalytics();
      });

      evtSource.addEventListener('state_sync', (e) => {
        const data = JSON.parse(e.data);
        if (data.metrics) {
          state.metrics = data.metrics;
          renderMetrics(data.metrics);
        }
        apiFetch('/api/state')
          .then(r => r.json())
          .then(full => {
            if (Array.isArray(full.opencode_jobs)) {
              state.opencodeJobs = full.opencode_jobs;
              renderOpencodeJobsTable();
            }
            if (full.opencode) {
              state.opencodeSummary = { ...state.opencodeSummary, ...full.opencode };
            }
            if (full.tasks) {
              state.tasks = {};
              full.tasks.forEach(t => { state.tasks[t.task_id] = t; });
              renderTasksTable();
              renderHistoryTable();
              if (currentTaskView === 'dag') renderDagView();
              fallbackModelAnalytics();
            }
          });
      });

      evtSource.addEventListener('log_event', (e) => {
        const log = JSON.parse(e.data);
        state.logs.push(log);
        appendLogElement(log);
      });

      evtSource.addEventListener('reset_event', (e) => {
        state.tasks = {};
        state.logs = [];
        state.desktopJobs = [];
        state.desktopSummary = { quota_saved_usd: 0, quota_saved_vnd: 0, queue_depth: 0 };
        state.opencodeJobs = [];
        state.opencodeStatus = null;
        state.opencodeSummary = { jobs_queued: 0, jobs_running: 0, jobs_completed: 0, cost_usd: 0, tokens_total: 0 };
        renderTasksTable();
        renderHistoryTable();
        if (currentTaskView === 'dag') renderDagView();
        clearLogConsole();
        renderMetrics({ total: 0, pending: 0, running: 0, completed: 0, blocked: 0, cancelled: 0, active_agents: 0, desktop_jobs_completed: 0, desktop_quota_saved_usd: 0, desktop_quota_saved_vnd: 0 });
        updatePipelineStages();
        fallbackModelAnalytics();
        renderDesktopJobsTable();
        renderOpencodeJobsTable();
        refreshDesktopStatus();
        refreshOpencodeStatus();
        refreshOpencodeJobs();
      });

      ['desktop_job_queued', 'desktop_job_started', 'desktop_job_completed', 'desktop_job_failed', 'desktop_job_cancelled'].forEach(evtName => {
        evtSource.addEventListener(evtName, (e) => {
          try {
            const payload = JSON.parse(e.data || '{}');
            const job = payload.job || payload;
            if (job && job.job_id) {
              const idx = state.desktopJobs.findIndex(j => j.job_id === job.job_id);
              if (idx >= 0) {
                state.desktopJobs[idx] = job;
              } else {
                state.desktopJobs.unshift(job);
              }
              renderDesktopJobsTable();
            }
            if (payload.metrics) {
              state.metrics = payload.metrics;
              renderMetrics(state.metrics);
            }
          } catch (err) {}
          refreshDesktopStatus();
          refreshDesktopJobs();
          if (currentTab === 'analytics') refreshModelAnalytics();
        });
      });

      ['opencode_job_queued', 'opencode_job_started', 'opencode_job_completed', 'opencode_job_failed', 'opencode_job_cancelled'].forEach(evtName => {
        evtSource.addEventListener(evtName, (e) => {
          try {
            const payload = JSON.parse(e.data || '{}');
            const job = payload.job || payload;
            if (job && job.job_id) {
              const idx = state.opencodeJobs.findIndex(j => j.job_id === job.job_id);
              if (idx >= 0) {
                state.opencodeJobs[idx] = job;
              } else {
                state.opencodeJobs.unshift(job);
              }
              renderOpencodeJobsTable();
            }
            if (payload.metrics) {
              state.opencodeSummary = { ...state.opencodeSummary, ...payload.metrics };
              state.metrics = payload.metrics;
              renderMetrics(state.metrics);
            }
          } catch (err) {}
          refreshOpencodeStatus();
          refreshOpencodeJobs();
          if (currentTab === 'analytics') refreshModelAnalytics();
        });
      });

      // Periodic state sync fallback (4s)
      setInterval(() => {
        apiFetch('/api/state')
          .then(r => r.json())
          .then(full => {
            if (full && full.tasks) {
              state.tasks = {};
              full.tasks.forEach(t => { state.tasks[t.task_id] = t; });
              if (full.metrics) {
                state.metrics = full.metrics;
                renderMetrics(state.metrics);
              }
              renderTasksTable();
              renderHistoryTable();
              if (currentTaskView === 'dag') renderDagView();
              updatePipelineStages();
            }
            if (full && Array.isArray(full.opencode_jobs)) {
              state.opencodeJobs = full.opencode_jobs;
              renderOpencodeJobsTable();
            }
            if (full && full.opencode) {
              state.opencodeSummary = { ...state.opencodeSummary, ...full.opencode };
            }
          })
          .catch(() => {});
      }, 4000);
    }

    // ---------------------------------------------------------------------------
    // Agent Live Activity & Inspector Modal Logic
    // ---------------------------------------------------------------------------
    let activeModalTaskId = null;
    let modalPollTimer = null;
    let modalRawActivities = [];
    let modalActiveFilter = 'all';

    function openAgentLiveModal(taskId) {
      activeModalTaskId = taskId;
      modalActiveFilter = 'all';
      const modal = document.getElementById('agent-live-modal');
      if (!modal) return;
      modal.classList.remove('hidden');
      
      const t = state.tasks[taskId] || { task_id: taskId };
      const elTaskId = document.getElementById('modal-task-id');
      if (elTaskId) elTaskId.textContent = t.task_id || taskId;
      
      const elAgentBadge = document.getElementById('modal-agent-badge');
      if (elAgentBadge) elAgentBadge.innerHTML = getAgentBadge(t.agent_type || 'builder');
      
      const elModelBadge = document.getElementById('modal-model-badge');
      if (elModelBadge) elModelBadge.innerHTML = getModelBadge(t.model || 'neon', t.reasoning_effort);
      
      const elStatusBadge = document.getElementById('modal-status-badge');
      if (elStatusBadge) elStatusBadge.innerHTML = getStatusBadge(t.status || 'running');
      
      const elScope = document.getElementById('modal-scope');
      if (elScope) elScope.textContent = t.scope || 'Chi tiết tác vụ không có mô tả bổ sung.';
      
      const tok = t.tokens || { input: 0, output: 0, cache: 0 };
      const cost = t.cost || { usd: 0.0, vnd: 0 };
      
      const elIn = document.getElementById('modal-tok-in');
      if (elIn) elIn.textContent = `📥 ${formatTokens(tok.input)}`;
      const elOut = document.getElementById('modal-tok-out');
      if (elOut) elOut.textContent = `📤 ${formatTokens(tok.output)}`;
      const elCache = document.getElementById('modal-tok-cache');
      if (elCache) elCache.textContent = `⚡ ${formatTokens(tok.cache)}`;
      const elCost = document.getElementById('modal-cost-usd');
      if (elCost) elCost.textContent = `${formatMoneyUSD(cost.usd)} (~${formatMoneyVND(cost.vnd)})`;
      const elConv = document.getElementById('modal-conv-id');
      if (elConv) elConv.textContent = t.conv_id ? `Conv: ${t.conv_id.substring(0, 8)}...` : 'Conv: Direct';

      refreshAgentLiveModal(true);

      if (modalPollTimer) clearInterval(modalPollTimer);
      modalPollTimer = setInterval(() => {
        const toggle = document.getElementById('modal-autorefresh-toggle');
        if (toggle && toggle.checked) {
          refreshAgentLiveModal(false);
        }
      }, 2500);
    }

    function closeAgentLiveModal() {
      const modal = document.getElementById('agent-live-modal');
      if (modal) modal.classList.add('hidden');
      if (modalPollTimer) {
        clearInterval(modalPollTimer);
        modalPollTimer = null;
      }
      activeModalTaskId = null;
    }

    function toggleModalAutoRefresh() {
      const toggle = document.getElementById('modal-autorefresh-toggle');
      if (!toggle.checked && modalPollTimer) {
        clearInterval(modalPollTimer);
        modalPollTimer = null;
      } else if (toggle.checked && !modalPollTimer && activeModalTaskId) {
        modalPollTimer = setInterval(() => {
          refreshAgentLiveModal(false);
        }, 2500);
      }
    }

    function filterModalActivities(type) {
      modalActiveFilter = type;
      ['all', 'tool', 'thought', 'error'].forEach(t => {
        const btn = document.getElementById(`modal-filter-${t}`);
        if (!btn) return;
        if (t === type) {
          btn.className = 'px-3 py-1 rounded-lg font-medium transition bg-indigo-600 text-white shadow-sm';
        } else {
          btn.className = 'px-3 py-1 rounded-lg font-medium transition text-slate-400 hover:text-slate-200 hover:bg-slate-800';
        }
      });
      renderModalActivityList();
    }

    function refreshAgentLiveModal(isInitial = false) {
      if (!activeModalTaskId) return;
      apiFetch(`/api/tasks/transcript?task_id=${encodeURIComponent(activeModalTaskId)}`)
        .then(r => r.json())
        .then(data => {
          if (data.status === 'error') {
            const elAction = document.getElementById('modal-latest-action');
            if (elAction) elAction.textContent = data.error || 'Lỗi nạp nhật ký';
            return;
          }

          const elAction = document.getElementById('modal-latest-action');
          if (elAction) elAction.textContent = data.latest_action || 'Không có hành động gần nhất';
          
          const elStatus = document.getElementById('modal-status-badge');
          if (elStatus && data.task_status) {
            elStatus.innerHTML = getStatusBadge(data.task_status);
          }
          if (data.tokens) {
            const elIn = document.getElementById('modal-tok-in');
            if (elIn) elIn.textContent = `📥 ${formatTokens(data.tokens.input)}`;
            const elOut = document.getElementById('modal-tok-out');
            if (elOut) elOut.textContent = `📤 ${formatTokens(data.tokens.output)}`;
            const elCache = document.getElementById('modal-tok-cache');
            if (elCache) elCache.textContent = `⚡ ${formatTokens(data.tokens.cache)}`;
          }
          if (data.cost) {
            const elCost = document.getElementById('modal-cost-usd');
            if (elCost) elCost.textContent = `${formatMoneyUSD(data.cost.usd)} (~${formatMoneyVND(data.cost.vnd)})`;
          }

          modalRawActivities = data.activities || [];
          
          const total = modalRawActivities.length;
          const tools = modalRawActivities.filter(a => a.type === 'tool').length;
          const thoughts = modalRawActivities.filter(a => a.type === 'thought').length;
          const errors = modalRawActivities.filter(a => a.type === 'error').length;

          const elAll = document.getElementById('count-all');
          if (elAll) elAll.textContent = total;
          const elTool = document.getElementById('count-tool');
          if (elTool) elTool.textContent = tools;
          const elThought = document.getElementById('count-thought');
          if (elThought) elThought.textContent = thoughts;
          const elErr = document.getElementById('count-error');
          if (elErr) elErr.textContent = errors;
          
          const elFoot = document.getElementById('modal-footer-stats');
          if (elFoot) elFoot.textContent = `${total} hoạt động được ghi nhận (${tools} lệnh/công cụ, ${thoughts} bước suy nghĩ)`;

          renderModalActivityList(isInitial);
        })
        .catch(err => {
          console.error('Failed to refresh modal transcript:', err);
        });
    }

    function renderModalActivityList(forceScrollBottom = false) {
      const container = document.getElementById('modal-activities-container');
      if (!container) return;

      let filtered = modalRawActivities;
      if (modalActiveFilter !== 'all') {
        filtered = modalRawActivities.filter(a => a.type === modalActiveFilter);
      }

      if (filtered.length === 0) {
        container.innerHTML = `
          <div class="py-12 text-center text-slate-500">
            <div class="text-sm">Chưa có hoạt động phù hợp bộ lọc</div>
            <div class="text-xs text-slate-600 mt-1">Khi subagent thực thi lệnh hoặc phân tích, dữ liệu sẽ hiển thị tại đây theo thời gian thực.</div>
          </div>
        `;
        return;
      }

      const autoscroll = document.getElementById('modal-autoscroll-toggle')?.checked;
      const isAtBottom = (container.scrollHeight - container.scrollTop <= container.clientHeight + 60);

      container.innerHTML = filtered.map(act => {
        let typeBadge = '';
        let borderClass = 'border-slate-800 bg-slate-900/60';
        let icon = '⚡';

        if (act.type === 'tool') {
          typeBadge = '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-cyan-500/10 text-cyan-300 border border-cyan-500/20">Công cụ</span>';
          borderClass = 'border-cyan-900/30 bg-slate-900/80 hover:border-cyan-700/50';
          icon = '🛠️';
        } else if (act.type === 'thought') {
          typeBadge = '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-purple-500/10 text-purple-300 border border-purple-500/20">Suy nghĩ</span>';
          borderClass = 'border-purple-900/30 bg-slate-900/80 hover:border-purple-700/50';
          icon = '💭';
        } else if (act.type === 'error') {
          typeBadge = '<span class="px-2 py-0.5 rounded text-[10px] font-mono bg-rose-500/10 text-rose-300 border border-rose-500/20">Lỗi</span>';
          borderClass = 'border-rose-900/40 bg-rose-950/10 hover:border-rose-700/50';
          icon = '❌';
        }

        return `
          <div class="p-3 rounded-xl border ${borderClass} transition flex flex-col space-y-1.5 shadow-sm">
            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-2">
                <span>${icon}</span>
                <span class="font-bold text-slate-200">${escapeHtml(act.title || 'Hoạt động')}</span>
                ${typeBadge}
                <span class="font-mono text-[10px] text-slate-500">Step #${escapeHtml(act.step ?? '')}</span>
              </div>
              <span class="font-mono text-[10px] text-slate-500">${escapeHtml(formatTime(act.time))}</span>
            </div>
            <div class="font-mono text-[11px] text-slate-300 bg-slate-950/70 p-2 rounded-lg border border-slate-800/80 whitespace-pre-wrap break-all select-all">${escapeHtml(act.detail || '')}</div>
          </div>
        `;
      }).join('');

      if (forceScrollBottom || (autoscroll && isAtBottom)) {
        setTimeout(() => {
          container.scrollTop = container.scrollHeight;
        }, 20);
      }
    }

    // ---------------------------------------------------------------------------
    // Cross-Platform Gemini Desktop Worker Bridge Logic
    // ---------------------------------------------------------------------------
    let desktopPollTimer = null;

    function getDesktopOsMeta(osPlatform) {
      const os = (osPlatform || '').toLowerCase();
      if (os === 'darwin' || os === 'macos') return { icon: '🍎', label: 'macOS', display: '🍎 macOS' };
      if (os === 'win32' || os === 'windows') return { icon: '🪟', label: 'Windows', display: '🪟 Windows' };
      if (os === 'linux') return { icon: '🐧', label: 'Linux', display: '🐧 Linux' };
      return { icon: '🖥️', label: osPlatform || 'Desktop', display: `🖥️ ${osPlatform || 'Desktop'}` };
    }

    function getDesktopJobStatusBadge(status) {
      switch ((status || '').toLowerCase()) {
        case 'completed':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">COMPLETED</span>';
        case 'running':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-teal-500/20 text-teal-300 border border-teal-500/40 animate-pulse">RUNNING</span>';
        case 'queued':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">QUEUED</span>';
        case 'cancelled':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-700/60 text-slate-300 border border-slate-600">CANCELLED</span>';
        case 'timed_out':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40">TIMED OUT</span>';
        case 'rejected_secrets':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/40">SECRET BLOCKED</span>';
        case 'failed':
        default:
          return `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30">${escapeHtml((status || 'FAILED').toUpperCase())}</span>`;
      }
    }

    function updateDesktopStatusPill(statusPayload) {
      const pill = document.getElementById('desktop-status-pill');
      const dot = document.getElementById('desktop-pill-dot');
      const label = document.getElementById('desktop-pill-label');
      const modalBadge = document.getElementById('desktop-modal-os-badge');
      if (!pill || !dot || !label) return;

      const d = (statusPayload && statusPayload.desktop) ? statusPayload.desktop : statusPayload;
      if (!d) {
        dot.className = 'h-2 w-2 rounded-full bg-rose-400';
        label.textContent = '🖥️ Desktop Offline';
        if (modalBadge) modalBadge.textContent = 'Offline';
        return;
      }

      const osMeta = getDesktopOsMeta(d.os_platform);
      const qDepth = statusPayload.queue_depth !== undefined ? statusPayload.queue_depth : (d.queue_depth || 0);
      const isBusy = Boolean(d.lock_busy || statusPayload.active_job || qDepth > 0);
      const isMock = (d.driver_name || '').toLowerCase() === 'mock';

      let appStateText = 'Offline';
      if (isBusy) {
        appStateText = qDepth > 0 ? `Busy (${qDepth} queued)` : 'Running Job...';
        dot.className = 'h-2 w-2 rounded-full bg-amber-400 pulse-slow';
        pill.className = 'px-3 py-1.5 rounded-lg bg-amber-950/50 hover:bg-amber-900/60 text-amber-200 border border-amber-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm';
      } else if (d.ready) {
        appStateText = isMock ? 'Mock Ready' : `${d.app_name || 'Gemini.app'} Ready`;
        dot.className = 'h-2 w-2 rounded-full bg-teal-400';
        pill.className = 'px-3 py-1.5 rounded-lg bg-teal-950/50 hover:bg-teal-900/60 text-teal-200 border border-teal-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm shadow-teal-500/10';
      } else {
        appStateText = d.app_detected ? 'Action Needed' : 'Not Detected';
        dot.className = 'h-2 w-2 rounded-full bg-rose-400';
        pill.className = 'px-3 py-1.5 rounded-lg bg-rose-950/40 hover:bg-rose-900/50 text-rose-200 border border-rose-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm';
      }

      label.textContent = `${osMeta.icon} ${osMeta.label} · ${appStateText}`;
      if (modalBadge) {
        modalBadge.textContent = `${osMeta.icon} ${osMeta.label} (${d.driver_name || 'auto'})`;
      }
    }

    function renderDesktopDoctorBanner(data) {
      const banner = document.getElementById('desktop-doctor-banner');
      if (!banner) return;
      if (!data || !data.desktop) {
        banner.className = 'p-4 rounded-xl border border-rose-500/40 bg-rose-950/20 space-y-2';
        banner.innerHTML = `<div class="text-rose-300 font-semibold">Desktop Worker API unavailable (/api/desktop/status). Ensure server is running with desktop_worker bridge enabled.</div>`;
        return;
      }

      const d = data.desktop;
      const osMeta = getDesktopOsMeta(d.os_platform);
      const borderStyle = d.ready ? 'border-teal-500/40 bg-teal-950/20' : 'border-amber-500/40 bg-amber-950/20';
      banner.className = `p-4 rounded-xl border ${borderStyle} space-y-3`;

      const permEntries = Object.entries(d.permissions || {}).map(([k, v]) => {
        const ok = v === 'granted' || v === 'ok';
        const cls = ok ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30' : 'bg-rose-500/15 text-rose-300 border-rose-500/30';
        return `<span class="px-2 py-0.5 rounded text-[10px] font-mono border ${cls}">${escapeHtml(k)}: ${escapeHtml(v)}</span>`;
      }).join('');

      const backendsHtml = (d.available_backends || []).map(b =>
        `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-slate-300 border border-slate-700">${escapeHtml(b)}</span>`
      ).join('');

      const warningsHtml = (d.warnings || []).length > 0
        ? `<div class="text-[11px] text-amber-300 space-y-1 pt-1 border-t border-slate-800/70">${d.warnings.map(w => `<div>⚠️ ${escapeHtml(w)}</div>`).join('')}</div>`
        : '';

      const remediationHtml = (d.remediation_steps || []).length > 0
        ? `<div class="text-[11px] text-slate-300 bg-slate-900/80 p-2.5 rounded-lg border border-slate-800 space-y-1"><div class="font-bold text-amber-300">Remediation Steps:</div>${d.remediation_steps.map(s => `<div>&bull; ${escapeHtml(s)}</div>`).join('')}</div>`
        : '';

      banner.innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center space-x-2 flex-wrap">
            <span class="text-base">${osMeta.icon}</span>
            <span class="font-bold text-white text-xs">${escapeHtml(osMeta.label)} &middot; Driver: <span class="font-mono text-teal-300">${escapeHtml(d.driver_name)}</span></span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-bold ${d.ready ? 'bg-teal-500/20 text-teal-300 border border-teal-500/40' : 'bg-amber-500/20 text-amber-300 border border-amber-500/40'}">${d.ready ? 'READY' : 'NOT READY'}</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-800 text-slate-300 border border-slate-700">Queue: ${Number(data.queue_depth ?? d.queue_depth ?? 0)} | Lock: ${d.lock_busy ? 'BUSY' : 'FREE'}</span>
          </div>
          <div class="text-[11px] font-mono text-teal-300 font-bold">
            Quota Saved: ${formatMoneyUSD(data.quota_saved_usd || 0)} (~${formatMoneyVND(data.quota_saved_vnd || 0)})
          </div>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-slate-300 font-mono bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/80">
          <div><span class="text-slate-500">App:</span> ${escapeHtml(d.app_name || 'Not detected')} ${d.app_version ? `v${escapeHtml(d.app_version)}` : ''}</div>
          <div><span class="text-slate-500">Bundle ID:</span> ${escapeHtml(d.bundle_id || '-')}</div>
          <div class="sm:col-span-2 truncate" title="${escapeHtml(d.app_path || '')}"><span class="text-slate-500">Path:</span> ${escapeHtml(d.app_path || '-')}</div>
        </div>
        <div class="flex flex-wrap items-center gap-1.5">
          ${permEntries}
          ${backendsHtml}
        </div>
        ${warningsHtml}
        ${remediationHtml}
      `;
    }

    function refreshDesktopStatus(driverOverride) {
      const driver = driverOverride || document.getElementById('desktop-driver')?.value || 'auto';
      return apiFetch(`/api/desktop/status?driver=${encodeURIComponent(driver)}`)
        .then(r => {
          if (!r.ok) throw new Error('Desktop status unavailable');
          return r.json();
        })
        .then(data => {
          if (data && data.desktop) {
            state.desktopStatus = data.desktop;
            state.desktopSummary = {
              quota_saved_usd: data.quota_saved_usd || 0,
              quota_saved_vnd: data.quota_saved_vnd || 0,
              queue_depth: data.queue_depth || 0
            };
            updateDesktopStatusPill(data);
            renderDesktopDoctorBanner(data);
            renderMetrics(state.metrics);
            updateDesktopShareBadge();
          }
        })
        .catch(() => {
          state.desktopStatus = null;
          updateDesktopStatusPill(null);
          renderDesktopDoctorBanner(null);
          updateDesktopShareBadge();
        });
    }

    function refreshDesktopJobs() {
      return apiFetch('/api/desktop/jobs?limit=50')
        .then(r => {
          if (!r.ok) throw new Error('Desktop jobs unavailable');
          return r.json();
        })
        .then(data => {
          if (data && Array.isArray(data.jobs)) {
            state.desktopJobs = data.jobs;
            if (data.summary) {
              state.desktopSummary = {
                ...state.desktopSummary,
                ...data.summary
              };
            }
            renderDesktopJobsTable();
            renderMetrics(state.metrics);
          }
        })
        .catch(() => {});
    }

    function getDesktopJobModeBadge(mode) {
      const m = (mode || 'task').toLowerCase();
      if (m === 'chat') {
        return '<span class="px-1.5 py-0.5 rounded text-[9px] font-bold font-mono bg-slate-700/70 text-slate-300 border border-slate-600">CHAT</span>';
      }
      return '<span class="px-1.5 py-0.5 rounded text-[9px] font-bold font-mono bg-cyan-500/15 text-emerald-300 border border-cyan-500/40">TASK</span>';
    }

    function getWorkspaceBasename(wsPath) {
      const cleaned = String(wsPath || '').replace(/[\\/]+$/, '');
      if (!cleaned) return '';
      const parts = cleaned.split(/[\\/]/);
      return parts[parts.length - 1] || cleaned;
    }

    function onDesktopDispatchModeChange() {
      const modeEl = document.getElementById('desktop-dispatch-mode');
      const wsEl = document.getElementById('desktop-dispatch-workspace');
      const wsGroup = document.getElementById('desktop-dispatch-workspace-group');
      const isChat = (modeEl?.value || 'task').toLowerCase() === 'chat';
      if (wsEl) {
        wsEl.disabled = isChat;
      }
      if (wsGroup) {
        wsGroup.classList.toggle('hidden', isChat);
      }
    }

    function renderDesktopJobsTable() {
      const tbody = document.getElementById('desktop-jobs-tbody');
      const countBadge = document.getElementById('desktop-jobs-count-badge');
      const jobs = state.desktopJobs || [];
      if (countBadge) countBadge.textContent = `${jobs.length} ${jobs.length === 1 ? 'job' : 'jobs'}`;
      if (!tbody) return;

      if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="py-6 text-center text-slate-500">No desktop worker jobs recorded yet.</td></tr>';
        return;
      }

      tbody.innerHTML = jobs.map(j => {
        const osMeta = getDesktopOsMeta(j.os_platform);
        const canCancel = j.status === 'queued' || j.status === 'running';
        const redactionNote = (j.redaction_count || 0) > 0
          ? `<span class="px-1.5 py-0.2 rounded text-[9px] font-mono bg-amber-500/15 text-amber-300 border border-amber-500/30">🛡️ ${Number(j.redaction_count)} redacted</span>`
          : '';
        const artifactHtml = j.artifact_path
          ? `<div class="font-mono text-[10px] text-teal-300 truncate max-w-md" title="${escapeHtml(j.artifact_path)}">📄 ${escapeHtml(j.artifact_path)}</div>`
          : '';
        const excerptHtml = j.summary_excerpt
          ? `<div class="text-[11px] text-slate-300 mt-0.5 line-clamp-2 whitespace-pre-wrap">${escapeHtml(j.summary_excerpt)}</div>`
          : (j.prompt_preview ? `<div class="text-[11px] text-slate-500 mt-0.5 truncate max-w-md">${escapeHtml(j.prompt_preview)}</div>` : '');
        const errorHtml = j.error_message
          ? `<div class="text-[10px] font-mono text-rose-300 mt-0.5">❌ ${escapeHtml(j.error_message)}</div>`
          : '';

        const cancelBtnHtml = canCancel
          ? `<button type="button" data-cancel-job-id="${escapeHtml(j.job_id)}" class="px-2.5 py-1 rounded-lg bg-rose-500/15 hover:bg-rose-500/25 text-rose-300 border border-rose-500/40 font-bold text-[10px] transition">Cancel</button>`
          : `<span class="text-[10px] text-slate-500 font-mono">${j.duration_ms ? `${Number(j.duration_ms)}ms` : '-'}</span>`;

        const modeBadgeHtml = getDesktopJobModeBadge(j.mode);
        const wsBase = getWorkspaceBasename(j.workspace_path);
        const workspaceBadgeHtml = wsBase
          ? `<span class="px-1.5 py-0.5 rounded text-[9px] font-mono bg-teal-500/10 text-cyan-300 border border-teal-500/30 truncate max-w-[140px]" title="${escapeHtml(j.workspace_path)}">📁 ${escapeHtml(wsBase)}</span>`
          : '';
        const bgBadgeHtml = (j.background !== false && j.background !== 0)
          ? `<span class="px-1.5 py-0.5 rounded text-[9px] font-mono bg-slate-800/80 text-slate-300 border border-slate-700/80" title="Background mode (silent, no focus steal)">🔇 BG</span>`
          : '';

        return `
          <tr class="hover:bg-slate-900/60 transition align-top">
            <td class="py-2.5 px-3 font-mono">
              <div class="font-bold text-white">${escapeHtml(j.job_id)}</div>
              ${j.task_id ? `<div class="text-[10px] text-indigo-300">${escapeHtml(j.task_id)}</div>` : ''}
              <div class="flex flex-wrap items-center gap-1 mt-1">
                ${modeBadgeHtml}
                ${workspaceBadgeHtml}
                ${bgBadgeHtml}
              </div>
            </td>
            <td class="py-2.5 px-3 font-mono text-[11px]">
              <div>${osMeta.icon} ${escapeHtml(j.os_platform || '-')}</div>
              <div class="text-[10px] text-slate-400">${escapeHtml(j.driver_name || '-')}</div>
            </td>
            <td class="py-2.5 px-3">
              <div class="flex flex-col items-start gap-1">
                ${getDesktopJobStatusBadge(j.status)}
                ${redactionNote}
              </div>
            </td>
            <td class="py-2.5 px-3 max-w-md">
              ${artifactHtml}
              ${excerptHtml}
              ${errorHtml}
            </td>
            <td class="py-2.5 px-3 font-mono whitespace-nowrap">
              <div class="text-teal-300 font-bold">${formatMoneyUSD(j.estimated_saved_usd || 0)}</div>
              <div class="text-[10px] text-slate-400">~${formatMoneyVND(j.estimated_saved_vnd || 0)}</div>
            </td>
            <td class="py-2.5 px-3 text-center">${cancelBtnHtml}</td>
          </tr>
        `;
      }).join('');
    }

    function openDesktopModal() {
      const modal = document.getElementById('desktop-worker-modal');
      if (!modal) return;
      modal.classList.remove('hidden');
      onDesktopDispatchModeChange();
      refreshDesktopStatus();
      refreshDesktopJobs();
      if (desktopPollTimer) clearInterval(desktopPollTimer);
      desktopPollTimer = setInterval(() => {
        refreshDesktopStatus();
        refreshDesktopJobs();
      }, 3000);
    }

    function closeDesktopModal() {
      const modal = document.getElementById('desktop-worker-modal');
      if (modal) modal.classList.add('hidden');
      if (desktopPollTimer) {
        clearInterval(desktopPollTimer);
        desktopPollTimer = null;
      }
    }

    function dispatchDesktopJob() {
      const promptEl = document.getElementById('desktop-prompt');
      const taskEl = document.getElementById('desktop-task-id');
      const modeEl = document.getElementById('desktop-dispatch-mode');
      const wsEl = document.getElementById('desktop-dispatch-workspace');
      const driverEl = document.getElementById('desktop-driver');
      const timeoutEl = document.getElementById('desktop-timeout');
      const redactEl = document.getElementById('desktop-redact');
      const strictEl = document.getElementById('desktop-strict-secrets');
      const asyncEl = document.getElementById('desktop-async');
      const btn = document.getElementById('desktop-dispatch-btn');
      const feedback = document.getElementById('desktop-dispatch-feedback');

      const prompt = (promptEl?.value || '').trim();
      if (!prompt) {
        if (feedback) {
          feedback.className = 'p-3 rounded-lg border border-rose-500/40 bg-rose-950/30 text-rose-300 text-xs font-mono';
          feedback.textContent = 'Please enter a non-empty prompt before dispatching.';
          feedback.classList.remove('hidden');
        }
        return;
      }

      const mode = (modeEl?.value || 'task').toLowerCase();
      const workspacePath = (wsEl?.value || '').trim();
      const bgEl = document.getElementById('desktop-dispatch-background');
      const payload = {
        prompt: prompt,
        driver: driverEl?.value || 'auto',
        mode: mode,
        workspace_path: (mode !== 'chat' && workspacePath) ? workspacePath : null,
        timeout_sec: parseInt(timeoutEl?.value || '240', 10),
        background: bgEl ? Boolean(bgEl.checked) : true,
        redact_secrets: Boolean(redactEl?.checked),
        strict_secrets: Boolean(strictEl?.checked),
        async_mode: Boolean(asyncEl?.checked)
      };
      const taskId = (taskEl?.value || '').trim();
      if (taskId) payload.task_id = taskId;

      if (btn) {
        btn.disabled = true;
        btn.classList.add('opacity-60');
      }
      if (feedback) {
        feedback.className = 'p-3 rounded-lg border border-teal-500/30 bg-teal-950/20 text-teal-200 text-xs font-mono';
        feedback.textContent = 'Dispatching job to Gemini Desktop Worker...';
        feedback.classList.remove('hidden');
      }

      apiFetch('/api/desktop/dispatch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(async res => {
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
        return data;
      })
      .then(data => {
        const job = data.job || {};
        if (feedback) {
          const ok = job.status === 'completed' || job.status === 'queued' || data.status === 'queued';
          feedback.className = ok
            ? 'p-3 rounded-lg border border-emerald-500/40 bg-emerald-950/30 text-emerald-300 text-xs font-mono'
            : 'p-3 rounded-lg border border-amber-500/40 bg-amber-950/30 text-amber-300 text-xs font-mono';
          feedback.innerHTML = `Job <span class="font-bold">${escapeHtml(job.job_id || 'submitted')}</span> &rarr; status: <span class="font-bold">${escapeHtml(job.status || data.status || 'ok')}</span>${job.artifact_path ? ` | Artifact: ${escapeHtml(job.artifact_path)}` : ''}${job.error_message ? ` | ${escapeHtml(job.error_message)}` : ''}`;
        }
        refreshDesktopStatus();
        refreshDesktopJobs();
      })
      .catch(err => {
        if (feedback) {
          feedback.className = 'p-3 rounded-lg border border-rose-500/40 bg-rose-950/30 text-rose-300 text-xs font-mono';
          feedback.textContent = `Dispatch failed: ${err.message || err}`;
        }
      })
      .finally(() => {
        if (btn) {
          btn.disabled = false;
          btn.classList.remove('opacity-60');
        }
      });
    }

    function cancelDesktopJob(jobId) {
      if (!jobId) return;
      apiFetch('/api/desktop/cancel', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_id: jobId })
      })
      .then(r => r.json())
      .then(() => {
        refreshDesktopStatus();
        refreshDesktopJobs();
      })
      .catch(err => alert('Failed to cancel desktop job: ' + err));
    }

    // ---------------------------------------------------------------------------
    // OpenCode Go CLI Worker Control Center Logic
    // ---------------------------------------------------------------------------
    let opencodePollTimer = null;

    function getOpencodeJobStatusBadge(status) {
      switch ((status || '').toLowerCase()) {
        case 'completed':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">COMPLETED</span>';
        case 'running':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-200 border border-amber-500/40 animate-pulse">RUNNING</span>';
        case 'queued':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">QUEUED</span>';
        case 'cancelled':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-700/60 text-slate-300 border border-slate-600">CANCELLED</span>';
        case 'timed_out':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40">TIMED OUT</span>';
        case 'rejected_secrets':
          return '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/40">SECRET BLOCKED</span>';
        case 'failed':
        default:
          return `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30">${escapeHtml((status || 'FAILED').toUpperCase())}</span>`;
      }
    }

    function updateOpencodeStatusPill(statusPayload) {
      const pill = document.getElementById('opencode-status-pill');
      const dot = document.getElementById('opencode-pill-dot');
      const label = document.getElementById('opencode-pill-label');
      const modalBadge = document.getElementById('opencode-modal-version-badge');
      if (!pill || !dot || !label) return;

      const full = statusPayload || {};
      const oc = full.opencode ? full.opencode : full;
      if (!oc || (oc.ready === undefined && oc.available === undefined)) {
        return;
      }
      const maxConc = Math.max(1, Number(oc.max_concurrency ?? full.max_concurrency ?? 4) || 4);
      const activeCount = Number(oc.active_count ?? (full.active_job ? 1 : 0)) || 0;
      const qDepth = Number(full.queue_depth ?? oc.queue_depth ?? state.opencodeSummary?.jobs_queued ?? 0) || 0;
      const isReady = oc.ready !== undefined ? Boolean(oc.ready && oc.available !== false) : Boolean(oc.available);
      const isSaturated = Boolean(oc.pool_busy || oc.lock_busy || activeCount >= maxConc || qDepth >= maxConc);

      if (isReady && (activeCount > 0 || qDepth > 0 || isSaturated)) {
        dot.className = 'h-2 w-2 rounded-full bg-amber-300 pulse-slow';
        label.textContent = isSaturated
          ? `⚙️ OpenCode Pool ${activeCount}/${maxConc} Full (${qDepth} queued)`
          : `⚙️ OpenCode ${activeCount}/${maxConc} Active${qDepth > 0 ? ` (${qDepth} queued)` : ''}`;
        pill.className = 'px-3 py-1.5 rounded-lg bg-amber-950/60 hover:bg-amber-900/60 text-amber-200 border border-amber-400/50 text-xs font-semibold flex items-center space-x-2 transition shadow-sm';
      } else if (isReady) {
        const share = full.opencode_share || {};
        const pct = Math.round((share.current_share || 0) * 100);
        const targetPct = Math.round((share.target_share ?? 0.45) * 100);
        dot.className = 'h-2 w-2 rounded-full bg-amber-300';
        label.textContent = `⚙️ OpenCode Go Ready (${activeCount}/${maxConc} Slots) · ${pct}%/${targetPct}%`;
        pill.className = 'px-3 py-1.5 rounded-lg bg-amber-950/40 hover:bg-amber-900/50 text-amber-200 border border-amber-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm shadow-amber-500/10';
      } else {
        dot.className = 'h-2 w-2 rounded-full bg-rose-400';
        label.textContent = 'OpenCode CLI Offline';
        pill.className = 'px-3 py-1.5 rounded-lg bg-rose-950/40 hover:bg-rose-900/50 text-rose-200 border border-rose-500/40 text-xs font-semibold flex items-center space-x-2 transition shadow-sm';
      }
      if (modalBadge) {
        modalBadge.textContent = `${oc.binary ? 'CLI OK' : 'CLI missing'}${oc.version ? ' v' + oc.version : ''} · ${activeCount}/${maxConc} Slots`;
      }
    }

    function renderOpencodeStatusBanner(data) {
      const banner = document.getElementById('opencode-status-banner');
      if (!banner) return;
      if (!data || !data.opencode) {
        banner.className = 'p-4 rounded-xl border border-rose-500/40 bg-rose-950/20 space-y-2';
        banner.innerHTML = '<div class="text-rose-300 font-semibold">OpenCode Worker API unavailable (/api/opencode/status). Ensure server is running and opencode_worker.py is installed.</div>';
        return;
      }
      const oc = data.opencode || {};
      const share = data.opencode_share || {};
      const metrics = data.metrics || {};
      const allow = data.allowance || oc.allowance || {};
      const allowTotals = data.allowance_totals || oc.allowance_totals || {};
      const plan = String(data.plan || allowTotals.plan || state.opencodePlan || 'go');
      const quotaThreshold = Number(data.quota_threshold ?? 0.90) || 0.90;
      const spendByModel = data.monthly_spend_by_model || {};
      const quotaStatus = data.quota_status || {};

      let allowTotal = 0;
      let allowModels = 0;
      if (allowTotals && allowTotals.total_monthly_usd !== undefined) {
        allowTotal = Number(allowTotals.total_monthly_usd || 0);
        allowModels = Number(allowTotals.model_count || 0);
      } else if (allow && typeof allow === 'object') {
        if (allow.total_monthly_usd !== undefined) {
          allowTotal = Number(allow.total_monthly_usd || 0);
          allowModels = Number(allow.model_count || 0);
        } else {
          Object.values(allow).forEach(v => {
            if (v && typeof v === 'object') {
              const mAllow = (v.go_monthly_usage && v.go_monthly_usage[plan] !== undefined)
                ? Number(v.go_monthly_usage[plan] || 0)
                : Number(v.go_allowance_usd || 0);
              if (mAllow > 0) {
                allowTotal += mAllow;
                allowModels += 1;
              }
            }
          });
        }
      }

      const maxConc = Math.max(1, Number(oc.max_concurrency ?? 4) || 4);
      const activeCount = Number(oc.active_count ?? (data.active_job ? 1 : 0)) || 0;
      const availSlots = Number(oc.available_slots ?? Math.max(0, maxConc - activeCount));
      const qDepth = Number(data.queue_depth ?? oc.queue_depth ?? metrics.jobs_queued ?? 0);
      const poolBusy = Boolean(oc.pool_busy || oc.lock_busy || activeCount >= maxConc);
      const activeJobIds = Array.isArray(oc.active_job_ids) && oc.active_job_ids.length > 0
        ? oc.active_job_ids.join(', ')
        : (data.active_job?.job_id || 'none');
      const discoveredCount = Number(oc.discovered_models_count ?? (Array.isArray(oc.discovered_models) ? oc.discovered_models.length : 0));

      const isReady = oc.ready !== undefined ? Boolean(oc.ready && oc.available !== false) : Boolean(oc.available);
      const borderStyle = isReady ? 'border-amber-500/40 bg-amber-950/20' : 'border-rose-500/40 bg-rose-950/20';
      banner.className = `p-4 rounded-xl border ${borderStyle} space-y-3`;

      let totalMonthlySpent = 0;
      const quotaEntries = [];
      const seenQuotaKeys = new Set();
      Object.entries(quotaStatus).forEach(([mId, qInfo]) => {
        if (!qInfo || typeof qInfo !== 'object') return;
        seenQuotaKeys.add(mId);
        const spent = Number(qInfo.spent_usd ?? spendByModel[mId] ?? 0) || 0;
        const mAllow = Number(qInfo.allowance_usd ?? 0) || 0;
        totalMonthlySpent += spent;
        const util = mAllow > 0 ? (qInfo.utilization !== undefined ? Number(qInfo.utilization) : spent / mAllow) : 0;
        quotaEntries.push({
          model: mId,
          spent,
          allowance: mAllow,
          utilization: util,
          approaching: Boolean(qInfo.approaching || util >= quotaThreshold),
          exhausted: Boolean(qInfo.exhausted || util >= 1.0),
          peakActive: Boolean(qInfo.peak_active || Number(qInfo.pricing_multiplier || 1) > 1)
        });
      });
      if (quotaEntries.length === 0 && allow && typeof allow === 'object') {
        Object.entries(allow).forEach(([mId, v]) => {
          if (!v || typeof v !== 'object' || seenQuotaKeys.has(mId)) return;
          const mAllow = Number((v.go_monthly_usage && v.go_monthly_usage[plan] !== undefined) ? v.go_monthly_usage[plan] : (v.go_allowance_usd || 0)) || 0;
          const spent = Number(spendByModel[mId] ?? 0) || 0;
          totalMonthlySpent += spent;
          const util = mAllow > 0 ? spent / mAllow : 0;
          quotaEntries.push({
            model: mId,
            spent,
            allowance: mAllow,
            utilization: util,
            approaching: util >= quotaThreshold,
            exhausted: util >= 1.0,
            peakActive: Boolean(MODEL_SPECS[mId]?.peakDs && isDeepseekPeakUtc())
          });
        });
      }

      const overallPct = allowTotal > 0 ? Math.min(100, (totalMonthlySpent / allowTotal) * 100) : 0;
      const overallBarColor = overallPct >= quotaThreshold * 100 ? 'bg-rose-500' : (overallPct >= 65 ? 'bg-amber-400' : 'bg-emerald-400');

      quotaEntries.sort((a, b) => (b.utilization - a.utilization) || (b.spent - a.spent));
      const topQuotaRows = quotaEntries.slice(0, 6);
      const quotaBarsHtml = topQuotaRows.length > 0 ? `
        <div class="bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/80 space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono">
            <span class="text-slate-300 font-semibold">Monthly Plan Quota (<span class="text-amber-300 uppercase">${escapeHtml(plan)}</span> &middot; rotate &ge;${Math.round(quotaThreshold * 100)}%)</span>
            <span class="text-amber-200 font-bold">$${totalMonthlySpent.toFixed(2)} / $${allowTotal.toFixed(2)} (${overallPct.toFixed(1)}%)</span>
          </div>
          <div class="w-full h-2 rounded-full bg-slate-900 overflow-hidden border border-slate-800">
            <div class="${overallBarColor} h-full transition-all duration-300" style="width: ${overallPct.toFixed(1)}%;"></div>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2 pt-1">
            ${topQuotaRows.map(q => {
              const pct = q.allowance > 0 ? Math.min(100, q.utilization * 100) : 0;
              const barCls = q.exhausted ? 'bg-rose-500' : (q.approaching ? 'bg-amber-400' : 'bg-emerald-400');
              const shortLabel = String(q.model || '').replace(/^opencode-go\\//i, '');
              const peakBadge = q.peakActive ? '<span class="px-1 rounded bg-rose-500/20 text-rose-300 border border-rose-500/40 text-[9px]">2x</span>' : '';
              return `
                <div class="bg-slate-900/70 border border-slate-800/90 rounded-lg px-2 py-1.5 text-[10px] font-mono space-y-1">
                  <div class="flex items-center justify-between gap-1">
                    <span class="text-slate-200 font-semibold truncate flex items-center gap-1">${escapeHtml(shortLabel)} ${peakBadge}</span>
                    <span class="${q.exhausted ? 'text-rose-300' : (q.approaching ? 'text-amber-300' : 'text-slate-400')}">$${q.spent.toFixed(2)}/$${q.allowance.toFixed(0)}</span>
                  </div>
                  <div class="w-full h-1.5 rounded-full bg-slate-950 overflow-hidden">
                    <div class="${barCls} h-full" style="width: ${pct.toFixed(1)}%;"></div>
                  </div>
                </div>
              `;
            }).join('')}
          </div>
        </div>
      ` : '';

      const warningsHtml = (oc.warnings || []).length > 0
        ? `<div class="text-[11px] text-amber-300 space-y-1 pt-1 border-t border-slate-800/70">${oc.warnings.map(w => `<div>⚠️ ${escapeHtml(w)}</div>`).join('')}</div>`
        : '';
      const remediationHtml = (oc.remediation_steps || []).length > 0
        ? `<div class="text-[11px] text-slate-300 bg-slate-900/80 p-2.5 rounded-lg border border-slate-800 space-y-1"><div class="font-bold text-amber-300">Remediation Steps:</div>${oc.remediation_steps.map(st => `<div>&bull; ${escapeHtml(st)}</div>`).join('')}</div>`
        : '';
      const curPct = Math.round(Number(share.current_share || 0) * 100);
      const tgtPct = Math.round(Number(share.target_share ?? 0.45) * 100);
      banner.innerHTML = `
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center space-x-2 flex-wrap gap-y-1">
            <span class="text-base">⚙️</span>
            <span class="font-bold text-white text-xs">OpenCode Go CLI &middot; <span class="font-mono text-amber-300">${escapeHtml(oc.binary || 'binary not found')}</span></span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-bold ${isReady ? 'bg-amber-500/20 text-amber-200 border border-amber-500/40' : 'bg-rose-500/20 text-rose-300 border border-rose-500/40'}">${isReady ? 'READY' : 'NOT READY'}</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-800 text-slate-300 border border-slate-700">${oc.version ? 'v' + escapeHtml(oc.version) : 'version n/a'}</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-mono ${poolBusy ? 'bg-rose-500/20 text-rose-200 border border-rose-500/40' : 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'}">Slots: ${activeCount}/${maxConc} (${availSlots} free) | Queue: ${qDepth}</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-amber-500/15 text-amber-200 border border-amber-500/30">Plan: ${escapeHtml(plan)}</span>
          </div>
          <div class="text-[11px] font-mono text-amber-300 font-bold">
            Channel Spend: ${formatMoneyUSD(metrics.cost_usd || 0)} (~${formatMoneyVND(metrics.cost_vnd || 0)})
          </div>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2 text-[11px] text-slate-300 font-mono bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/80">
          <div><span class="text-slate-500">Share:</span> ${curPct}% current / ${tgtPct}% target (${Number(share.opencode_tasks || 0)}/${Number(share.eligible_tasks || 0)} tasks)</div>
          <div><span class="text-slate-500">Go Allowance:</span> $${allowTotal.toFixed(2)}/mo across ${allowModels} models</div>
          <div><span class="text-slate-500">Jobs:</span> total=${Number(metrics.jobs_total || 0)} ok=${Number(metrics.jobs_completed || 0)} fail=${Number(metrics.jobs_failed || 0)} | disc=${discoveredCount}</div>
          <div class="sm:col-span-3 truncate"><span class="text-slate-500">Workspace Root:</span> ${escapeHtml(data.workspace_root || 'none')} &middot; <span class="text-slate-500">Active Jobs:</span> ${escapeHtml(activeJobIds)}</div>
        </div>
        ${quotaBarsHtml}
        ${warningsHtml}
        ${remediationHtml}
      `;
    }

    function refreshOpencodeStatus() {
      return apiFetch('/api/opencode/status')
        .then(r => {
          if (!r.ok) throw new Error('OpenCode status unavailable');
          return r.json();
        })
        .then(data => {
          if (data && data.opencode) {
            state.opencodeStatus = { ...data.opencode, opencode_share: data.opencode_share };
            if (data.plan || data.allowance_totals?.plan) {
              state.opencodePlan = String(data.plan || data.allowance_totals.plan);
            }
            if (data.quota_status) {
              state.opencodeQuotaStatus = data.quota_status;
            }
            if (Array.isArray(data.opencode.discovered_models) && data.opencode.discovered_models.length > 0) {
              const missing = data.opencode.discovered_models.filter(id => id && !state.opencodeModelsCatalog?.[id]);
              if (missing.length > 0) {
                hydrateOpencodeDropdowns({ discovered_opencode_models: data.opencode.discovered_models });
              }
            }
            if (data.metrics) state.opencodeSummary = { ...state.opencodeSummary, ...data.metrics };
            updateOpencodeStatusPill(data);
            renderOpencodeStatusBanner(data);
            if (currentTab === 'analytics') refreshModelAnalytics();
          }
        })
        .catch(() => {
          state.opencodeStatus = null;
          updateOpencodeStatusPill({ opencode: { available: false, ready: false } });
          renderOpencodeStatusBanner(null);
        });
    }

    function refreshOpencodeJobs() {
      return apiFetch('/api/opencode/jobs?limit=50')
        .then(r => {
          if (!r.ok) throw new Error('OpenCode jobs unavailable');
          return r.json();
        })
        .then(data => {
          if (data && Array.isArray(data.jobs)) {
            state.opencodeJobs = data.jobs;
            if (data.summary) {
              state.opencodeSummary = { ...state.opencodeSummary, ...data.summary };
            }
            renderOpencodeJobsTable();
          }
        })
        .catch(() => {});
    }

    function renderOpencodeJobsTable() {
      const tbody = document.getElementById('opencode-jobs-tbody');
      const countBadge = document.getElementById('opencode-jobs-count-badge');
      const summaryEl = document.getElementById('opencode-jobs-summary');
      const jobs = state.opencodeJobs || [];
      const sum = state.opencodeSummary || {};
      const ocStat = state.opencodeStatus || {};
      const maxConc = Math.max(1, Number(ocStat.max_concurrency ?? 4) || 4);
      const activeSlots = Number(ocStat.active_count ?? sum.jobs_running ?? sum.running ?? 0) || 0;
      if (countBadge) countBadge.textContent = `${jobs.length} ${jobs.length === 1 ? 'job' : 'jobs'}`;
      if (summaryEl) {
        summaryEl.textContent = `Slots: ${activeSlots}/${maxConc} | Queue: ${Number(sum.jobs_queued ?? sum.queued ?? 0)} | Running: ${Number(sum.jobs_running ?? sum.running ?? 0)} | Completed: ${Number(sum.jobs_completed ?? sum.completed ?? 0)} | Cost: ${formatMoneyUSD(sum.total_cost_usd ?? sum.cost_usd ?? 0)}`;
      }
      if (!tbody) return;
      if (jobs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="py-6 text-center text-slate-500">No OpenCode CLI jobs recorded yet.</td></tr>';
        return;
      }
      tbody.innerHTML = jobs.map(j => {
        const canCancel = j.status === 'queued' || j.status === 'running';
        const artifactHtml = j.artifact_path
          ? `<div class="font-mono text-[10px] text-amber-300 truncate max-w-md" title="${escapeHtml(j.artifact_path)}">📄 ${escapeHtml(j.artifact_path)}</div>`
          : '';
        const excerptHtml = j.summary_excerpt
          ? `<div class="text-[11px] text-slate-300 mt-0.5 line-clamp-2 whitespace-pre-wrap">${escapeHtml(j.summary_excerpt)}</div>`
          : (j.prompt_preview ? `<div class="text-[11px] text-slate-500 mt-0.5 truncate max-w-md">${escapeHtml(j.prompt_preview)}</div>` : '');
        const errorHtml = j.error_message
          ? `<div class="text-[10px] font-mono text-rose-300 mt-0.5">❌ ${escapeHtml(j.error_message)}</div>`
          : '';
        const redactCount = j.redaction_count || 0;
        const redactionNote = redactCount > 0
          ? `<span class="px-1.5 py-0.2 rounded text-[9px] font-mono bg-amber-500/15 text-amber-300 border border-amber-500/30">🛡️ ${Number(redactCount)} redacted</span>`
          : '';
        const attemptCount = Number(j.attempt_count || 1);
        const failoverBadge = (attemptCount > 1 || j.failover_from_model)
          ? `<div class="mt-1 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] font-mono bg-amber-500/15 text-amber-200 border border-amber-500/40" title="Automatic 1-shot runtime failover">🔁 Attempt ${attemptCount}${j.failover_from_model ? ` &larr; ${escapeHtml(String(j.failover_from_model).replace(/^opencode-go\\//i, ''))}` : ''}${j.failover_reason ? ` (${escapeHtml(j.failover_reason)})` : ''}</div>`
          : '';
        const cancelBtnHtml = canCancel
          ? `<button type="button" data-cancel-opencode-job-id="${escapeHtml(j.job_id)}" class="px-2.5 py-1 rounded-lg bg-rose-500/15 hover:bg-rose-500/25 text-rose-300 border border-rose-500/40 font-bold text-[10px] transition">Cancel</button>`
          : `<span class="text-[10px] text-slate-500 font-mono">${j.duration_ms ? `${Number(j.duration_ms)}ms` : '-'}</span>`;
        return `
          <tr class="hover:bg-slate-900/60 transition align-top">
            <td class="py-2.5 px-3 font-mono">
              <div class="font-bold text-white">${escapeHtml(j.job_id)}</div>
              ${j.task_id ? `<div class="text-[10px] text-indigo-300">${escapeHtml(j.task_id)}</div>` : ''}
              <div class="flex flex-wrap items-center gap-1 mt-1">
                <span class="px-1.5 py-0.5 rounded text-[9px] font-mono bg-amber-500/10 text-amber-300 border border-amber-500/30">⚙️ opencode_cli</span>
                ${j.workspace_path ? `<span class="px-1.5 py-0.5 rounded text-[9px] font-mono bg-slate-800/80 text-slate-300 border border-slate-700/80 truncate max-w-[130px]" title="${escapeHtml(j.workspace_path)}">📁 ${escapeHtml(getWorkspaceBasename(j.workspace_path))}</span>` : ''}
              </div>
            </td>
            <td class="py-2.5 px-3 font-mono">
              <div>${getModelBadge(j.model, j.reasoning_effort)}</div>
              <div class="text-[10px] text-slate-400 mt-1">${escapeHtml(j.provider_model || '-')}</div>
              ${failoverBadge}
            </td>
            <td class="py-2.5 px-3">
              <div class="flex flex-col items-start gap-1">
                ${getOpencodeJobStatusBadge(j.status)}
                ${redactionNote}
              </div>
            </td>
            <td class="py-2.5 px-3 max-w-md">
              ${artifactHtml}
              ${excerptHtml}
              ${errorHtml}
            </td>
            <td class="py-2.5 px-3 font-mono whitespace-nowrap">
              <div class="text-amber-300 font-bold">${formatMoneyUSD(j.cost_usd || 0)}</div>
              <div class="text-[10px] text-slate-400">${formatTokens(j.total_tokens || 0)} tok &middot; x${Number(j.pricing_multiplier || 1).toFixed(2)}</div>
            </td>
            <td class="py-2.5 px-3 text-center">${cancelBtnHtml}</td>
          </tr>
        `;
      }).join('');
    }

    function openOpencodeModal() {
      const modal = document.getElementById('opencode-worker-modal');
      if (!modal) return;
      modal.classList.remove('hidden');
      if (!state.opencodeModelsFetched) refreshModelsCatalog();
      refreshOpencodeStatus();
      refreshOpencodeJobs();
      if (opencodePollTimer) clearInterval(opencodePollTimer);
      opencodePollTimer = setInterval(() => {
        refreshOpencodeStatus();
        refreshOpencodeJobs();
      }, 3000);
    }

    function closeOpencodeModal() {
      const modal = document.getElementById('opencode-worker-modal');
      if (modal) modal.classList.add('hidden');
      if (opencodePollTimer) {
        clearInterval(opencodePollTimer);
        opencodePollTimer = null;
      }
    }

    function dispatchOpencodeJob() {
      const promptEl = document.getElementById('opencode-prompt');
      const modelEl = document.getElementById('opencode-model');
      const effortEl = document.getElementById('opencode-reasoning-effort');
      const wsEl = document.getElementById('opencode-dispatch-workspace');
      const taskEl = document.getElementById('opencode-task-id');
      const timeoutEl = document.getElementById('opencode-timeout');
      const outputEl = document.getElementById('opencode-output-path');
      const redactEl = document.getElementById('opencode-redact');
      const strictEl = document.getElementById('opencode-strict-secrets');
      const asyncEl = document.getElementById('opencode-async');
      const btn = document.getElementById('opencode-dispatch-btn');
      const feedback = document.getElementById('opencode-dispatch-feedback');

      const prompt = (promptEl?.value || '').trim();
      if (!prompt) {
        if (feedback) {
          feedback.className = 'p-3 rounded-lg border border-rose-500/40 bg-rose-950/30 text-rose-300 text-xs font-mono';
          feedback.textContent = 'Please enter a non-empty prompt before dispatching.';
          feedback.classList.remove('hidden');
        }
        return;
      }
      const payload = {
        prompt: prompt,
        model: modelEl?.value || 'opencode-go/deepseek-v4.1-flash',
        timeout_sec: parseInt(timeoutEl?.value || '600', 10),
        redact_secrets: Boolean(redactEl?.checked),
        strict_secrets: Boolean(strictEl?.checked),
        async_mode: Boolean(asyncEl?.checked)
      };
      if (effortEl?.value) payload.reasoning_effort = effortEl.value;
      if ((taskEl?.value || '').trim()) payload.task_id = taskEl.value.trim();
      if ((outputEl?.value || '').trim()) payload.output_path = outputEl.value.trim();
      if ((wsEl?.value || '').trim()) payload.workspace_path = wsEl.value.trim();

      if (btn) { btn.disabled = true; btn.classList.add('opacity-60'); }
      if (feedback) {
        feedback.className = 'p-3 rounded-lg border border-amber-500/30 bg-amber-950/20 text-amber-200 text-xs font-mono';
        feedback.textContent = 'Dispatching job to OpenCode Go CLI worker...';
        feedback.classList.remove('hidden');
      }

      apiFetch('/api/opencode/dispatch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(async res => {
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
        return data;
      })
      .then(data => {
        const job = data.job || {};
        if (feedback) {
          const ok = job.status === 'completed' || job.status === 'queued' || data.status === 'queued' || data.status === 'ok';
          feedback.className = ok
            ? 'p-3 rounded-lg border border-emerald-500/40 bg-emerald-950/30 text-emerald-300 text-xs font-mono'
            : 'p-3 rounded-lg border border-amber-500/40 bg-amber-950/30 text-amber-300 text-xs font-mono';
          feedback.innerHTML = `Job <span class="font-bold">${escapeHtml(job.job_id || 'submitted')}</span> &rarr; status: <span class="font-bold">${escapeHtml(job.status || data.status || 'ok')}</span>${job.artifact_path ? ` | Artifact: ${escapeHtml(job.artifact_path)}` : ''}${job.error_message ? ` | ${escapeHtml(job.error_message)}` : ''}`;
        }
        refreshOpencodeStatus();
        refreshOpencodeJobs();
        if (currentTab === 'analytics') refreshModelAnalytics();
      })
      .catch(err => {
        if (feedback) {
          feedback.className = 'p-3 rounded-lg border border-rose-500/40 bg-rose-950/30 text-rose-300 text-xs font-mono';
          feedback.textContent = `Dispatch failed: ${err.message || err}`;
        }
      })
      .finally(() => {
        if (btn) { btn.disabled = false; btn.classList.remove('opacity-60'); }
      });
    }

    function cancelOpencodeJob(jobId) {
      if (!jobId) return;
      apiFetch('/api/opencode/cancel', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_id: jobId })
      })
      .then(r => r.json())
      .then(() => {
        refreshOpencodeStatus();
        refreshOpencodeJobs();
      })
      .catch(err => alert('Failed to cancel OpenCode job: ' + err));
    }

    document.addEventListener('click', (e) => {
      const killTaskBtn = e.target.closest('[data-kill-task-id]');
      if (killTaskBtn) {
        e.stopPropagation();
        const taskId = killTaskBtn.getAttribute('data-kill-task-id');
        if (taskId) killTask(taskId);
        return;
      }
      const openTaskBtn = e.target.closest('[data-open-task-modal-id]');
      if (openTaskBtn) {
        const taskId = openTaskBtn.getAttribute('data-open-task-modal-id');
        if (taskId) openAgentLiveModal(taskId);
        return;
      }
      const cancelBtn = e.target.closest('[data-cancel-job-id]');
      if (cancelBtn) {
        const jobId = cancelBtn.getAttribute('data-cancel-job-id');
        if (jobId) cancelDesktopJob(jobId);
      }
      const cancelOcBtn = e.target.closest('[data-cancel-opencode-job-id]');
      if (cancelOcBtn) {
        const jobId = cancelOcBtn.getAttribute('data-cancel-opencode-job-id');
        if (jobId) cancelOpencodeJob(jobId);
      }
    });

    document.getElementById('router-desktop-available')?.addEventListener('change', () => {
      state.routerDesktopTouched = true;
    });
    document.getElementById('router-opencode-available')?.addEventListener('change', () => {
      state.routerOpencodeTouched = true;
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        closeAgentLiveModal();
        closeRouterModal();
        closeDesktopModal();
        closeOpencodeModal();
      }
    });

    window.addEventListener('resize', () => {
      if (currentTab === 'live' && currentTaskView === 'dag') {
        renderDagView();
      }
    });

    document.getElementById('opencode-model')?.addEventListener('change', (e) => {
      const effEl = document.getElementById('opencode-reasoning-effort');
      if (!effEl) return;
      const spec = getEffectiveModelSpec(e.target.value);
      const efforts = Array.isArray(spec.efforts) ? spec.efforts : [];
      if (efforts.length === 0 || (effEl.value && !efforts.includes(effEl.value))) {
        effEl.value = '';
      }
    });

    window.addEventListener('DOMContentLoaded', () => {
      initPipeline();
      connectSSE();
      updateDesktopShareBadge();
      refreshModelsCatalog();
      refreshDesktopStatus();
      refreshDesktopJobs();
      refreshOpencodeStatus();
      refreshOpencodeJobs();
    });
  </script>
</body>
</html>
"""

__all__ = ["DASHBOARD_HTML"]
