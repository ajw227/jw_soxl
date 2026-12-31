#!/usr/bin/env python3
"""
Generate quantum_dashboard.html: Interactive SOXL Quant Dashboard with Custom Period Selector
"""
import json
from pathlib import Path
import pandas as pd

def main():
    csv_path = Path("data/SOXL_1d.csv")
    df = pd.read_csv(csv_path)
    df["date"] = df["datetime"].astype(str).str[:10]
    df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
    df = df.dropna(subset=["Close"]).drop_duplicates(subset=["date"], keep="last")
    df = df.sort_values("date").reset_index(drop=True)

    t_csv_path = Path("data/TQQQ_1d.csv")
    df_t = pd.read_csv(t_csv_path)
    df_t["date"] = df_t["datetime"].astype(str).str[:10]
    df_t["tClose"] = pd.to_numeric(df_t["Close"], errors="coerce")
    df_t = df_t.dropna(subset=["tClose"]).drop_duplicates(subset=["date"], keep="last")[["date", "tClose"]]

    df = pd.merge(df, df_t, on="date", how="inner").sort_values("date").reset_index(drop=True)
    df["SMA200"] = df["Close"].rolling(200).mean().fillna(df["Close"])
    df["SMA50"] = df["Close"].rolling(50).mean().fillna(df["Close"])
    df["STD50"] = df["Close"].rolling(50).std().fillna(df["Close"] * 0.1)
    df["Z50"] = ((df["Close"] - df["SMA50"]) / df["STD50"]).fillna(0.0)
    df["Disparity200"] = (df["Close"] / df["SMA200"]).fillna(1.0)
    df["tSMA200"] = df["tClose"].rolling(200).mean().fillna(df["tClose"])
    df["tSMA50"] = df["tClose"].rolling(50).mean().fillna(df["tClose"])
    df["tDisparity200"] = (df["tClose"] / df["tSMA200"]).fillna(1.0)

    # Extract all historical bars
    bars = []
    for _, r in df.iterrows():
        bars.append([
            r["date"],
            round(float(r["Close"]), 4),
            round(float(r["SMA200"]), 4),
            round(float(r["SMA50"]), 4),
            round(float(r["Z50"]), 4),
            round(float(r["Disparity200"]), 4),
            round(float(r["tClose"]), 4),
            round(float(r["tSMA200"]), 4),
            round(float(r["tSMA50"]), 4),
            round(float(r["tDisparity200"]), 4),
        ])

    json_bars = json.dumps(bars)

    html_content = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>JW 퀀트 백테스트 대시보드</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Jua&family=Pretendard:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
  <script>
    tailwind.config = {{
      theme: {{
        extend: {{
          fontFamily: {{
            sans: ["Pretendard", "system-ui", "-apple-system", "sans-serif"],
            cute: ["Jua", "Pretendard", "sans-serif"],
            mono: ["JetBrains Mono", "monospace"]
          }}
        }}
      }}
    }}
  </script>
  <style>
    body {{
      background-color: #fff9f5;
      background-image:
        radial-gradient(circle at 12% 10%, rgba(255, 182, 193, 0.28), transparent 36%),
        radial-gradient(circle at 88% 8%, rgba(125, 211, 252, 0.25), transparent 38%),
        radial-gradient(circle at 50% 90%, rgba(253, 230, 138, 0.25), transparent 42%);
      color: #4a3728;
    }}
    ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
    ::-webkit-scrollbar-track {{ background: #fff5f7; }}
    ::-webkit-scrollbar-thumb {{ background: #fbcfe8; border-radius: 999px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: #f472b6; }}
    .glass-panel {{
      background: rgba(255, 255, 255, 0.92);
      backdrop-filter: blur(10px);
      border: 2px solid #fce7f3;
      box-shadow: 0 10px 26px -10px rgba(244, 114, 182, 0.16);
    }}
    .btn-preset {{
      background: #fffdfb;
      border: 2px solid #fce7f3;
      color: #6b5344;
      font-weight: 600;
      transition: all 0.15s ease;
    }}
    .btn-preset:hover {{ background: #fdf2f8; border-color: #f9a8d4; color: #4a3728; }}
    .btn-preset.active {{ background: #f472b6; border-color: #f472b6; color: #fff; font-weight: 700; }}
    .tab-btn.active {{ border-bottom: 3px solid #f472b6; color: #be185d; font-weight: 700; }}
  </style>
</head>
<body class="font-sans antialiased min-h-screen pb-20 selection:bg-pink-200 selection:text-[#4a3728]">

  <!-- Header -->
  <header class="border-b-2 border-pink-100 bg-white/85 sticky top-0 z-50 backdrop-blur-md">
    <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-2">
      <div class="flex items-center gap-2.5 sm:gap-3 min-w-0">
        <div class="w-9 h-9 sm:w-10 sm:h-10 rounded-2xl bg-pink-100 border-2 border-pink-200 flex items-center justify-center shadow-sm shrink-0">
          <svg class="w-6 h-6 sm:w-7 sm:h-7" viewBox="0 0 40 40" fill="none">
            <circle cx="12" cy="11" r="5" fill="#FFFFFF" stroke="#4A3728" stroke-width="2"/>
            <circle cx="28" cy="11" r="5" fill="#FFFFFF" stroke="#4A3728" stroke-width="2"/>
            <ellipse cx="20" cy="23" rx="13" ry="11" fill="#FFFFFF" stroke="#4A3728" stroke-width="2"/>
            <circle cx="15.5" cy="21" r="1.6" fill="#4A3728"/>
            <circle cx="24.5" cy="21" r="1.6" fill="#4A3728"/>
            <ellipse cx="12.5" cy="24" rx="2.5" ry="1.4" fill="#FF9EBB" opacity="0.8"/>
            <ellipse cx="27.5" cy="24" rx="2.5" ry="1.4" fill="#FF9EBB" opacity="0.8"/>
            <path d="M18 24.5 Q20 26.5 22 24.5" stroke="#4A3728" stroke-width="1.6" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <div class="min-w-0">
          <div class="flex items-center gap-2">
            <h1 class="text-base sm:text-xl font-cute text-[#4a3728] truncate">JW 퀀트 백테스트</h1>
            <span class="hidden sm:inline-block text-[10px] font-bold px-2.5 py-0.5 rounded-full bg-sky-100 text-sky-700 border border-sky-200 shrink-0">Dual Quant V4</span>
          </div>
          <p class="hidden sm:block text-[11px] text-amber-800/70 truncate">TQQQ 장기 코어·파킹 + SOXL 단기 16/28분할 그리드 &amp; 5일선 리버스 백테스트</p>
        </div>
      </div>
      <div class="flex items-center gap-2 text-xs shrink-0">
        <a href="orders.html" class="flex items-center gap-1.5 bg-sky-100 hover:bg-sky-200 text-sky-800 font-bold px-2.5 sm:px-3.5 py-1.5 sm:py-2 rounded-2xl border-2 border-sky-200 transition">
          <span>📋</span>
          <span class="sm:hidden">주문표</span>
          <span class="hidden sm:inline">실전 주문표</span>
        </a>
        <div class="hidden sm:flex items-center gap-2 bg-amber-50 border-2 border-amber-200 px-3 py-1.5 rounded-2xl text-amber-900 font-semibold">
          <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          <span>자산: <strong>SOXL + TQQQ</strong></span>
        </div>
      </div>
    </div>
  </header>

  <main class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 pt-4 sm:pt-6 space-y-4 sm:space-y-6">

    <!-- Control Bar: Period Selection & Capital -->
    <div class="glass-panel rounded-3xl p-4 sm:p-5 space-y-3.5 sm:space-y-4">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-3.5 sm:gap-4">
        
        <!-- Preset Buttons -->
        <div class="flex flex-wrap items-center gap-1.5 sm:gap-2">
          <span class="w-full sm:w-auto text-[11px] sm:text-xs font-bold text-[#6b5344] mr-1">⚡ 빠른 기간:</span>
          <button type="button" id="btnPresetJW" class="btn-preset active px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="applyJwPreset(this)">JW</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2026-01-02', 'latest', this)">2026 (YTD)</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2025-01-01', '2025-12-31', this)">2025</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2025-01-01', 'latest', this)">최근 2년</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2024-01-01', '2024-12-31', this)">2024</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2022-01-01', '2022-12-31', this)">2022 폭락</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2020-01-01', 'latest', this)">최근 7년</button>
          <button class="btn-preset px-2.5 sm:px-3 py-1.5 rounded-xl text-[11px] sm:text-xs" onclick="setPreset('2010-03-11', 'latest', this)">16년 전체</button>
        </div>

        <!-- Custom Date Range & Capital Inputs -->
        <div class="flex flex-col sm:flex-row sm:flex-wrap sm:items-center gap-2.5 sm:gap-3">
          <div class="flex items-center justify-between sm:justify-start gap-1.5 sm:gap-2 bg-[#fffdfb] border-2 border-pink-100 rounded-2xl px-3 py-2 sm:py-1.5 w-full sm:w-auto">
            <span class="text-[11px] sm:text-xs text-[#6b5344] font-bold shrink-0">기간:</span>
            <input type="date" id="inStartDate" value="2026-01-02" onchange="applyFilters()" class="bg-transparent text-[11px] sm:text-xs text-[#4a3728] font-mono font-bold focus:outline-none min-w-0">
            <span class="text-pink-400 text-xs font-bold">~</span>
            <input type="date" id="inEndDate" value="2026-12-14" onchange="applyFilters()" class="bg-transparent text-[11px] sm:text-xs text-[#4a3728] font-mono font-bold focus:outline-none min-w-0">
          </div>

          <div class="flex items-center gap-2 w-full sm:w-auto">
            <div class="flex items-center gap-2 bg-[#fffdfb] border-2 border-pink-100 rounded-2xl px-3 py-2 sm:py-1.5 flex-1 sm:flex-initial">
              <span class="text-[11px] sm:text-xs text-[#6b5344] font-bold shrink-0">원금:</span>
              <span class="text-xs text-pink-400 font-bold">$</span>
              <input type="number" inputmode="numeric" id="inCapital" value="10000" step="1000" onchange="applyFilters()" class="w-full sm:w-20 bg-transparent text-xs text-[#4a3728] font-mono font-bold focus:outline-none">
            </div>

            <div class="flex items-center gap-1.5 bg-[#fffdfb] border-2 border-pink-100 rounded-2xl px-3 py-2 sm:py-1.5 shrink-0" title="매수·매도 편도 거래 수수료 (%)">
              <span class="text-[11px] sm:text-xs text-[#6b5344] font-bold shrink-0">수수료:</span>
              <input type="number" inputmode="decimal" id="inFeePct" value="0.05" min="0" max="2" step="0.01" onchange="applyFilters()" class="w-12 bg-transparent text-xs text-[#4a3728] font-mono font-bold text-right focus:outline-none">
              <span class="text-xs text-pink-400 font-bold">%</span>
            </div>

            <button onclick="applyFilters()" class="px-4 py-2 rounded-2xl bg-pink-400 hover:bg-pink-500 text-white text-xs font-bold shadow-sm transition shrink-0 cursor-pointer">
              🚀 실행
            </button>
          </div>
        </div>

      </div>
    </div>

    <!-- Summary KPI Cards -->
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
      <div class="glass-panel rounded-2xl p-4 bg-pink-50/70">
        <p class="text-[11px] text-pink-700 font-bold">최종 자산</p>
        <h3 id="kpiFinalEquity" class="text-lg sm:text-xl font-extrabold font-mono text-[#4a3728] mt-1">$0</h3>
        <p id="kpiNetProfit" class="text-[11px] font-mono mt-1 text-amber-800/70">순익 $0</p>
      </div>

      <div class="glass-panel rounded-2xl p-4 bg-emerald-50/70">
        <div class="flex items-center justify-between gap-1">
          <p class="text-[11px] text-emerald-800 font-bold">전략 수익률</p>
          <span id="kpiCagr" class="text-[10px] font-mono font-bold text-emerald-700 bg-emerald-100/80 px-1.5 py-0.5 rounded-full">CAGR 0.0%</span>
        </div>
        <h3 id="kpiTotalReturn" class="text-lg sm:text-xl font-extrabold font-mono text-emerald-700 mt-1">+0.0%</h3>
        <p id="kpiSoxlBnh" class="text-[10px] sm:text-[11px] font-mono mt-1 text-amber-800/75 truncate">SOXL +0% · TQQQ +0%</p>
      </div>

      <div class="glass-panel rounded-2xl p-4 bg-rose-50/70">
        <p class="text-[11px] text-rose-700 font-bold">최대 낙폭 (MDD)</p>
        <h3 id="kpiMDD" class="text-lg sm:text-xl font-extrabold font-mono text-rose-600 mt-1">-0.0%</h3>
        <p id="kpiSoxlMdd" class="text-[10px] sm:text-[11px] font-mono mt-1 text-amber-800/75 truncate">SOXL -0% · TQQQ -0%</p>
      </div>

      <div class="glass-panel rounded-2xl p-4 bg-sky-50/70">
        <p class="text-[11px] text-sky-800 font-bold">총 실현 순익</p>
        <h3 id="kpiRealizedPnL" class="text-lg sm:text-xl font-extrabold font-mono text-sky-700 mt-1">+$0</h3>
        <p id="kpiSellTradesCount" class="text-[11px] font-mono mt-1 text-amber-800/70">매도 0건</p>
      </div>

      <div class="glass-panel rounded-2xl p-4 bg-amber-50/70">
        <p class="text-[11px] text-amber-800 font-bold">승률 & 손익비</p>
        <h3 id="kpiWinRate" class="text-lg sm:text-xl font-extrabold font-mono text-amber-700 mt-1">0.0%</h3>
        <p id="kpiPayoff" class="text-[11px] font-mono mt-1 text-amber-800/70">손익비: 0.0x</p>
      </div>

      <div class="glass-panel rounded-2xl p-4 bg-purple-50/70">
        <p class="text-[11px] text-purple-800 font-bold">완료 사이클 / 매매</p>
        <h3 id="kpiCycles" class="text-lg sm:text-xl font-extrabold font-mono text-purple-700 mt-1">0회</h3>
        <p id="kpiTotalTrades" class="text-[11px] font-mono mt-1 text-amber-800/70">총 0회 체결</p>
      </div>
    </div>

    <!-- Charts Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-5">
      <!-- Main Equity Chart -->
      <div class="lg:col-span-2 glass-panel rounded-3xl p-4 sm:p-5 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="text-xs sm:text-sm font-bold text-[#4a3728] flex items-center gap-2">
              <span>📈 자산 성장 곡선 (Equity Curve)</span>
              <span class="hidden sm:inline text-[10px] text-amber-800/70 font-normal">전략 vs TQQQ vs SOXL</span>
            </h2>
          </div>
          <div class="flex flex-wrap items-center gap-2.5 text-[11px] font-mono font-semibold text-[#4a3728]">
            <span class="flex items-center gap-1"><span class="w-3 h-0.5 bg-pink-500 rounded"></span> JW 퀀트</span>
            <span class="flex items-center gap-1"><span class="w-3 h-0.5 bg-sky-500 rounded"></span> TQQQ</span>
            <span class="flex items-center gap-1"><span class="w-3 h-0.5 bg-amber-400 rounded"></span> SOXL</span>
            <button id="btnScaleToggle" type="button" onclick="toggleEquityScale()" class="px-2 py-0.5 rounded-lg bg-pink-50 hover:bg-pink-100 text-pink-700 border border-pink-200 text-[10px] font-bold cursor-pointer">선형 스케일</button>
          </div>
        </div>
        <div class="h-56 sm:h-72 w-full">
          <canvas id="chartEquity"></canvas>
        </div>
      </div>

      <!-- Asset Allocation Breakdown Chart -->
      <div class="glass-panel rounded-3xl p-4 sm:p-5 space-y-3">
        <div class="flex items-center justify-between">
          <h2 class="text-xs sm:text-sm font-bold text-[#4a3728]">💼 포트폴리오 자산 구성 (%)</h2>
          <span class="text-[10px] text-amber-800/70 font-semibold">현금 vs 앵커 vs 그리드</span>
        </div>
        <div class="h-56 sm:h-72 w-full">
          <canvas id="chartAllocation"></canvas>
        </div>
      </div>
    </div>

    <!-- Next Day Reservation Orders -->
    <div class="glass-panel rounded-3xl p-4 sm:p-5 space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2 border-b-2 border-pink-100 pb-2.5">
        <div class="flex items-center gap-2 flex-wrap">
          <h2 class="text-base sm:text-lg font-cute text-[#4a3728]">📋 다음 거래일 예약 주문표</h2>
          <span id="nextOrderRegimeBadge" class="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-200">-</span>
        </div>
        <span id="nextOrderMeta" class="text-[11px] font-mono text-amber-800/75">-</span>
      </div>
      <div id="nextOrdersContainer" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 text-xs"></div>
    </div>

    <!-- Details Section with Tabs -->
    <div class="glass-panel rounded-3xl p-4 sm:p-5 space-y-4">
      <div class="sticky top-16 z-30 bg-white/95 backdrop-blur-md pb-3 pt-1 border-b-2 border-pink-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <!-- Tabs -->
        <div class="flex items-center gap-4 sm:gap-6 text-xs sm:text-sm overflow-x-auto whitespace-nowrap pb-1 sm:pb-0">
          <button id="tabBtn1" class="tab-btn active pb-2 font-bold transition" onclick="switchTab(1)">
            💰 매도 실현 손익 장부 (<span id="countSellTrades">0</span>건)
          </button>
          <button id="tabBtn2" class="tab-btn pb-2 font-semibold text-[#6b5344] hover:text-pink-600 transition" onclick="switchTab(2)">
            📜 전체 체결 내역 (<span id="countAllTrades">0</span>건)
          </button>
          <button id="tabBtn3" class="tab-btn pb-2 font-semibold text-[#6b5344] hover:text-pink-600 transition" onclick="switchTab(3)">
            📅 일별 계좌 장부 (<span id="countDailyRows">0</span>일)
          </button>
          <button id="tabBtn4" class="tab-btn pb-2 font-semibold text-[#6b5344] hover:text-pink-600 transition" onclick="switchTab(4)">
            🗓️ 월별 성과 요약
          </button>
        </div>

        <!-- Filter & Export CSV -->
        <div class="flex flex-wrap items-center gap-2 self-end sm:self-auto">
          <select id="inTableAssetFilter" onchange="renderTables()" class="px-2.5 py-1.5 rounded-xl bg-[#fffdfb] border border-pink-200 text-xs font-bold text-[#4a3728] focus:outline-none">
            <option value="ALL">전체 포지션</option>
            <option value="GRID">GRID만</option>
            <option value="TQQQ">TQQQ만</option>
            <option value="SOXL코어">SOXL코어만</option>
          </select>
          <button id="btnSortToggle" type="button" onclick="toggleSortOrder()" class="px-2.5 py-1.5 rounded-xl bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-200 text-xs font-bold shadow-sm cursor-pointer">
            🔽 최신순
          </button>
          <button onclick="exportCurrentTableCsv()" class="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-sky-50 hover:bg-sky-100 text-sky-800 border border-sky-200 text-xs font-bold shadow-sm cursor-pointer">
            <span>📥</span> <span>CSV</span>
          </button>
        </div>
      </div>

      <!-- Tab Content 1: Sell Realized PnL Table -->
      <div id="tabContent1" class="tab-content overflow-x-auto max-h-[70vh] overflow-y-auto rounded-2xl border-2 border-pink-100 bg-white/80">
        <table class="w-full text-left text-xs font-mono">
          <thead class="sticky top-0 z-20 bg-pink-50/95 backdrop-blur-md text-[#6b5344] border-b-2 border-pink-100">
            <tr>
              <th class="py-2.5 px-3">#</th>
              <th class="py-2.5 px-3">체결일자</th>
              <th class="py-2.5 px-3">포지션</th>
              <th class="py-2.5 px-3 text-right">수량</th>
              <th class="py-2.5 px-3 text-right">매수평단</th>
              <th class="py-2.5 px-3 text-right">매도단가</th>
              <th class="py-2.5 px-3 text-right font-bold">실현 손익 ($)</th>
              <th class="py-2.5 px-3 text-right font-bold">수익률 (%)</th>
              <th class="py-2.5 px-3 text-right">누적 실현순익</th>
              <th class="py-2.5 px-3">매매 사유</th>
            </tr>
          </thead>
          <tbody id="tbodySellTrades" class="divide-y divide-pink-100/80 text-[#4a3728]">
          </tbody>
        </table>
      </div>

      <!-- Tab Content 2: All Trades Table -->
      <div id="tabContent2" class="tab-content hidden overflow-x-auto max-h-[70vh] overflow-y-auto rounded-2xl border-2 border-pink-100 bg-white/80">
        <table class="w-full text-left text-xs font-mono">
          <thead class="sticky top-0 z-20 bg-pink-50/95 backdrop-blur-md text-[#6b5344] border-b-2 border-pink-100">
            <tr>
              <th class="py-2.5 px-3">#</th>
              <th class="py-2.5 px-3">체결일자</th>
              <th class="py-2.5 px-3">포지션</th>
              <th class="py-2.5 px-3">구분</th>
              <th class="py-2.5 px-3 text-right">수량</th>
              <th class="py-2.5 px-3 text-right">체결단가</th>
              <th class="py-2.5 px-3 text-right">거래금액</th>
              <th class="py-2.5 px-3">체결 사유</th>
            </tr>
          </thead>
          <tbody id="tbodyAllTrades" class="divide-y divide-pink-100/80 text-[#4a3728]">
          </tbody>
        </table>
      </div>

      <!-- Tab Content 3: Daily Ledger Table -->
      <div id="tabContent3" class="tab-content hidden overflow-x-auto max-h-[70vh] overflow-y-auto rounded-2xl border-2 border-pink-100 bg-white/80">
        <table class="w-full text-left text-xs font-mono">
          <thead class="sticky top-0 z-20 bg-pink-50/95 backdrop-blur-md text-[#6b5344] border-b-2 border-pink-100">
            <tr>
              <th class="py-2.5 px-3">일자</th>
              <th class="py-2.5 px-3 text-right">SOXL 종가</th>
              <th class="py-2.5 px-3 text-right">TQQQ 코어</th>
              <th class="py-2.5 px-3 text-right">그리드</th>
              <th class="py-2.5 px-3 text-right">총 수량</th>
              <th class="py-2.5 px-3 text-right">통합 평단가</th>
              <th class="py-2.5 px-3 text-right">평단 대비</th>
              <th class="py-2.5 px-3 text-right">현금 잔고</th>
              <th class="py-2.5 px-3 text-right">현금비중 / 방어</th>
              <th class="py-2.5 px-3 text-right font-bold">계좌 총 평가액</th>
              <th class="py-2.5 px-3 text-right">MDD</th>
            </tr>
          </thead>
          <tbody id="tbodyDaily" class="divide-y divide-pink-100/80 text-[#4a3728]">
          </tbody>
        </table>
      </div>

      <!-- Tab Content 4: Monthly Matrix -->
      <div id="tabContent4" class="tab-content hidden overflow-x-auto max-h-[70vh] overflow-y-auto rounded-2xl border-2 border-pink-100 bg-white/80">
        <table class="w-full text-left text-xs font-mono">
          <thead class="sticky top-0 z-20 bg-pink-50/95 backdrop-blur-md text-[#6b5344] border-b-2 border-pink-100">
            <tr>
              <th class="py-2.5 px-3">연월</th>
              <th class="py-2.5 px-3 text-right">SOXL 종가</th>
              <th class="py-2.5 px-3 text-right">SOXL 월간</th>
              <th class="py-2.5 px-3 text-right font-bold">월말 평가액</th>
              <th class="py-2.5 px-3 text-right font-bold">월간 수익률</th>
              <th class="py-2.5 px-3 text-right">누적 수익률</th>
              <th class="py-2.5 px-3 text-right">월말 현금</th>
              <th class="py-2.5 px-3 text-right">월말 보유량</th>
            </tr>
          </thead>
          <tbody id="tbodyMonthly" class="divide-y divide-pink-100/80 text-[#4a3728]">
          </tbody>
        </table>
      </div>

      <!-- Tab Content 5: Real Journal CSV Viewer -->
      <div id="tabContent5" class="tab-content hidden space-y-3">
        <div id="journalDropZone" class="rounded-2xl border-2 border-emerald-200 bg-emerald-50/50 p-3.5 sm:p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 transition">
          <div class="space-y-0.5">
            <div class="text-xs font-extrabold text-emerald-900">📓 실전 매매일지 (메리츠 Open API 연동)</div>
            <div id="journalMeta" class="text-[11px] text-emerald-800/75"><code>journal.csv</code>를 자동으로 불러옵니다.</div>
          </div>
          <div class="flex items-center gap-2 shrink-0">
            <button type="button" onclick="loadDeployedJournal(true)" class="px-3 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold cursor-pointer shadow-sm transition">🔄 새로고침</button>
            <label class="px-2.5 py-1.5 rounded-xl bg-white hover:bg-emerald-100 text-emerald-800 border border-emerald-200 text-xs font-bold cursor-pointer">
              📂 파일 선택
              <input id="inJournalFile" type="file" accept=".csv,text/csv" class="hidden" onchange="handleJournalFile(event)">
            </label>
          </div>
        </div>
        <div id="journalSummary" class="hidden grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs font-mono"></div>
        <div class="overflow-x-auto max-h-[60vh] overflow-y-auto rounded-2xl border-2 border-pink-100 bg-white/80">
          <table class="w-full text-left text-xs font-mono">
            <thead class="sticky top-0 z-20 bg-emerald-50/95 backdrop-blur-md text-emerald-900 border-b-2 border-emerald-100">
              <tr>
                <th class="py-2.5 px-3">일자</th>
                <th class="py-2.5 px-3 text-right">SOXL (주)</th>
                <th class="py-2.5 px-3 text-right">SOXL 평단</th>
                <th class="py-2.5 px-3 text-right">SOXL 현재</th>
                <th class="py-2.5 px-3 text-right">TQQQ (주)</th>
                <th class="py-2.5 px-3 text-right">TQQQ 평단</th>
                <th class="py-2.5 px-3 text-right">TQQQ 현재</th>
                <th class="py-2.5 px-3 text-right">USD 잔고</th>
                <th class="py-2.5 px-3 text-right font-bold">총평가 ($)</th>
                <th class="py-2.5 px-3">당일 체결내역</th>
              </tr>
            </thead>
            <tbody id="tbodyJournal" class="divide-y divide-pink-100/80 text-[#4a3728]">
              <tr><td colspan="10" class="py-8 text-center text-amber-800/60">위 버튼으로 <code>journal.csv</code> 파일을 불러오면 여기에 표시됩니다.</td></tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>

  </main>

  <script>
    // -------------------------------------------------------------
    // Raw Historical Bars [date, close, sma200, sma50]
    // -------------------------------------------------------------
    const ALL_BARS = {json_bars};

    // State
    let currentTrades = [];
    let currentDaily = [];
    let currentSubBars = [];
    let currentCapital = 10000.0;
    let currentActiveTab = 1;
    let equityLogScale = false;
    let sortNewestFirst = true;
    let chartEquityInstance = null;
    let chartAllocInstance = null;

    // Initialize (default to JW real-account preset, fallback to 2026 YTD)
    window.addEventListener("DOMContentLoaded", async () => {{
      const latestDate = ALL_BARS[ALL_BARS.length - 1][0];
      document.getElementById("inEndDate").value = latestDate;
      document.getElementById("inEndDate").max = latestDate;
      const jwBtn = document.getElementById("btnPresetJW");
      await applyJwPreset(jwBtn);
      if (!currentJournalRows.length) {{
        jwModeActive = false;
        applyFilters();
      }}
    }});

    function setPreset(start, end, btn) {{
      jwModeActive = false;
      document.querySelectorAll(".btn-preset").forEach(b => b.classList.remove("active"));
      if (btn) btn.classList.add("active");

      const latestDate = ALL_BARS[ALL_BARS.length - 1][0];
      document.getElementById("inStartDate").value = start;
      document.getElementById("inEndDate").value = (end === "latest") ? latestDate : end;
      applyFilters();
    }}

    const DEFAULT_TABLE_LIMIT = 200;
    const TABLE_STEP = 300;
    const tableLimits = {{ 1: DEFAULT_TABLE_LIMIT, 2: DEFAULT_TABLE_LIMIT, 3: DEFAULT_TABLE_LIMIT }};

    function switchTab(idx) {{
      currentActiveTab = idx;
      for (let i = 1; i <= 4; i++) {{
        document.getElementById(`tabBtn${{i}}`).classList.remove("active");
        document.getElementById(`tabBtn${{i}}`).classList.add("text-[#6b5344]");
        document.getElementById(`tabContent${{i}}`).classList.add("hidden");
      }}
      document.getElementById(`tabBtn${{idx}}`).classList.add("active");
      document.getElementById(`tabBtn${{idx}}`).classList.remove("text-[#6b5344]");
      document.getElementById(`tabContent${{idx}}`).classList.remove("hidden");
      renderActiveTable();
    }}

    let journalLoadedOnce = false;
    let currentJournalRows = [];
    let jwModeActive = false;

    async function applyJwPreset(btn) {{
      document.querySelectorAll(".btn-preset").forEach(b => b.classList.remove("active"));
      if (btn) btn.classList.add("active");
      jwModeActive = true;
      await loadDeployedJournal(true);
      if (!currentJournalRows.length) return;

      const latestBar = ALL_BARS[ALL_BARS.length - 1][0];
      const earliestBar = ALL_BARS[0][0];
      const jStart = currentJournalRows[0]["일자"];
      const jEnd = currentJournalRows[currentJournalRows.length - 1]["일자"];
      const jCap = Math.round(parseFloat(currentJournalRows[0]["총평가($)"]) || 10000);

      let effStart = jStart > latestBar ? latestBar : (jStart < earliestBar ? earliestBar : jStart);
      let effEnd = jEnd > latestBar ? latestBar : jEnd;
      if (effStart > effEnd) effStart = effEnd;

      document.getElementById("inStartDate").value = effStart;
      document.getElementById("inEndDate").value = effEnd;
      document.getElementById("inCapital").value = jCap;
      applyFilters();
    }}

    async function loadDeployedJournal(force) {{
      if (journalLoadedOnce && !force) return;
      const meta = document.getElementById("journalMeta");
      try {{
        const res = await fetch(`journal.csv?t=${{Date.now()}}`, {{ cache: "no-store" }});
        if (!res.ok) throw new Error("HTTP " + res.status);
        const text = await res.text();
        journalLoadedOnce = true;
        renderJournalCsv(text);
        if (meta) meta.textContent = "배포된 journal.csv 자동 로드 완료";
      }} catch (e) {{
        try {{
          const cached = localStorage.getItem("JW_JOURNAL_CSV_CACHE");
          if (cached) {{
            renderJournalCsv(cached);
            if (meta) meta.textContent = "로컬 캐시 표시 중 (journal.csv 자동 로드 실패)";
            return;
          }}
        }} catch (_) {{}}
        if (meta) meta.textContent = "journal.csv 자동 로드 실패 — 파일 선택으로 열어주세요.";
      }}
    }}

    function openJournalTab(btn) {{
      if (btn) {{
        document.querySelectorAll(".btn-preset").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
      }}
      switchTab(5);
      const el = document.getElementById("tabBtn5");
      if (el) el.scrollIntoView({{ behavior: "smooth", block: "center" }});
    }}

    function parseCsvLine(line) {{
      const out = [];
      let cur = "", inQ = false;
      for (let i = 0; i < line.length; i++) {{
        const ch = line[i];
        if (ch === '"') {{
          if (inQ && line[i + 1] === '"') {{ cur += '"'; i++; }}
          else inQ = !inQ;
        }} else if (ch === ',' && !inQ) {{
          out.push(cur); cur = "";
        }} else {{
          cur += ch;
        }}
      }}
      out.push(cur);
      return out;
    }}

    function renderJournalCsv(text) {{
      const clean = text.replace(/^\\uFEFF/, "").trim();
      if (!clean) return;
      const lines = clean.split(/\\r?\\n/).filter(Boolean);
      if (lines.length < 2) return;
      const hdr = parseCsvLine(lines[0]).map(s => s.trim());
      const rows = lines.slice(1).map(ln => {{
        const vals = parseCsvLine(ln);
        const obj = {{}};
        hdr.forEach((k, i) => obj[k] = (vals[i] || "").trim());
        return obj;
      }}).filter(r => r["일자"]);
      rows.sort((a, b) => a["일자"].localeCompare(b["일자"]));
      currentJournalRows = rows;

      const sumEl = document.getElementById("journalSummary");
      const tbody = document.getElementById("tbodyJournal");
      if (!rows.length) {{
        sumEl.classList.add("hidden");
        tbody.innerHTML = '<tr><td colspan="10" class="py-8 text-center text-amber-800/60">유효한 일지 데이터가 없습니다.</td></tr>';
        return;
      }}

      const first = rows[0];
      const latest = rows[rows.length - 1];
      const eq0 = parseFloat(first["총평가($)"]) || 0;
      const eq1 = parseFloat(latest["총평가($)"]) || 0;
      const totRet = eq0 > 0 ? ((eq1 - eq0) / eq0) * 100 : 0;
      const usdCash = parseFloat(latest["USD_추정잔고"]) || 0;
      sumEl.classList.remove("hidden");
      sumEl.innerHTML = `
        <div class="rounded-2xl bg-emerald-50/80 border border-emerald-200 px-3 py-2">
          <span class="text-[10px] text-emerald-700 font-bold block">기록 일수</span>
          <span class="text-sm font-extrabold text-emerald-900">${{rows.length}}일 (${{first["일자"]}}~)</span>
        </div>
        <div class="rounded-2xl bg-pink-50/80 border border-pink-200 px-3 py-2">
          <span class="text-[10px] text-pink-700 font-bold block">최신 총평가 (${{latest["일자"]}})</span>
          <span class="text-sm font-extrabold text-[#4a3728]">$${{Math.round(eq1).toLocaleString()}} <span class="text-[11px] ${{totRet >= 0 ? 'text-emerald-700' : 'text-rose-600'}}">(${{totRet >= 0 ? '+' : ''}}${{totRet.toFixed(2)}}%)</span></span>
        </div>
        <div class="rounded-2xl bg-amber-50/80 border border-amber-200 px-3 py-2">
          <span class="text-[10px] text-amber-700 font-bold block">최신 USD 잔고</span>
          <span class="text-sm font-extrabold text-amber-900">$${{usdCash.toLocaleString(undefined, {{ maximumFractionDigits: 2 }})}}</span>
        </div>
        <div class="rounded-2xl bg-sky-50/80 border border-sky-200 px-3 py-2">
          <span class="text-[10px] text-sky-700 font-bold block">최신 보유</span>
          <span class="text-sm font-extrabold text-sky-900">SOXL ${{latest["SOXL_수량"] || 0}} · TQQQ ${{latest["TQQQ_수량"] || 0}}</span>
        </div>
      `;

      const deltaMap = new Map();
      for (let i = 0; i < rows.length; i++) {{
        const prev = i > 0 ? (parseFloat(rows[i - 1]["총평가($)"]) || 0) : (parseFloat(rows[i]["총평가($)"]) || 0);
        deltaMap.set(rows[i]["일자"], (parseFloat(rows[i]["총평가($)"]) || 0) - prev);
      }}
      const disp = sortNewestFirst ? [...rows].reverse() : rows;
      tbody.innerHTML = disp.map(r => {{
        const eq = parseFloat(r["총평가($)"]) || 0;
        const d = deltaMap.get(r["일자"]) || 0;
        const dHtml = d === 0
          ? `<span class="text-[10px] text-amber-800/40 block">-</span>`
          : `<span class="text-[10px] font-bold block ${{d > 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{d > 0 ? '+' : '-'}}$${{Math.abs(d).toFixed(2)}}</span>`;
        return `
          <tr class="hover:bg-emerald-50/40 transition">
            <td class="py-2 px-3 whitespace-nowrap font-bold">${{r["일자"]}}</td>
            <td class="py-2 px-3 text-right text-pink-600 font-bold">${{r["SOXL_수량"] || 0}}주</td>
            <td class="py-2 px-3 text-right text-[#6b5344]">$${{parseFloat(r["SOXL_평단"] || 0).toFixed(2)}}</td>
            <td class="py-2 px-3 text-right">$${{parseFloat(r["SOXL_현재가"] || 0).toFixed(2)}}</td>
            <td class="py-2 px-3 text-right text-sky-700 font-bold">${{r["TQQQ_수량"] || 0}}주</td>
            <td class="py-2 px-3 text-right text-[#6b5344]">$${{parseFloat(r["TQQQ_평단"] || 0).toFixed(2)}}</td>
            <td class="py-2 px-3 text-right">$${{parseFloat(r["TQQQ_현재가"] || 0).toFixed(2)}}</td>
            <td class="py-2 px-3 text-right text-amber-800">$${{(parseFloat(r["USD_추정잔고"]) || 0).toLocaleString(undefined, {{ maximumFractionDigits: 2 }})}}</td>
            <td class="py-2 px-3 text-right font-bold">$${{eq.toLocaleString(undefined, {{ maximumFractionDigits: 2 }})}}${{dHtml}}</td>
            <td class="py-2 px-3 text-[11px] text-[#6b5344]">${{r["당일_체결내역"] || "-"}}</td>
          </tr>
        `;
      }}).join("");
    }}

    function handleJournalFile(ev) {{
      const file = ev.target.files && ev.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {{
        const text = String(reader.result || "");
        try {{ localStorage.setItem("JW_JOURNAL_CSV_CACHE", text); }} catch (e) {{}}
        renderJournalCsv(text);
      }};
      reader.readAsText(file, "utf-8");
    }}

    function clearJournalView() {{
      try {{ localStorage.removeItem("JW_JOURNAL_CSV_CACHE"); }} catch (e) {{}}
      document.getElementById("inJournalFile").value = "";
      document.getElementById("journalSummary").classList.add("hidden");
      document.getElementById("tbodyJournal").innerHTML = '<tr><td colspan="10" class="py-8 text-center text-amber-800/60">위 버튼으로 <code>journal.csv</code> 파일을 불러오면 여기에 표시됩니다.</td></tr>';
    }}

    function loadMoreRows(tabIdx, showAll = false) {{
      tableLimits[tabIdx] = showAll ? Number.MAX_SAFE_INTEGER : (tableLimits[tabIdx] || DEFAULT_TABLE_LIMIT) + TABLE_STEP;
      renderActiveTable();
    }}

    function toggleEquityScale() {{
      equityLogScale = !equityLogScale;
      const btn = document.getElementById("btnScaleToggle");
      if (btn) btn.textContent = equityLogScale ? "로그 스케일" : "선형 스케일";
      if (currentSubBars.length > 0) renderCharts(currentSubBars, currentCapital);
    }}

    function toggleSortOrder() {{
      sortNewestFirst = !sortNewestFirst;
      const btn = document.getElementById("btnSortToggle");
      if (btn) btn.textContent = sortNewestFirst ? "🔽 최신순" : "🔼 과거순";
      renderTables();
    }}

    // -------------------------------------------------------------
    // Dual Quant V4 (Long-term TQQQ Core + Short-term SOXL Grid/Reverse)
    // -------------------------------------------------------------
    function runQuantumEngine(bars, initialCapital, feeRate = 0.0005, warmupBars = []) {{
      const fee = Math.max(0.0, Number(feeRate) || 0.0);
      let totalFees = 0.0;
      let cash = initialCapital;
      let unsettled = 0.0; // T+1: same-day sell proceeds become spendable next trading day
      let anchorQty = 0; // TQQQ Core Shares
      let anchorAvgPrice = 0.0;
      let sCoreQty = 0;  // SOXL Momentum Core Shares
      let sCoreAvgPrice = 0.0;
      let gridQty = 0;   // SOXL Grid Shares
      let gridAvgPrice = 0.0;

      const bullTqqq = 0.60;
      const bearTqqq = 0.05;
      const momSoxlCore = 0.25;
      const bullGridCap = 0.55;
      const bearGridCap = 0.65;
      const parkCap = 0.90;
      const bullSplit = 16;
      const bearSplit = 28;
      const bullTarget = 24.0;
      const bearTarget = 20.0;

      let gridSeed = initialCapital * bullGridCap;
      let reverseMode = false;
      let reverseFirstDay = false;
      let cycleSplits = bullSplit;
      let cycleTarget = bullTarget;
      let sBullStreak = 0, sBearStreak = 0, smoothRegime = "MID";
      let tBullStreak = 0, tBearStreak = 0, tRegime = "MID";
      for (let w = 0; w < warmupBars.length; w++) {{
        const [, wc, ws200, ws50, , , wtc, wt200, wt50] = warmupBars[w];
        const wtRawBull = wtc >= wt200 && wtc >= wt50;
        const wtRawBear = wtc < wt200 * 0.98;
        if (wtRawBull) {{ tBullStreak++; tBearStreak = 0; }}
        else if (wtRawBear) {{ tBearStreak++; tBullStreak = 0; }}
        else {{ tBullStreak = 0; tBearStreak = 0; }}
        if (tBullStreak >= 2) tRegime = "BULL";
        else if (tBearStreak >= 2) tRegime = "BEAR";
        else if (!wtRawBull && !wtRawBear) tRegime = "MID";

        const wsRawBull = wc >= ws200 && wc >= ws50;
        const wsRawBear = wc < ws200 * 0.95;
        if (wsRawBull) {{ sBullStreak++; sBearStreak = 0; }}
        else if (wsRawBear) {{ sBearStreak++; sBullStreak = 0; }}
        else {{ sBullStreak = 0; sBearStreak = 0; }}
        if (sBullStreak >= 2) smoothRegime = "BULL";
        else if (sBearStreak >= 2) smoothRegime = "BEAR";
        else if (!wsRawBull && !wsRawBear) smoothRegime = "MID";
      }}

      let cycles = 0;
      let overheatTrims = 0;
      let reversionGateBlocks = 0;

      const trades = [];
      const daily = [];
      let cumRealizedPnL = 0.0;

      for (let i = 0; i < bars.length; i++) {{
        const [currDate, c, sma200, sma50, z50, disp200, tc, t200, t50, tDisp] = bars[i];
        let sma5 = c;
        if (i >= 5) {{
          let s5 = 0.0;
          for (let k = i - 5; k < i; k++) s5 += bars[k][1];
          sma5 = s5 / 5.0;
        }}

        const tRawBull = tc >= t200 && tc >= t50;
        const tRawBear = tc < t200 * 0.98;
        if (tRawBull) {{ tBullStreak++; tBearStreak = 0; }}
        else if (tRawBear) {{ tBearStreak++; tBullStreak = 0; }}
        else {{ tBullStreak = 0; tBearStreak = 0; }}
        if (tBullStreak >= 2) tRegime = "BULL";
        else if (tBearStreak >= 2) tRegime = "BEAR";
        else if (!tRawBull && !tRawBear) tRegime = "MID";

        const sRawBull = c >= sma200 && c >= sma50;
        const sRawBear = c < sma200 * 0.95;
        if (sRawBull) {{ sBullStreak++; sBearStreak = 0; }}
        else if (sRawBear) {{ sBearStreak++; sBullStreak = 0; }}
        else {{ sBullStreak = 0; sBearStreak = 0; }}
        if (sBullStreak >= 2) smoothRegime = "BULL";
        else if (sBearStreak >= 2) smoothRegime = "BEAR";
        else if (!sRawBull && !sRawBear) smoothRegime = "MID";

        const isBull = smoothRegime === "BULL";
        const isBear = smoothRegime === "BEAR";
        const tBull = tRegime === "BULL";
        const tBear = tRegime === "BEAR";
        const slope50 = i >= 20 ? (sma50 / bars[i - 20][3] - 1.0) : 0.0;
        const isBubble = (isBull && disp200 >= 1.40 && slope50 >= 0.10) || (tBull && tDisp >= 1.40);
        const effMomCore = isBubble ? 0.15 : momSoxlCore;
        const effParkCap = isBubble ? 0.70 : parkCap;
        cash += unsettled;
        unsettled = 0.0;
        const totalEquity = cash + anchorQty * tc + (sCoreQty + gridQty) * c;
        const investedGrid = gridQty * gridAvgPrice;

        // 1. Momentum Core Split (SOXL 주도장 시 코어 25% 병행, 버블가속 시 15% 자동 축소, 8% 버퍼)
        const soxlStronger = isBull && disp200 > tDisp * 1.08;
        let tgtSoxlCoreRatio = soxlStronger ? effMomCore : 0.0;
        if (disp200 >= 1.50 && sCoreQty > 0) tgtSoxlCoreRatio *= 0.70;

        let targetRatio = tBull ? (bullTqqq - tgtSoxlCoreRatio) : (!tBear && anchorQty > 0 ? bullTqqq * 0.5 : bearTqqq);
        if (tBull) {{
          const soxlVal = (sCoreQty + gridQty) * c;
          targetRatio = Math.max(targetRatio, Math.max(0.0, effParkCap - soxlVal / totalEquity));
        }}
        if (tDisp >= 1.50 && anchorQty > 0) {{
          targetRatio *= 0.75;
        }}

        // 1A. Rebalance SOXL Momentum Core
        const tgtSVal = totalEquity * tgtSoxlCoreRatio;
        const curSVal = sCoreQty * c;
        if (tgtSVal > curSVal * 1.20) {{
          const diff = Math.min(tgtSVal - curSVal, totalEquity * 0.08);
          const bQty = Math.floor(diff / c);
          if (bQty > 0 && cash >= bQty * c * (1.0 + fee)) {{
            const cost = bQty * c;
            const txFee = cost * fee;
            cash -= (cost + txFee);
            totalFees += txFee;
            cumRealizedPnL -= txFee;
            sCoreAvgPrice = (sCoreAvgPrice * sCoreQty + cost) / (sCoreQty + bQty);
            sCoreQty += bQty;
            trades.push({{
              date: currDate, side: "BUY", type: "SOXL코어", qty: bQty, price: c,
              costBasis: sCoreAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
              reason: "SOXL 모멘텀 코어 매수"
            }});
          }}
        }} else if (tgtSVal < curSVal * 0.80 && sCoreQty > 0) {{
          let sQty = tgtSoxlCoreRatio === 0.0
            ? (curSVal < totalEquity * 0.04 ? sCoreQty : Math.min(Math.floor(sCoreQty * 0.50) + 1, sCoreQty))
            : Math.min(Math.floor((curSVal - tgtSVal) / c), Math.floor(sCoreQty * 0.40));
          if (sQty > 0) {{
            const proceeds = sQty * c;
            const txFee = proceeds * fee;
            unsettled += (proceeds - txFee);
            totalFees += txFee;
            const pnl = (c - sCoreAvgPrice) * sQty - txFee;
            const retPct = sCoreAvgPrice > 0 ? ((c - sCoreAvgPrice) / sCoreAvgPrice) * 100.0 : 0.0;
            cumRealizedPnL += pnl;
            trades.push({{
              date: currDate, side: "SELL", type: "SOXL코어", qty: sQty, price: c,
              costBasis: sCoreAvgPrice, pnl: pnl, retPct: retPct, cumPnL: cumRealizedPnL,
              reason: disp200 >= 1.50 ? `SOXL 코어 과열 익절` : "SOXL 모멘텀 코어 축소"
            }});
            sCoreQty -= sQty;
            if (sCoreQty === 0) sCoreAvgPrice = 0.0;
          }}
        }}

        let soldTqqqToday = false;
        const ensureCashForGrid = (needed) => {{
          if (soldTqqqToday) return false;
          if (cash >= needed) return true;
          if (anchorQty === 0) return false;
          if (!tBull || isBear || anchorQty * tc > totalEquity * bullTqqq * 0.5) {{
            const sellT = Math.min(anchorQty, Math.ceil((needed - cash) / (tc * (1.0 - fee))));
            if (sellT > 0) {{
              const proceeds = sellT * tc;
              const txFee = proceeds * fee;
              unsettled += (proceeds - txFee);
              totalFees += txFee;
              const pnl = (tc - anchorAvgPrice) * sellT - txFee;
              const retPct = anchorAvgPrice > 0 ? ((tc - anchorAvgPrice) / anchorAvgPrice) * 100.0 : 0.0;
              cumRealizedPnL += pnl;
              trades.push({{
                date: currDate, side: "SELL", type: "TQQQ", qty: sellT, price: tc,
                costBasis: anchorAvgPrice, pnl: pnl, retPct: retPct, cumPnL: cumRealizedPnL,
                reason: "섀넌 크로스 환전 (익일 T+1 SOXL 매수용)"
              }});
              anchorQty -= sellT;
              if (anchorQty === 0) anchorAvgPrice = 0.0;
              soldTqqqToday = true;
              return false; // T+1: sell TQQQ today, buy SOXL tomorrow
            }}
          }}
          return false;
        }};

        // 2. SOXL Compounding Grid + Cycle Lock + 5-day SMA Reverse Mode
        const splits = cycleSplits;
        const targetPct = cycleTarget;
        const maxGridCap = totalEquity * (isBear ? bearGridCap : bullGridCap);
        const gridUnit = gridSeed / splits;
        const T = gridUnit > 0 ? investedGrid / gridUnit : 0.0;
        const liquidPool = cash + anchorQty * tc * 0.5;
        const effGridUsed = Math.min(investedGrid, gridQty * c * 1.2);
        const availGridCash = Math.max(0.0, Math.min(liquidPool, maxGridCap - effGridUsed));

        if (reverseMode && !reverseFirstDay && (gridQty === 0 || (gridAvgPrice > 0 && c >= gridAvgPrice))) {{
          reverseMode = false;
          if (gridQty === 0) {{
            gridAvgPrice = 0.0;
            cycles += 1;
            gridSeed = (cash + unsettled + anchorQty * tc + sCoreQty * c) * (isBear ? bearGridCap : bullGridCap);
          }}
        }}

        if (!reverseMode) {{
          if (gridQty > 0) {{
            const starPct = targetPct * (1.0 - (2.0 * T) / splits);
            const priceStar = gridAvgPrice * (1.0 + starPct / 100.0);
            const priceTarget = gridAvgPrice * (1.0 + targetPct / 100.0);

            if (c >= priceTarget) {{
              const proceeds = gridQty * c;
              const txFee = proceeds * fee;
              unsettled += (proceeds - txFee);
              totalFees += txFee;
              const pnl = (c - gridAvgPrice) * gridQty - txFee;
              const gainPct = ((c - gridAvgPrice) / gridAvgPrice) * 100.0;
              cumRealizedPnL += pnl;
              trades.push({{
                date: currDate, side: "SELL", type: "GRID", qty: gridQty, price: c,
                costBasis: gridAvgPrice, pnl: pnl, retPct: gainPct, cumPnL: cumRealizedPnL,
                reason: `그리드 목표 익절 (+${{gainPct.toFixed(1)}}%)`
              }});
              gridQty = 0;
              gridAvgPrice = 0.0;
              cycles += 1;
              gridSeed = (cash + unsettled + anchorQty * tc + sCoreQty * c) * (isBear ? bearGridCap : bullGridCap);
            }} else {{
              if (c >= priceStar) {{
                const qCut = Math.max(1, Math.floor(gridQty * 0.25));
                if (qCut > 0) {{
                  const proceeds = qCut * c;
                  const txFee = proceeds * fee;
                  unsettled += (proceeds - txFee);
                  totalFees += txFee;
                  const pnl = (c - gridAvgPrice) * qCut - txFee;
                  const retPct = ((c - gridAvgPrice) / gridAvgPrice) * 100.0;
                  cumRealizedPnL += pnl;
                  trades.push({{
                    date: currDate, side: "SELL", type: "GRID", qty: qCut, price: c,
                    costBasis: gridAvgPrice, pnl: pnl, retPct: retPct, cumPnL: cumRealizedPnL,
                    reason: `별률 쿼터 매도 (${{retPct >= 0 ? "+" : ""}}${{retPct.toFixed(1)}}%)`
                  }});
                  gridQty -= qCut;
                  if (gridQty === 0) {{
                    gridAvgPrice = 0.0;
                    cycles += 1;
                    gridSeed = (cash + unsettled + anchorQty * tc + sCoreQty * c) * (isBear ? bearGridCap : bullGridCap);
                  }}
                }}
              }}
              const remT = splits - T;
              if (remT <= 1.0 || availGridCash < c) {{
                reverseMode = true;
                reverseFirstDay = true;
                reversionGateBlocks++;
              }} else {{
                const dynUnit = Math.min(availGridCash, Math.max(gridUnit, availGridCash / Math.max(1.0, remT)));
                if (T < splits / 2.0) {{
                  const half = dynUnit / 2.0;
                  if (c <= gridAvgPrice) {{
                    const b1 = Math.floor(half / c);
                    if (b1 > 0) {{
                      if (ensureCashForGrid(b1 * c * (1.0 + fee)) && cash >= b1 * c * (1.0 + fee)) {{
                        const cost = b1 * c;
                        const txFee = cost * fee;
                        cash -= (cost + txFee);
                        totalFees += txFee;
                        cumRealizedPnL -= txFee;
                        gridAvgPrice = (gridAvgPrice * gridQty + cost) / (gridQty + b1);
                        gridQty += b1;
                        trades.push({{
                          date: currDate, side: "BUY", type: "GRID", qty: b1, price: c,
                          costBasis: gridAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
                          reason: "평단 LOC 분할 매수"
                        }});
                      }}
                    }}
                  }}
                  if (c <= priceStar) {{
                    const b2 = Math.floor(half / c);
                    if (b2 > 0) {{
                      if (ensureCashForGrid(b2 * c * (1.0 + fee)) && cash >= b2 * c * (1.0 + fee)) {{
                        const cost = b2 * c;
                        const txFee = cost * fee;
                        cash -= (cost + txFee);
                        totalFees += txFee;
                        cumRealizedPnL -= txFee;
                        gridAvgPrice = (gridAvgPrice * gridQty + cost) / (gridQty + b2);
                        gridQty += b2;
                        trades.push({{
                          date: currDate, side: "BUY", type: "GRID", qty: b2, price: c,
                          costBasis: gridAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
                          reason: "별률 LOC 분할 매수"
                        }});
                      }}
                    }}
                  }}
                }} else if (c <= priceStar) {{
                  const b = Math.floor(dynUnit / c);
                  if (b > 0) {{
                    if (ensureCashForGrid(b * c * (1.0 + fee)) && cash >= b * c * (1.0 + fee)) {{
                      const cost = b * c;
                      const txFee = cost * fee;
                      cash -= (cost + txFee);
                      totalFees += txFee;
                      cumRealizedPnL -= txFee;
                      gridAvgPrice = (gridAvgPrice * gridQty + cost) / (gridQty + b);
                      gridQty += b;
                      trades.push({{
                        date: currDate, side: "BUY", type: "GRID", qty: b, price: c,
                        costBasis: gridAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
                        reason: "후반 별률 LOC 매수"
                      }});
                    }}
                  }}
                }}
              }}
            }}
          }} else {{
            cycleSplits = isBear ? bearSplit : bullSplit;
            cycleTarget = isBear ? bearTarget : bullTarget;
            gridSeed = totalEquity * (isBear ? bearGridCap : bullGridCap);
            const b = Math.floor(Math.min(availGridCash, gridSeed / cycleSplits) / c);
            if (b > 0) {{
              if (ensureCashForGrid(b * c * (1.0 + fee)) && cash >= b * c * (1.0 + fee)) {{
                const cost = b * c;
                const txFee = cost * fee;
                cash -= (cost + txFee);
                totalFees += txFee;
                cumRealizedPnL -= txFee;
                gridQty = b;
                gridAvgPrice = c;
                trades.push({{
                  date: currDate, side: "BUY", type: "GRID", qty: b, price: c,
                  costBasis: gridAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
                  reason: isBear ? "하락장 28분할 1회차 매수" : "상승장 16분할 1회차 매수"
                }});
              }}
            }}
          }}
        }} else {{
          const revDiv = isBear ? 12 : 10;
          if (reverseFirstDay) {{
            reverseFirstDay = false;
          }} else if (c > sma5 && gridQty > 0) {{
            const sq = Math.max(1, Math.floor(gridQty / revDiv));
            const proceeds = sq * c;
            const txFee = proceeds * fee;
            unsettled += (proceeds - txFee);
            totalFees += txFee;
            const pnl = (c - gridAvgPrice) * sq - txFee;
            const retPct = ((c - gridAvgPrice) / gridAvgPrice) * 100.0;
            cumRealizedPnL += pnl;
            gridQty -= sq;
            trades.push({{
              date: currDate, side: "SELL", type: "GRID", qty: sq, price: c,
              costBasis: gridAvgPrice, pnl: pnl, retPct: retPct, cumPnL: cumRealizedPnL,
              reason: "리버스 5일선 위 분할 매도"
            }});
          }} else if (c <= sma5 && availGridCash > c) {{
            const b = Math.floor(Math.min(availGridCash, Math.max(cash, liquidPool) / 4.0) / c);
            if (b > 0) {{
              if (ensureCashForGrid(b * c * (1.0 + fee)) && cash >= b * c * (1.0 + fee)) {{
                const cost = b * c;
                const txFee = cost * fee;
                cash -= (cost + txFee);
                totalFees += txFee;
                cumRealizedPnL -= txFee;
                gridAvgPrice = (gridAvgPrice * gridQty + cost) / (gridQty + b);
                gridQty += b;
                trades.push({{
                  date: currDate, side: "BUY", type: "GRID", qty: b, price: c,
                  costBasis: gridAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
                  reason: "리버스 5일선 아래 쿼터 매수"
                }});
              }}
            }}
          }}
        }}

        // 3. TQQQ Core / Idle-Cash Parking (runs after SOXL Grid to avoid same-day round-trips)
        let postTqqqRatio = tBull ? (bullTqqq - tgtSoxlCoreRatio) : (!tBear && anchorQty > 0 ? bullTqqq * 0.5 : bearTqqq);
        if (tBull) {{
          const eqNow = cash + unsettled + anchorQty * tc + (sCoreQty + gridQty) * c;
          const soxlValNow = (sCoreQty + gridQty) * c;
          postTqqqRatio = Math.max(postTqqqRatio, Math.max(0.0, effParkCap - soxlValNow / eqNow));
        }}
        if (tDisp >= 1.50 && anchorQty > 0) postTqqqRatio *= 0.75;
        const eqForTqqq = cash + unsettled + anchorQty * tc + (sCoreQty + gridQty) * c;
        const targetVal = eqForTqqq * postTqqqRatio;
        const currentVal = anchorQty * tc;

        const effTargetVal = (tBear && tDisp < 0.75) ? Math.max(targetVal, eqForTqqq * 0.15) : targetVal;
        if (!soldTqqqToday && targetVal > currentVal * 1.10) {{
          const maxBuyCash = Math.max(0.0, cash - eqForTqqq * 0.10);
          const diff = Math.min(targetVal - currentVal, eqForTqqq * 0.07, maxBuyCash);
          const bQty = Math.floor(diff / tc);
          if (bQty > 0 && cash >= bQty * tc * (1.0 + fee)) {{
            const cost = bQty * tc;
            const txFee = cost * fee;
            cash -= (cost + txFee);
            totalFees += txFee;
            cumRealizedPnL -= txFee;
            anchorAvgPrice = (anchorAvgPrice * anchorQty + cost) / (anchorQty + bQty);
            anchorQty += bQty;
            trades.push({{
              date: currDate, side: "BUY", type: "TQQQ", qty: bQty, price: tc,
              costBasis: anchorAvgPrice, pnl: 0.0, retPct: 0.0, cumPnL: cumRealizedPnL,
              reason: "TQQQ 코어/파킹 매수"
            }});
          }}
        }} else if (effTargetVal < currentVal * 0.90 && anchorQty > 0) {{
          let sQty = effTargetVal === 0.0
            ? Math.min(Math.floor(anchorQty * 0.40) + 1, anchorQty)
            : Math.min(Math.floor((currentVal - effTargetVal) / tc), Math.floor(anchorQty * 0.40));
          if (sQty > 0) {{
            const proceeds = sQty * tc;
            const txFee = proceeds * fee;
            unsettled += (proceeds - txFee);
            totalFees += txFee;
            const pnl = (tc - anchorAvgPrice) * sQty - txFee;
            const retPct = anchorAvgPrice > 0 ? ((tc - anchorAvgPrice) / anchorAvgPrice) * 100.0 : 0.0;
            cumRealizedPnL += pnl;
            const sellReason = tDisp >= 1.50 ? `TQQQ 과열 분할 익절 (이격도 ${{tDisp.toFixed(2)}})` : (tBear ? "TQQQ 하락장 현금화" : "TQQQ 비중 조절");
            if (tDisp >= 1.50) overheatTrims++;
            trades.push({{
              date: currDate, side: "SELL", type: "TQQQ", qty: sQty, price: tc,
              costBasis: anchorAvgPrice, pnl: pnl, retPct: retPct, cumPnL: cumRealizedPnL,
              reason: sellReason
            }});
            anchorQty -= sQty;
            if (anchorQty === 0) anchorAvgPrice = 0.0;
          }}
        }}

        const totHolding = sCoreQty + gridQty;
        const eq = cash + unsettled + anchorQty * tc + totHolding * c;
        const totAvg = totHolding > 0 ? ((sCoreQty * sCoreAvgPrice) + (gridQty * gridAvgPrice)) / totHolding : 0.0;
        const retVsAvg = totAvg > 0 ? ((c - totAvg) / totAvg) * 100.0 : 0.0;

        daily.push({{
          date: currDate, close: c, tqqqClose: tc, cash: cash + unsettled, anchorQty: anchorQty, anchorAvg: anchorAvgPrice,
          sCoreQty: sCoreQty, gridQty: gridQty, gridAvg: gridAvgPrice, totHolding: totHolding,
          totAvg: totAvg, retVsAvg: retVsAvg, equity: eq, cumPnL: cumRealizedPnL, isBubble: isBubble
        }});
      }}

      // Compute Peak & DD
      let peak = 0.0;
      let maxDD = 0.0;
      for (let i = 0; i < daily.length; i++) {{
        if (daily[i].equity > peak) peak = daily[i].equity;
        const dd = ((daily[i].equity - peak) / peak) * 100.0;
        daily[i].peak = peak;
        daily[i].dd = dd;
        if (dd < maxDD) maxDD = dd;
      }}

      const lastBar = bars[bars.length - 1];
      const tail5 = bars.slice(-5);
      const nextSma5 = tail5.reduce((s, b) => s + b[1], 0) / tail5.length;
      const nextDayState = {{
        lastDate: lastBar[0],
        close: lastBar[1],
        sma200: lastBar[2],
        sma50: lastBar[3],
        disp200: lastBar[5],
        tqqqClose: lastBar[6],
        tqqqDisp200: lastBar[9],
        nextSma5,
        smoothRegime,
        tRegime,
        reverseMode,
        cash,
        lastSlope50: bars.length >= 21 ? (bars[bars.length - 1][3] / bars[bars.length - 21][3] - 1.0) : 0.0,
        anchorQty,
        anchorAvgPrice,
        sCoreQty,
        momSoxlCore,
        gridQty,
        gridAvgPrice,
        cycleSplits,
        cycleTarget,
        gridSeed,
        bullTqqq,
        bearTqqq,
        bullGridCap,
        bearGridCap,
        parkCap,
        bullSplit,
        bearSplit,
        bullTarget,
        bearTarget,
        totalEquity: cash + anchorQty * lastBar[6] + (sCoreQty + gridQty) * lastBar[1]
      }};

      return {{ trades, daily, cycles, maxDD, overheatTrims, reversionGateBlocks, totalFees, nextDayState }};
    }}

    function renderNextDayOrders(st) {{
      const badge = document.getElementById("nextOrderRegimeBadge");
      const meta = document.getElementById("nextOrderMeta");
      const container = document.getElementById("nextOrdersContainer");
      if (!st || !container) return;

      const isBull = st.smoothRegime === "BULL";
      const isBear = st.smoothRegime === "BEAR";
      const tBull = st.tRegime === "BULL";
      const tBear = st.tRegime === "BEAR";
      badge.className = st.reverseMode
        ? "text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-200"
        : (isBull
          ? "text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-700 border border-emerald-200"
          : (isBear
            ? "text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-700 border border-rose-200"
            : "text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-sky-100 text-sky-700 border border-sky-200"));
      badge.textContent = st.reverseMode
        ? `🔄 리버스 (${{isBear ? "SOXL 하락" : "SOXL 일반"}})`
        : (isBull ? "📈 SOXL 상승" : (isBear ? "📉 SOXL 하락" : "⚖️ SOXL 중립"));

      meta.textContent = `${{st.lastDate}} · SOXL $${{st.close.toFixed(2)}} (5일선 $${{st.nextSma5.toFixed(2)}}) · TQQQ $${{st.tqqqClose.toFixed(2)}} · 현금 $${{Math.round(st.cash).toLocaleString()}}`;

      const cards = [];
      const statusNotes = [];
      const isBubble = (isBull && st.disp200 >= 1.40 && (st.lastSlope50 || 0) >= 0.10) || (tBull && st.tqqqDisp200 >= 1.40);
      const effMomCore = isBubble ? 0.15 : (st.momSoxlCore || 0.25);
      const effParkCap = isBubble ? 0.70 : st.parkCap;
      if (isBubble) {{
        statusNotes.push(`<strong>버블가속 자동 방어 중</strong>: 파킹 상한 <strong>90% → 70%</strong> · SOXL 코어 <strong>25% → 15%</strong> 자동 축소`);
      }}
      const addCard = (tag, tagCls, title, cond, qtyTxt, note) => {{
        cards.push(`
          <div class="rounded-2xl bg-white/90 border-2 border-pink-100 p-3 space-y-1.5 shadow-sm">
            <div class="flex items-center justify-between gap-2">
              <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border ${{tagCls}}">${{tag}}</span>
              <span class="font-mono font-extrabold text-[#4a3728]">${{qtyTxt}}</span>
            </div>
            <div class="font-bold text-[#4a3728]">${{title}}</div>
            <div class="font-mono text-[11px] text-pink-700 font-semibold">${{cond}}</div>
            <div class="text-[11px] text-amber-800/70">${{note}}</div>
          </div>
        `);
      }};

      // 1. Momentum Core (SOXL, 8% 버퍼) + Long-term TQQQ Core Order
      const soxlStronger = isBull && st.disp200 > st.tqqqDisp200 * 1.08;
      let tgtSoxlCoreRatio = soxlStronger ? effMomCore : 0.0;
      if (st.disp200 >= 1.50 && (st.sCoreQty || 0) > 0) tgtSoxlCoreRatio *= 0.70;
      const curSCoreQty = st.sCoreQty || 0;
      const tgtSVal = st.totalEquity * tgtSoxlCoreRatio;
      const curSVal = curSCoreQty * st.close;
      let coreDelta = 0;
      if (tgtSVal > curSVal * 1.20) {{
        const b = Math.floor(Math.min(tgtSVal - curSVal, st.totalEquity * 0.08) / st.close);
        if (b > 0 && st.cash >= b * st.close) coreDelta = b;
      }} else if (tgtSVal < curSVal * 0.80 && curSCoreQty > 0) {{
        const sq = tgtSoxlCoreRatio === 0.0
          ? (curSVal < st.totalEquity * 0.04 ? curSCoreQty : Math.min(Math.floor(curSCoreQty * 0.50) + 1, curSCoreQty))
          : Math.min(Math.floor((curSVal - tgtSVal) / st.close), Math.floor(curSCoreQty * 0.40));
        if (sq > 0) coreDelta = -sq;
      }}
      if (coreDelta !== 0) {{
        const coreActionTxt = coreDelta > 0 ? `+${{coreDelta.toLocaleString()}}주 매수` : `${{Math.abs(coreDelta).toLocaleString()}}주 매도`;
        const coreLocPx = coreDelta > 0 ? (st.close * 1.15).toFixed(2) : Math.max(0.01, st.close * 0.85).toFixed(2);
        const coreCond = coreDelta > 0
          ? `LOC 매수 $${{coreLocPx}} 이하 (또는 MOC)`
          : `LOC 매도 $${{coreLocPx}} 이상 (또는 MOC)`;
        addCard("SOXL 코어", "bg-indigo-100 text-indigo-800 border-indigo-200", `${{soxlStronger ? "SOXL 모멘텀 코어" : "SOXL 코어 축소"}} (${{coreActionTxt}})`, coreCond, `${{Math.abs(coreDelta).toLocaleString()}}주`, `현재 보유 ${{curSCoreQty.toLocaleString()}}주 · 목표 비중 ${{(tgtSoxlCoreRatio*100).toFixed(0)}}%`);
      }} else if (tgtSoxlCoreRatio > 0 || curSCoreQty > 0) {{
        statusNotes.push(`<strong>SOXL 코어 유지</strong>: ${{curSCoreQty.toLocaleString()}}주 (목표 비중 ${{(tgtSoxlCoreRatio*100).toFixed(0)}}% 범위 내)`);
      }}

      let tgtTqqqRatio = tBull ? (st.bullTqqq - tgtSoxlCoreRatio) : (!tBear && st.anchorQty > 0 ? st.bullTqqq * 0.5 : st.bearTqqq);
      if (tBull) {{
        const soxlVal = ((st.sCoreQty || 0) + st.gridQty) * st.close;
        tgtTqqqRatio = Math.max(tgtTqqqRatio, Math.max(0.0, effParkCap - soxlVal / st.totalEquity));
      }}
      if (st.tqqqDisp200 >= 1.50 && st.anchorQty > 0) tgtTqqqRatio *= 0.75;
      const targetVal = st.totalEquity * tgtTqqqRatio;
      const curTqqqVal = st.anchorQty * st.tqqqClose;
      const effTargetVal = (tBear && st.tqqqDisp200 < 0.75) ? Math.max(targetVal, st.totalEquity * 0.15) : targetVal;
      if (targetVal > curTqqqVal * 1.10) {{
        const bQty = Math.floor(Math.min(targetVal - curTqqqVal, st.totalEquity * 0.07) / st.tqqqClose);
        if (bQty > 0 && st.cash >= bQty * st.tqqqClose) {{
          const tBuyLoc = (st.tqqqClose * 1.15).toFixed(2);
          addCard("TQQQ 매수", "bg-sky-100 text-sky-800 border-sky-200", "TQQQ 코어/파킹 보충", `LOC 매수 $${{tBuyLoc}} 이하 (또는 MOC)`, `${{bQty.toLocaleString()}}주`, `현재가 $${{st.tqqqClose.toFixed(2)}} 기준 · 목표 비중 ${{(tgtTqqqRatio*100).toFixed(0)}}%`);
        }}
      }} else if (effTargetVal < curTqqqVal * 0.90 && st.anchorQty > 0) {{
        const sQty = effTargetVal === 0.0
          ? Math.min(Math.floor(st.anchorQty * 0.40) + 1, st.anchorQty)
          : Math.min(Math.floor((curTqqqVal - effTargetVal) / st.tqqqClose), Math.floor(st.anchorQty * 0.40));
        if (sQty > 0) {{
          const tSellLoc = Math.max(0.01, st.tqqqClose * 0.85).toFixed(2);
          addCard("TQQQ 매도", "bg-rose-100 text-rose-800 border-rose-200", "TQQQ 비중 축소", `LOC 매도 $${{tSellLoc}} 이상 (또는 MOC)`, `${{sQty.toLocaleString()}}주`, `현재가 $${{st.tqqqClose.toFixed(2)}} 기준 · 목표 비중 ${{(tgtTqqqRatio*100).toFixed(0)}}%`);
        }}
      }} else {{
        statusNotes.push(`<strong>TQQQ 유지 (${{tBull ? "상승장" : (tBear ? "하락장" : "중립")}})</strong>: ${{st.anchorQty.toLocaleString()}}주 · 현재 ${{(curTqqqVal/st.totalEquity*100).toFixed(1)}}% (목표 ${{(tgtTqqqRatio*100).toFixed(0)}}% 범위 내)`);
      }}

      // 2. SOXL Grid / Reverse Orders + Exact Brokerage Netting Collector
      const soxlEvents = []; // (kind: "BUY_LE" | "SELL_GE", qty, price)
      let soxlLimitSell = null; // (qty, price)
      if (coreDelta > 0) soxlEvents.push({{ kind: "BUY_LE", qty: coreDelta, price: +(st.close * 1.15).toFixed(2) }});
      else if (coreDelta < 0) soxlEvents.push({{ kind: "SELL_GE", qty: Math.abs(coreDelta), price: Math.max(0.01, +(st.close * 0.85).toFixed(2)) }});

      const maxGridCap = st.totalEquity * (isBear ? st.bearGridCap : st.bullGridCap);
      const investedGrid = st.gridQty * st.gridAvgPrice;
      const effGridUsed = Math.min(investedGrid, st.gridQty * st.close * 1.2);
      const liquidPool = st.cash + st.anchorQty * st.tqqqClose * 0.5;
      const availGridCash = Math.max(0.0, Math.min(liquidPool, maxGridCap - effGridUsed));

      if (!st.reverseMode) {{
        if (st.gridQty === 0) {{
          const nextSplits = isBear ? st.bearSplit : st.bullSplit;
          const nextSeed = st.totalEquity * (isBear ? st.bearGridCap : st.bullGridCap);
          const bQty = Math.floor(Math.min(availGridCash, nextSeed / nextSplits) / st.close);
          const initLoc = +(st.close * 1.15).toFixed(2);
          if (bQty > 0) soxlEvents.push({{ kind: "BUY_LE", qty: bQty, price: initLoc }});
          addCard("SOXL 신규", "bg-sky-100 text-sky-800 border-sky-200", `SOXL ${{nextSplits}}분할 1회차`, `LOC 매수 $${{initLoc.toFixed(2)}} 이하 (또는 MOC)`, `${{bQty.toLocaleString()}}주`, `현재가 $${{st.close.toFixed(2)}} 기준 · 1회 예산 $${{Math.round(nextSeed/nextSplits).toLocaleString()}}`);
        }} else {{
          const gridUnit = st.gridSeed / st.cycleSplits;
          const T = gridUnit > 0 ? investedGrid / gridUnit : 0;
          const starPct = st.cycleTarget * (1.0 - (2.0 * T) / st.cycleSplits);
          const priceStar = st.gridAvgPrice * (1.0 + starPct / 100.0);
          const priceTarget = st.gridAvgPrice * (1.0 + st.cycleTarget / 100.0);
          const q25 = Math.max(1, Math.floor(st.gridQty * 0.25));
          const targetRem = Math.max(0, st.gridQty - q25);
          const starSellPx = +priceStar.toFixed(2);
          const starBuyPx = Math.max(0.01, +(starSellPx - 0.01).toFixed(2));
          const avgBuyPx = Math.min(+st.gridAvgPrice.toFixed(2), starBuyPx);

          if (targetRem > 0) {{
            if (priceTarget <= st.close * 2.0) {{
              soxlLimitSell = {{ qty: targetRem, price: +priceTarget.toFixed(2) }};
              addCard("지정가 매도", "bg-purple-100 text-purple-800 border-purple-200", `SOXL 목표 익절 (+${{st.cycleTarget.toFixed(0)}}% · 75%)`, `$${{priceTarget.toFixed(2)}} 이상`, `${{targetRem.toLocaleString()}}주`, `평단 $${{st.gridAvgPrice.toFixed(2)}} 기준 (별률 25% 제외 잔여분)`);
            }} else {{
              statusNotes.push(`<strong>목표 익절 대기</strong>: 목표가 $${{priceTarget.toFixed(2)}} (${{targetRem.toLocaleString()}}주) — 현재가 대비 +100% 초과로 주문 생략`);
            }}
          }}
          soxlEvents.push({{ kind: "SELL_GE", qty: q25, price: starSellPx }});
          addCard("LOC 매도", "bg-pink-100 text-pink-800 border-pink-200", `별률 쿼터 매도 (${{starPct >= 0 ? "+" : ""}}${{starPct.toFixed(1)}}% · 25%)`, `$${{starSellPx.toFixed(2)}} 이상 LOC`, `${{q25.toLocaleString()}}주`, `보유량의 25% 선제 매도`);

          const remT = st.cycleSplits - T;
          if (remT > 1.0 && availGridCash >= st.close) {{
            const dynUnit = Math.min(availGridCash, Math.max(gridUnit, availGridCash / Math.max(1.0, remT)));
            if (T < st.cycleSplits / 2.0) {{
              const half = dynUnit / 2.0;
              const b1 = Math.floor(half / Math.max(st.close, avgBuyPx));
              const b2 = Math.floor(half / Math.max(st.close, starBuyPx));
              if (b1 > 0) soxlEvents.push({{ kind: "BUY_LE", qty: b1, price: avgBuyPx }});
              if (b2 > 0) soxlEvents.push({{ kind: "BUY_LE", qty: b2, price: starBuyPx }});
              addCard("LOC 매수 ①", "bg-sky-100 text-sky-800 border-sky-200", "평단 LOC 분할 매수", `$${{avgBuyPx.toFixed(2)}} 이하`, `${{b1.toLocaleString()}}주`, `예산 $${{Math.round(half).toLocaleString()}}`);
              addCard("LOC 매수 ②", "bg-sky-100 text-sky-800 border-sky-200", "별률 LOC 분할 매수", `$${{starBuyPx.toFixed(2)}} 이하`, `${{b2.toLocaleString()}}주`, `예산 $${{Math.round(half).toLocaleString()}}`);
            }} else {{
              const b = Math.floor(dynUnit / Math.max(st.close, starBuyPx));
              if (b > 0) soxlEvents.push({{ kind: "BUY_LE", qty: b, price: starBuyPx }});
              addCard("LOC 매수", "bg-sky-100 text-sky-800 border-sky-200", "후반 별률 LOC 매수", `$${{starBuyPx.toFixed(2)}} 이하`, `${{b.toLocaleString()}}주`, `예산 $${{Math.round(dynUnit).toLocaleString()}}`);
            }}
          }}
        }}
      }} else {{
        const revDiv = isBear ? 12 : 10;
        const sma5SellPx = +(st.nextSma5 + 0.01).toFixed(2);
        const sma5BuyPx = Math.max(0.01, +st.nextSma5.toFixed(2));
        if (st.gridQty > 0) {{
          const sQty = Math.max(1, Math.floor(st.gridQty / revDiv));
          soxlEvents.push({{ kind: "SELL_GE", qty: sQty, price: sma5SellPx }});
          addCard("리버스 LOC 매도", "bg-pink-100 text-pink-800 border-pink-200", `5일선 위 1/${{revDiv}} 매도`, `$${{sma5SellPx.toFixed(2)}} 이상 LOC`, `${{sQty.toLocaleString()}}주`, `보유 ${{st.gridQty.toLocaleString()}}주 (평단 $${{st.gridAvgPrice.toFixed(2)}} 회복 시 즉시 일반 익절)`);
        }}
        if (availGridCash >= st.close) {{
          const budget = Math.min(availGridCash, Math.max(st.cash, liquidPool) / 4.0);
          const bQty = Math.floor(budget / Math.max(st.close, sma5BuyPx));
          if (bQty > 0) soxlEvents.push({{ kind: "BUY_LE", qty: bQty, price: sma5BuyPx }});
          addCard("리버스 LOC 매수", "bg-sky-100 text-sky-800 border-sky-200", "5일선 이하 쿼터 매수", `$${{sma5BuyPx.toFixed(2)}} 이하 LOC`, `${{bQty.toLocaleString()}}주`, `예산 $${{Math.round(budget).toLocaleString()}} (잔금 1/4)`);
        }} else {{
          statusNotes.push(`<strong>리버스 매수 잠금</strong>: SOXL 한도 도달(투입 ${{(investedGrid/st.totalEquity*100).toFixed(1)}}%) — 추가 매수 없이 5일선($${{st.nextSma5.toFixed(2)}}) 상회 매도 대기`);
        }}
      }}

      if (coreDelta !== 0 && soxlEvents.length > 0) {{
        // Convert piecewise-constant net(C) into non-overlapping brokerage LOC orders
        const boundaries = [...new Set(soxlEvents.map(e => e.kind === "BUY_LE" ? +(e.price + 0.01).toFixed(2) : e.price))].sort((a, b) => a - b);
        const evalNet = (px) => soxlEvents.reduce((acc, e) => {{
          if (e.kind === "BUY_LE" && px <= e.price + 1e-6) return acc + e.qty;
          if (e.kind === "SELL_GE" && px >= e.price - 1e-6) return acc - e.qty;
          return acc;
        }}, 0);
        const netLines = [];
        if (soxlLimitSell) {{
          netLines.push(`<span class="px-2 py-0.5 rounded-lg bg-purple-100 text-purple-800 border border-purple-200">[지정가 매도] $${{soxlLimitSell.price.toFixed(2)}} 이상 · ${{soxlLimitSell.qty}}주</span>`);
        }}
        let prevNet = evalNet(0.01);
        for (const b of boundaries) {{
          const nextNet = evalNet(b);
          const drop = prevNet - nextNet;
          if (drop > 0) {{
            if (prevNet > 0 && nextNet >= 0) {{
              netLines.push(`<span class="px-2 py-0.5 rounded-lg bg-sky-100 text-sky-800 border border-sky-200">[LOC 매수] $${{(b - 0.01).toFixed(2)}} 이하 · ${{drop}}주</span>`);
            }} else if (prevNet <= 0 && nextNet < 0) {{
              netLines.push(`<span class="px-2 py-0.5 rounded-lg bg-pink-100 text-pink-800 border border-pink-200">[LOC 매도] $${{b.toFixed(2)}} 이상 · ${{drop}}주</span>`);
            }} else if (prevNet > 0 && nextNet < 0) {{
              netLines.push(`<span class="px-2 py-0.5 rounded-lg bg-sky-100 text-sky-800 border border-sky-200">[LOC 매수] $${{(b - 0.01).toFixed(2)}} 이하 · ${{prevNet}}주</span>`);
              netLines.push(`<span class="px-2 py-0.5 rounded-lg bg-pink-100 text-pink-800 border border-pink-200">[LOC 매도] $${{b.toFixed(2)}} 이상 · ${{Math.abs(nextNet)}}주</span>`);
            }}
          }}
          prevNet = nextNet;
        }}
        cards.unshift(`
          <div class="col-span-full rounded-2xl bg-indigo-50/90 border-2 border-indigo-200 px-3.5 py-2.5 text-[11px] font-bold text-indigo-950 space-y-1.5">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span>⚖️ SOXL 증권사 최종 입력용 상계(Net) 주문 (자전거래·수량초과 방지)</span>
              <span class="font-mono text-indigo-700">코어 ${{coreDelta > 0 ? `+${{coreDelta}}주 매수` : `${{coreDelta}}주 매도`}} 반영 완료</span>
            </div>
            <div class="flex flex-wrap gap-1.5 font-mono">${{netLines.join("")}}</div>
          </div>
        `);
      }}

      if (cards.length === 0) {{
        cards.push(`<div class="col-span-full rounded-2xl bg-pink-50/40 border border-pink-100 px-4 py-4 text-center text-xs text-amber-800/80 font-semibold">다음 거래일에 걸어야 할 신규 매수·매도 주문이 없습니다.</div>`);
      }}

      if (statusNotes.length > 0) {{
        cards.push(`
          <div class="col-span-full rounded-2xl bg-amber-50/70 border border-amber-200/80 px-3.5 py-2.5 text-[11px] text-amber-900/90 space-y-1">
            <div class="font-bold text-amber-950">💡 주문 생략 / 보유 유지 안내</div>
            ${{statusNotes.map(n => `<div>• ${{n}}</div>`).join("")}}
          </div>
        `);
      }}

      container.innerHTML = cards.join("");
    }}

    // -------------------------------------------------------------
    // Apply Filters & Update View
    // -------------------------------------------------------------
    function applyFilters() {{
      const start = document.getElementById("inStartDate").value;
      const end = document.getElementById("inEndDate").value;
      const capital = parseFloat(document.getElementById("inCapital").value) || 10000.0;
      const feePctVal = parseFloat(document.getElementById("inFeePct").value);
      const feePct = isNaN(feePctVal) || feePctVal < 0 ? 0.0 : feePctVal;
      const feeRate = feePct / 100.0;

      const subBars = ALL_BARS.filter(b => b[0] >= start && b[0] <= end);
      if (subBars.length === 0) {{
        alert("선택하신 기간에 해당하는 거래일 데이터가 없습니다.");
        return;
      }}

      const firstIdx = ALL_BARS.findIndex(b => b[0] >= start && b[0] <= end);
      const warmupBars = firstIdx > 0 ? ALL_BARS.slice(Math.max(0, firstIdx - 10), firstIdx) : [];
      const result = runQuantumEngine(subBars, capital, feeRate, warmupBars);
      currentTrades = result.trades;
      currentDaily = result.daily;
      currentSubBars = subBars;
      currentCapital = capital;
      let nextState = result.nextDayState;
      if (jwModeActive && currentJournalRows.length > 0) {{
        const jr = currentJournalRows[currentJournalRows.length - 1];
        const jSQty = parseInt(jr["SOXL_수량"] || 0, 10);
        const jSAvg = parseFloat(jr["SOXL_평단"] || 0);
        const jTQty = parseInt(jr["TQQQ_수량"] || 0, 10);
        const jTAvg = parseFloat(jr["TQQQ_평단"] || 0);
        const jCash = parseFloat(jr["USD_추정잔고"] || 0);
        const jEq = jCash + jSQty * nextState.close + jTQty * nextState.tqqqClose;
        const tail5Real = ALL_BARS.slice(-5);
        const realSma5 = tail5Real.reduce((s, b) => s + b[1], 0) / tail5Real.length;
        const realGridShare = nextState.smoothRegime === "BEAR" ? nextState.bearGridCap : nextState.bullGridCap;
        nextState = {{
          ...nextState,
          gridQty: jSQty,
          gridAvgPrice: jSAvg > 0 ? jSAvg : nextState.close,
          anchorQty: jTQty,
          anchorAvgPrice: jTAvg > 0 ? jTAvg : nextState.tqqqClose,
          sCoreQty: 0,
          cash: jCash,
          totalEquity: jEq,
          gridSeed: jEq * realGridShare,
          nextSma5: realSma5,
        }};
      }}
      renderNextDayOrders(nextState);

      // Update KPI
      const finalEq = currentDaily[currentDaily.length - 1].equity;
      const totalProfit = finalEq - capital;
      const totalRet = (totalProfit / capital) * 100.0;
      const yrs = Math.max(1 / 252, (new Date(subBars[subBars.length - 1][0]) - new Date(subBars[0][0])) / (365.25 * 86400000));
      const cagr = (Math.pow(Math.max(0.01, finalEq / capital), 1.0 / yrs) - 1.0) * 100.0;

      const soxlStart = subBars[0][1];
      const soxlEnd = subBars[subBars.length - 1][1];
      const soxlBnh = ((soxlEnd - soxlStart) / soxlStart) * 100.0;
      const tqqqStart = subBars[0][6];
      const tqqqEnd = subBars[subBars.length - 1][6];
      const tqqqBnh = ((tqqqEnd - tqqqStart) / tqqqStart) * 100.0;

      // SOXL & TQQQ MDD
      let soxlPeak = 0.0, soxlMdd = 0.0;
      let tqqqPeak = 0.0, tqqqMdd = 0.0;
      for (let b of subBars) {{
        if (b[1] > soxlPeak) soxlPeak = b[1];
        const dd = ((b[1] - soxlPeak) / soxlPeak) * 100.0;
        if (dd < soxlMdd) soxlMdd = dd;
        if (b[6] > tqqqPeak) tqqqPeak = b[6];
        const tdd = ((b[6] - tqqqPeak) / tqqqPeak) * 100.0;
        if (tdd < tqqqMdd) tqqqMdd = tdd;
      }}

      // Sells & Win Rate
      const sellTrades = currentTrades.filter(t => t.side === "SELL");
      const wins = sellTrades.filter(t => t.pnl > 0);
      const losses = sellTrades.filter(t => t.pnl < 0);
      const winRate = sellTrades.length > 0 ? (wins.length / sellTrades.length) * 100.0 : 0.0;
      const totRealized = sellTrades.reduce((acc, t) => acc + t.pnl, 0.0);

      const avgWin = wins.length > 0 ? wins.reduce((acc, t) => acc + t.pnl, 0.0) / wins.length : 0.0;
      const avgLoss = losses.length > 0 ? Math.abs(losses.reduce((acc, t) => acc + t.pnl, 0.0) / losses.length) : 0.0;
      const payoff = avgLoss > 0 ? (avgWin / avgLoss) : 0.0;

      // Render KPIs (use real journal.csv equity/return/MDD/fees when JW mode is active)
      if (jwModeActive && currentJournalRows.length > 0) {{
        const jEqs = currentJournalRows.map(r => parseFloat(r["총평가($)"]) || 0);
        const jStartEq = jEqs[0] || capital;
        const jEndEq = jEqs[jEqs.length - 1] || jStartEq;
        const jProfit = jEndEq - jStartEq;
        const jRet = jStartEq > 0 ? (jProfit / jStartEq) * 100.0 : 0.0;
        const jFees = currentJournalRows.reduce((s, r) => s + (parseFloat(r["수수료($)"]) || 0), 0);
        let jPk = 0, jMdd = 0;
        for (const eq of jEqs) {{
          if (eq > jPk) jPk = eq;
          if (jPk > 0) jMdd = Math.min(jMdd, ((eq - jPk) / jPk) * 100.0);
        }}
        const jDays = currentJournalRows.length;
        const jCagr = jDays > 1 && jStartEq > 0 ? (Math.pow(jEndEq / jStartEq, 365.25 / Math.max(1, jDays)) - 1.0) * 100.0 : jRet;
        const jAllTrades = parseRealExecutionsFromJournal();
        document.getElementById("kpiFinalEquity").textContent = `$${{Math.round(jEndEq).toLocaleString()}}`;
        document.getElementById("kpiNetProfit").textContent = `순익 ${{jProfit >= 0 ? '+' : ''}}$${{Math.round(jProfit).toLocaleString()}} (수수료 -$${{jFees.toFixed(2)}})`;
        document.getElementById("kpiTotalReturn").textContent = `${{jRet >= 0 ? '+' : ''}}${{jRet.toFixed(2)}}%`;
        document.getElementById("kpiTotalReturn").className = `text-lg sm:text-xl font-bold font-mono mt-1 ${{jRet >= 0 ? 'text-emerald-700' : 'text-rose-600'}}`;
        document.getElementById("kpiCagr").textContent = jDays > 30 ? `CAGR ${{jCagr >= 0 ? '+' : ''}}${{jCagr.toFixed(1)}}%` : `${{jDays}}일 실전`;
        document.getElementById("kpiSoxlBnh").textContent = `SOXL ${{soxlBnh >= 0 ? '+' : ''}}${{soxlBnh.toFixed(1)}}% · TQQQ ${{tqqqBnh >= 0 ? '+' : ''}}${{tqqqBnh.toFixed(1)}}%`;
        document.getElementById("kpiMDD").textContent = `${{jMdd.toFixed(2)}}%`;
        document.getElementById("kpiSoxlMdd").textContent = `SOXL ${{soxlMdd.toFixed(1)}}% · TQQQ ${{tqqqMdd.toFixed(1)}}%`;
        document.getElementById("kpiTotalTrades").textContent = `실전 체결 ${{jAllTrades.length}}건`;
      }} else {{
        document.getElementById("kpiFinalEquity").textContent = `$${{Math.round(finalEq).toLocaleString()}}`;
        document.getElementById("kpiNetProfit").textContent = `순익 ${{totalProfit >= 0 ? '+' : ''}}$${{Math.round(totalProfit).toLocaleString()}}${{feePct > 0 ? ` (수수료 -$${{Math.round(result.totalFees || 0).toLocaleString()}})` : ""}}`;
        document.getElementById("kpiTotalReturn").textContent = `${{totalRet >= 0 ? '+' : ''}}${{totalRet.toFixed(2)}}%`;
        document.getElementById("kpiTotalReturn").className = `text-lg sm:text-xl font-bold font-mono mt-1 ${{totalRet >= 0 ? 'text-emerald-700' : 'text-rose-600'}}`;
        document.getElementById("kpiCagr").textContent = `CAGR ${{cagr >= 0 ? '+' : ''}}${{cagr.toFixed(1)}}%`;
        document.getElementById("kpiSoxlBnh").textContent = `SOXL ${{soxlBnh >= 0 ? '+' : ''}}${{soxlBnh.toFixed(1)}}% · TQQQ ${{tqqqBnh >= 0 ? '+' : ''}}${{tqqqBnh.toFixed(1)}}%`;
        document.getElementById("kpiMDD").textContent = `${{result.maxDD.toFixed(1)}}%`;
        document.getElementById("kpiSoxlMdd").textContent = `SOXL ${{soxlMdd.toFixed(1)}}% · TQQQ ${{tqqqMdd.toFixed(1)}}%`;
        document.getElementById("kpiTotalTrades").textContent = `총 ${{currentTrades.length}}회 (과열익절 ${{result.overheatTrims}}회 / 바닥보호 ${{result.reversionGateBlocks}}회)`;
      }}

      document.getElementById("kpiRealizedPnL").textContent = `${{totRealized >= 0 ? '+' : ''}}$${{Math.round(totRealized).toLocaleString()}}`;
      document.getElementById("kpiSellTradesCount").textContent = `매도 ${{sellTrades.length}}건 (익절 ${{wins.length}} / 손절 ${{losses.length}})`;

      document.getElementById("kpiWinRate").textContent = `${{winRate.toFixed(1)}}%`;
      document.getElementById("kpiPayoff").textContent = `손익비: ${{payoff.toFixed(2)}}x`;

      document.getElementById("kpiCycles").textContent = `${{result.cycles}}회`;

      document.getElementById("countSellTrades").textContent = sellTrades.length;
      document.getElementById("countAllTrades").textContent = currentTrades.length;
      document.getElementById("countDailyRows").textContent = currentDaily.length;

      renderCharts(subBars, capital);
      renderTables();
    }}

    // -------------------------------------------------------------
    // Charts Rendering
    // -------------------------------------------------------------
    function renderCharts(subBars, capital) {{
      const MAX_PTS = 500;
      const n = currentDaily.length;
      const step = n > MAX_PTS ? Math.ceil(n / MAX_PTS) : 1;
      const idxs = [];
      for (let i = 0; i < n; i += step) idxs.push(i);
      if (n > 0 && idxs[idxs.length - 1] !== n - 1) idxs.push(n - 1);

      const sampledDaily = idxs.map(i => currentDaily[i]);
      const sampledBars = idxs.map(i => subBars[i]);

      const labels = sampledDaily.map(d => d.date);
      const stratEquity = sampledDaily.map(d => d.equity);
      const jMap = new Map(currentJournalRows.map(r => [r["일자"], parseFloat(r["총평가($)"]) || null]));
      const jEquity = labels.map(dt => jMap.has(dt) ? jMap.get(dt) : null);
      const hasRealOverlay = jwModeActive && currentJournalRows.length > 0;
      
      const soxl0 = subBars[0][1];
      const bnhEquity = sampledBars.map(b => (b[1] / soxl0) * capital);
      const tqqq0 = subBars[0][6];
      const tqqqEquity = sampledBars.map(b => (b[6] / tqqq0) * capital);

      // 1. Equity Curve
      const ctxEq = document.getElementById("chartEquity").getContext("2d");
      if (chartEquityInstance) chartEquityInstance.destroy();

      chartEquityInstance = new Chart(ctxEq, {{
        type: "line",
        data: {{
          labels: labels,
          datasets: [
            {{
              label: "JW 퀀트 전략 ($)",
              data: stratEquity,
              borderColor: "#ec4899",
              backgroundColor: "rgba(236, 72, 153, 0.1)",
              borderWidth: 2,
              fill: true,
              pointRadius: 0,
              tension: 0
            }},
            {{
              label: "TQQQ 단순보유 ($)",
              data: tqqqEquity,
              borderColor: "#0ea5e9",
              borderWidth: 1.5,
              borderDash: [5, 3],
              pointRadius: 0,
              tension: 0
            }},
            {{
              label: "SOXL 단순보유 ($)",
              data: bnhEquity,
              borderColor: "#f59e0b",
              borderWidth: 1.5,
              borderDash: [4, 4],
              pointRadius: 0,
              tension: 0
            }},
            ...(hasRealOverlay ? [{{
              label: "JW 실전 계좌 ($)",
              data: jEquity,
              borderColor: "#10b981",
              backgroundColor: "#10b981",
              borderWidth: 2.5,
              pointRadius: 3,
              spanGaps: true,
              tension: 0
            }}] : [])
          ]
        }},
        options: {{
          animation: false,
          responsive: true,
          maintainAspectRatio: false,
          interaction: {{ mode: "index", intersect: false }},
          plugins: {{
            legend: {{ display: false }},
            tooltip: {{
              backgroundColor: "rgba(255, 255, 255, 0.96)",
              titleColor: "#4a3728",
              bodyColor: "#4a3728",
              borderColor: "#fbcfe8",
              borderWidth: 1.5,
              callbacks: {{
                label: (ctx) => `${{ctx.dataset.label}}: $${{Math.round(ctx.parsed.y).toLocaleString()}}`
              }}
            }}
          }},
          scales: {{
            x: {{ grid: {{ display: false }}, ticks: {{ maxTicksLimit: 8, color: "#92400e", font: {{ size: 10 }} }} }},
            y: {{ type: equityLogScale ? "logarithmic" : "linear", grid: {{ color: "rgba(244, 114, 182, 0.12)" }}, ticks: {{ color: "#92400e", font: {{ size: 10 }}, callback: (v) => `$${{Number(v).toLocaleString()}}` }} }}
          }}
        }}
      }});

      // 2. Asset Allocation Breakdown Chart
      const ctxAlloc = document.getElementById("chartAllocation").getContext("2d");
      if (chartAllocInstance) chartAllocInstance.destroy();

      const cashPct = sampledDaily.map(d => (d.cash / d.equity) * 100.0);
      const anchorPct = sampledDaily.map(d => ((d.anchorQty * (d.tqqqClose || d.close)) / d.equity) * 100.0);
      const gridPct = sampledDaily.map(d => ((d.totHolding * d.close) / d.equity) * 100.0);

      chartAllocInstance = new Chart(ctxAlloc, {{
        type: "line",
        data: {{
          labels: labels,
          datasets: [
            {{ label: "현금 비중 (%)", data: cashPct, borderColor: "#10b981", backgroundColor: "rgba(16, 185, 129, 0.2)", fill: true, pointRadius: 0, tension: 0 }},
            {{ label: "TQQQ 코어 (%)", data: anchorPct, borderColor: "#0ea5e9", backgroundColor: "rgba(14, 165, 233, 0.2)", fill: true, pointRadius: 0, tension: 0 }},
            {{ label: "SOXL 그리드 (%)", data: gridPct, borderColor: "#ec4899", backgroundColor: "rgba(236, 72, 153, 0.2)", fill: true, pointRadius: 0, tension: 0 }}
          ]
        }},
        options: {{
          animation: false,
          responsive: true,
          maintainAspectRatio: false,
          interaction: {{ mode: "index", intersect: false }},
          plugins: {{
            legend: {{ labels: {{ color: "#6b5344", font: {{ size: 10 }} }} }},
            tooltip: {{
              backgroundColor: "rgba(255, 255, 255, 0.96)",
              titleColor: "#4a3728",
              bodyColor: "#4a3728",
              borderColor: "#fbcfe8",
              borderWidth: 1.5,
              callbacks: {{ label: (ctx) => `${{ctx.dataset.label}}: ${{ctx.parsed.y.toFixed(1)}}%` }}
            }}
          }},
          scales: {{
            x: {{ grid: {{ display: false }}, ticks: {{ maxTicksLimit: 6, color: "#92400e", font: {{ size: 10 }} }} }},
            y: {{ stacked: true, max: 100, min: 0, grid: {{ color: "rgba(244, 114, 182, 0.12)" }}, ticks: {{ color: "#92400e", callback: (v) => `${{v}}%` }} }}
          }}
        }}
      }});
    }}

    // -------------------------------------------------------------
    // Tables Rendering
    // -------------------------------------------------------------
    function posBadgeHtml(type, reason = "") {{
      if (reason && reason.includes("과열")) {{
        return `<span class="px-2 py-0.5 rounded-full text-[10px] bg-amber-100 text-amber-800 border border-amber-200 font-bold">🔥 과열익절</span>`;
      }}
      if (type === "TQQQ") {{
        return `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-sky-100 text-sky-800 border border-sky-200">TQQQ</span>`;
      }}
      if (type === "SOXL코어") {{
        return `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-100 text-indigo-800 border border-indigo-200">SOXL코어</span>`;
      }}
      return `<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-pink-100 text-pink-800 border border-pink-200">${{type}}</span>`;
    }}

    function loadMoreFooterRow(tabIdx, shown, total, colspan) {{
      if (shown >= total) return "";
      return `
        <tr class="bg-pink-50/60">
          <td colspan="${{colspan}}" class="py-3 px-4 text-center">
            <span class="text-[11px] text-amber-800/80 mr-3">표시 중: <b>${{shown.toLocaleString()}}</b> / ${{total.toLocaleString()}}행</span>
            <button type="button" onclick="loadMoreRows(${{tabIdx}}, false)" class="px-3 py-1 rounded-full text-[11px] font-bold bg-pink-500 text-white hover:bg-pink-600 transition mr-2">+ ${{Math.min(TABLE_STEP, total - shown).toLocaleString()}}행 더 보기</button>
            <button type="button" onclick="loadMoreRows(${{tabIdx}}, true)" class="px-3 py-1 rounded-full text-[11px] font-bold bg-white text-pink-600 border border-pink-200 hover:bg-pink-50 transition">전체 보기</button>
          </td>
        </tr>
      `;
    }}

    function inferRealTradeReason(dateStr, sym, side, qty, price) {{
      // 1. Exact/closest rule match from backtest trades on same date & side
      const matches = (currentTrades || []).filter(t => {{
        if (t.date !== dateStr || t.side !== side) return false;
        if (sym === "TQQQ") return t.type === "TQQQ";
        return t.type === "GRID" || t.type === "SOXL코어";
      }});
      if (matches.length === 1) return matches[0].reason;
      if (matches.length > 1) {{
        const qtyHit = matches.find(t => t.qty === qty);
        if (qtyHit) return qtyHit.reason;
        matches.sort((a, b) => Math.abs(a.price - price) - Math.abs(b.price - price));
        return matches[0].reason;
      }}
      // 2. Fallback rule label when date isn't in current backtest slice
      if (sym === "TQQQ") return side === "BUY" ? "TQQQ 코어/파킹 매수" : "TQQQ 비중 축소";
      return side === "BUY" ? "SOXL 분할 LOC 매수" : "SOXL 별률/목표 매도";
    }}

    function parseRealExecutionsFromJournal() {{
      const out = [];
      for (const r of currentJournalRows) {{
        const raw = String(r["당일_체결내역"] || "");
        if (!raw || raw === "체결없음") continue;
        const yr = String(r["일자"] || "").slice(0, 4) || "2026";
        for (const part of raw.split("/")) {{
          const m = part.trim().match(/\[(\d{{2}}-\d{{2}})\]\s+(\S+)\s+(매수|매도)\s+(\d+)주@\$([\d.]+)/);
          if (!m) continue;
          const dateStr = `${{yr}}-${{m[1]}}`;
          const sym = m[2].toUpperCase();
          const side = m[3] === "매수" ? "BUY" : "SELL";
          const qty = parseInt(m[4], 10);
          const price = parseFloat(m[5]);
          out.push({{
            date: dateStr,
            type: sym,
            side: side,
            qty: qty,
            price: price,
            reason: inferRealTradeReason(dateStr, sym, side, qty, price)
          }});
        }}
      }}
      return out;
    }}

    function renderTables() {{
      tableLimits[1] = DEFAULT_TABLE_LIMIT;
      tableLimits[2] = DEFAULT_TABLE_LIMIT;
      tableLimits[3] = DEFAULT_TABLE_LIMIT;
      const assetFilter = document.getElementById("inTableAssetFilter")?.value || "ALL";
      const matchAsset = (t) => assetFilter === "ALL" || t.type === assetFilter;
      if (jwModeActive && currentJournalRows.length > 0) {{
        const realAll = parseRealExecutionsFromJournal().filter(matchAsset);
        document.getElementById("countSellTrades").textContent = realAll.filter(t => t.side === "SELL").length.toLocaleString();
        document.getElementById("countAllTrades").textContent = realAll.length.toLocaleString();
        const cntD = document.getElementById("countDailyRows");
        if (cntD) cntD.textContent = currentJournalRows.length.toLocaleString();
      }} else {{
        document.getElementById("countSellTrades").textContent = currentTrades.filter(t => t.side === "SELL" && matchAsset(t)).length.toLocaleString();
        document.getElementById("countAllTrades").textContent = currentTrades.filter(matchAsset).length.toLocaleString();
      }}
      renderActiveTable();
    }}

    function renderActiveTable() {{
      const assetFilter = document.getElementById("inTableAssetFilter")?.value || "ALL";
      const matchAsset = (t) => assetFilter === "ALL" || t.type === assetFilter;

      if (currentActiveTab === 1) {{
        let sellTrades = currentTrades.filter(t => t.side === "SELL" && matchAsset(t));
        const total = sellTrades.length;
        if (sortNewestFirst) sellTrades = [...sellTrades].reverse();
        const limit = tableLimits[1] || DEFAULT_TABLE_LIMIT;
        const slice = sellTrades.slice(0, limit);
        const tbodySell = document.getElementById("tbodySellTrades");
        tbodySell.innerHTML = slice.map((t, idx) => {{
          const isWin = t.pnl >= 0;
          const rowNo = sortNewestFirst ? total - idx : idx + 1;
          return `
            <tr class="hover:bg-pink-50/50 transition">
              <td class="py-2 px-3 text-amber-800/60">${{rowNo}}</td>
              <td class="py-2 px-3 text-[#4a3728] whitespace-nowrap">${{t.date}}</td>
              <td class="py-2 px-3 whitespace-nowrap">${{posBadgeHtml(t.type, t.reason)}}</td>
              <td class="py-2 px-3 text-right font-medium">${{t.qty}}주</td>
              <td class="py-2 px-3 text-right text-[#6b5344]">$${{t.costBasis.toFixed(2)}}</td>
              <td class="py-2 px-3 text-right text-[#4a3728]">$${{t.price.toFixed(2)}}</td>
              <td class="py-2 px-3 text-right font-bold ${{isWin ? 'text-emerald-700' : 'text-rose-600'}}">${{isWin ? '+' : ''}}$${{t.pnl.toFixed(2)}}</td>
              <td class="py-2 px-3 text-right font-bold ${{isWin ? 'text-emerald-700' : 'text-rose-600'}}">${{isWin ? '+' : ''}}$${{t.retPct.toFixed(1)}}%</td>
              <td class="py-2 px-3 text-right text-[#6b5344]">$${{Math.round(t.cumPnL).toLocaleString()}}</td>
              <td class="py-2 px-3 text-amber-800/70 text-[11px]">${{t.reason}}</td>
            </tr>
          `;
        }}).join("") + loadMoreFooterRow(1, slice.length, total, 10);
      }} else if (currentActiveTab === 2) {{
        let allTrades = (jwModeActive && currentJournalRows.length > 0)
          ? parseRealExecutionsFromJournal().filter(matchAsset)
          : currentTrades.filter(matchAsset);
        const total = allTrades.length;
        if (sortNewestFirst) allTrades = [...allTrades].reverse();
        const limit = tableLimits[2] || DEFAULT_TABLE_LIMIT;
        const slice = allTrades.slice(0, limit);
        const tbodyAll = document.getElementById("tbodyAllTrades");
        tbodyAll.innerHTML = slice.map((t, idx) => {{
          const isBuy = t.side === "BUY";
          const rowNo = sortNewestFirst ? total - idx : idx + 1;
          return `
            <tr class="hover:bg-pink-50/50 transition">
              <td class="py-2 px-3 text-amber-800/60">${{rowNo}}</td>
              <td class="py-2 px-3 text-[#4a3728] whitespace-nowrap">${{t.date}}</td>
              <td class="py-2 px-3 whitespace-nowrap">${{posBadgeHtml(t.type)}}</td>
              <td class="py-2 px-3"><span class="font-bold ${{isBuy ? 'text-sky-700' : 'text-pink-600'}}">${{isBuy ? '매수' : '매도'}}</span></td>
              <td class="py-2 px-3 text-right font-medium">${{t.qty}}주</td>
              <td class="py-2 px-3 text-right text-[#4a3728]">$${{t.price.toFixed(2)}}</td>
              <td class="py-2 px-3 text-right text-[#6b5344]">$${{Math.round(t.qty * t.price).toLocaleString()}}</td>
              <td class="py-2 px-3 text-amber-800/70 text-[11px]">${{t.reason}}</td>
            </tr>
          `;
        }}).join("") + loadMoreFooterRow(2, slice.length, total, 8);
      }} else if (currentActiveTab === 3) {{
        if (jwModeActive && currentJournalRows.length > 0) {{
          const jDelta = new Map();
          const jDdMap = new Map();
          let jPeak = 0;
          for (let idx = 0; idx < currentJournalRows.length; idx++) {{
            const eqNow = parseFloat(currentJournalRows[idx]["총평가($)"]) || 0;
            if (eqNow > jPeak) jPeak = eqNow;
            jDdMap.set(currentJournalRows[idx]["일자"], jPeak > 0 ? ((eqNow - jPeak) / jPeak) * 100.0 : 0.0);
            const cNow = parseFloat(currentJournalRows[idx]["USD_추정잔고"]) || 0;
            const cPrev = idx > 0 ? (parseFloat(currentJournalRows[idx - 1]["USD_추정잔고"]) || 0) : cNow;
            jDelta.set(currentJournalRows[idx]["일자"], cNow - cPrev);
          }}
          const jRows = sortNewestFirst ? [...currentJournalRows].reverse() : currentJournalRows;
          document.getElementById("tbodyDaily").innerHTML = jRows.map(r => {{
            const sQty = parseInt(r["SOXL_수량"] || 0, 10);
            const sAvg = parseFloat(r["SOXL_평단"] || 0);
            const sPrc = parseFloat(r["SOXL_현재가"] || 0);
            const tQty = parseInt(r["TQQQ_수량"] || 0, 10);
            const cash = parseFloat(r["USD_추정잔고"] || 0);
            const eq = parseFloat(r["총평가($)"] || 0);
            const retVsAvg = sAvg > 0 && sPrc > 0 ? ((sPrc - sAvg) / sAvg) * 100 : 0;
            const retSign = retVsAvg >= 0 ? '+' : '';
            const cashPctVal = eq > 0 ? (cash / eq) * 100 : 0;
            const cd = Math.round(jDelta.get(r["일자"]) || 0);
            const cdHtml = cd === 0
              ? `<span class="text-[10px] text-amber-800/40 block">-</span>`
              : `<span class="text-[10px] font-bold block ${{cd > 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{cd > 0 ? '+' : '-'}}$${{Math.abs(cd).toLocaleString()}}</span>`;
            return `
              <tr class="hover:bg-emerald-50/40 transition">
                <td class="py-2 px-3 text-[#4a3728] whitespace-nowrap">${{r["일자"]}} <span class="text-[9px] px-1 rounded bg-emerald-100 text-emerald-700 font-bold">실전</span></td>
                <td class="py-2 px-3 text-right text-[#4a3728] font-medium">$${{sPrc.toFixed(2)}}</td>
                <td class="py-2 px-3 text-right text-sky-700">${{tQty}}주</td>
                <td class="py-2 px-3 text-right text-pink-600">${{sQty}}주</td>
                <td class="py-2 px-3 text-right font-bold">${{sQty}}주</td>
                <td class="py-2 px-3 text-right text-[#6b5344]">${{sAvg > 0 ? '$' + sAvg.toFixed(2) : '-'}}</td>
                <td class="py-2 px-3 text-right font-bold ${{retVsAvg >= 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{sAvg > 0 ? retSign + retVsAvg.toFixed(1) + '%' : '-'}}</td>
                <td class="py-2 px-3 text-right text-[#6b5344]">$${{Math.round(cash).toLocaleString()}}${{cdHtml}}</td>
                <td class="py-2 px-3 text-right text-[#6b5344]">${{cashPctVal.toFixed(1)}}%</td>
                <td class="py-2 px-3 text-right font-bold text-[#4a3728]">$${{Math.round(eq).toLocaleString()}}</td>
                <td class="py-2 px-3 text-right text-rose-600">${{(jDdMap.get(r["일자"]) || 0).toFixed(2)}}%</td>
              </tr>
            `;
          }}).join("");
          return;
        }}
        const cashDeltaMap = new Map();
        for (let idx = 0; idx < currentDaily.length; idx++) {{
          const prevCash = idx > 0 ? currentDaily[idx - 1].cash : currentCapital;
          cashDeltaMap.set(currentDaily[idx].date, currentDaily[idx].cash - prevCash);
        }}
        const dailyList = sortNewestFirst ? [...currentDaily].reverse() : currentDaily;
        const total = dailyList.length;
        const limit = tableLimits[3] || DEFAULT_TABLE_LIMIT;
        const slice = dailyList.slice(0, limit);
        const tbodyDaily = document.getElementById("tbodyDaily");
        tbodyDaily.innerHTML = slice.map(d => {{
          const retSign = d.retVsAvg >= 0 ? '+' : '';
          const cashPctVal = d.equity > 0 ? (d.cash / d.equity) * 100.0 : 0.0;
          const cDelta = Math.round(cashDeltaMap.get(d.date) || 0);
          const cDeltaHtml = cDelta === 0
            ? `<span class="text-[10px] text-amber-800/40 block">-</span>`
            : `<span class="text-[10px] font-bold block ${{cDelta > 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{cDelta > 0 ? '+' : '-'}}$${{Math.abs(cDelta).toLocaleString()}}</span>`;
          const cashGuardHtml = d.isBubble
            ? `<span class="px-1.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-200 whitespace-nowrap">🛡️ ${{cashPctVal.toFixed(1)}}%</span>`
            : `<span class="text-[#6b5344]">${{cashPctVal.toFixed(1)}}%</span>`;
          return `
            <tr class="hover:bg-pink-50/50 transition">
              <td class="py-2 px-3 text-[#4a3728] whitespace-nowrap">${{d.date}}</td>
              <td class="py-2 px-3 text-right text-[#4a3728] font-medium">$${{d.close.toFixed(2)}}</td>
              <td class="py-2 px-3 text-right text-sky-700">${{d.anchorQty}}주</td>
              <td class="py-2 px-3 text-right text-pink-600">${{d.gridQty}}주</td>
              <td class="py-2 px-3 text-right font-bold">${{d.totHolding}}주</td>
              <td class="py-2 px-3 text-right text-[#6b5344]">${{d.totAvg > 0 ? '$' + d.totAvg.toFixed(2) : '-'}}</td>
              <td class="py-2 px-3 text-right font-bold ${{d.retVsAvg >= 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{d.totAvg > 0 ? retSign + d.retVsAvg.toFixed(1) + '%' : '-'}}</td>
              <td class="py-2 px-3 text-right text-[#6b5344]">$${{Math.round(d.cash).toLocaleString()}}${{cDeltaHtml}}</td>
              <td class="py-2 px-3 text-right">${{cashGuardHtml}}</td>
              <td class="py-2 px-3 text-right font-bold text-[#4a3728]">$${{Math.round(d.equity).toLocaleString()}}</td>
              <td class="py-2 px-3 text-right text-rose-600">${{d.dd.toFixed(1)}}%</td>
            </tr>
          `;
        }}).join("") + loadMoreFooterRow(3, slice.length, total, 11);
      }} else if (currentActiveTab === 4) {{
        buildMonthlyMatrix();
      }}
    }}

    function buildMonthlyMatrix() {{
      const months = {{}};
      for (let d of currentDaily) {{
        const m = d.date.substring(0, 7);
        if (!months[m]) months[m] = [];
        months[m].push(d);
      }}

      const capital = parseFloat(document.getElementById("inCapital").value) || 10000.0;
      const tbodyMonthly = document.getElementById("tbodyMonthly");
      let html = "";
      const keys = Object.keys(months).sort();
      if (sortNewestFirst) keys.reverse();

      for (let m of keys) {{
        const arr = months[m];
        const first = arr[0];
        const last = arr[arr.length - 1];
        
        const soxlMRet = ((last.close - first.close) / first.close) * 100.0;
        const eqStart = first.equity;
        const eqEnd = last.equity;
        const mRet = ((eqEnd - eqStart) / eqStart) * 100.0;
        const cumRet = ((eqEnd - capital) / capital) * 100.0;

        html += `
          <tr class="hover:bg-pink-50/50 transition">
            <td class="py-2 px-3 font-bold text-[#4a3728]">${{m}}</td>
            <td class="py-2 px-3 text-right text-[#4a3728] font-medium">$${{last.close.toFixed(2)}}</td>
            <td class="py-2 px-3 text-right font-medium ${{soxlMRet >= 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{soxlMRet >= 0 ? '+' : ''}}${{soxlMRet.toFixed(1)}}%</td>
            <td class="py-2 px-3 text-right font-bold text-[#4a3728]">$${{Math.round(eqEnd).toLocaleString()}}</td>
            <td class="py-2 px-3 text-right font-bold ${{mRet >= 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{mRet >= 0 ? '+' : ''}}${{mRet.toFixed(2)}}%</td>
            <td class="py-2 px-3 text-right font-bold ${{cumRet >= 0 ? 'text-emerald-700' : 'text-rose-600'}}">${{cumRet >= 0 ? '+' : ''}}${{cumRet.toFixed(1)}}%</td>
            <td class="py-2 px-3 text-right text-[#6b5344]">$${{Math.round(last.cash).toLocaleString()}}</td>
            <td class="py-2 px-3 text-right font-medium text-[#4a3728]">${{last.totHolding}}주</td>
          </tr>
        `;
      }}
      tbodyMonthly.innerHTML = html;
    }}

    function exportCurrentTableCsv() {{
      const sDate = document.getElementById("inStartDate").value;
      const eDate = document.getElementById("inEndDate").value;
      let csv = "";
      let fname = `JW_Quant_${{sDate}}_${{eDate}}.csv`;
      if (currentActiveTab === 1) {{
        const rows = currentTrades.filter(t => t.side === "SELL");
        csv = "번호,체결일자,포지션,수량,매수평단,매도단가,실현손익,체결수익률,누적실현순익,매매사유\\n";
        rows.forEach((t, idx) => {{
          csv += `${{idx + 1}},${{t.date}},${{t.type}},${{t.qty}},${{t.costBasis.toFixed(2)}},${{t.price.toFixed(2)}},${{t.pnl.toFixed(2)}},${{t.retPct.toFixed(2)}}%,${{t.cumPnL.toFixed(2)}},"${{t.reason}}"\\n`;
        }});
        fname = `JW_Quant_Sells_${{sDate}}_${{eDate}}.csv`;
      }} else if (currentActiveTab === 2) {{
        csv = "번호,체결일자,포지션,구분,수량,체결단가,거래금액,체결사유\\n";
        currentTrades.forEach((t, idx) => {{
          csv += `${{idx + 1}},${{t.date}},${{t.type}},${{t.side}},${{t.qty}},${{t.price.toFixed(2)}},${{(t.qty * t.price).toFixed(2)}},"${{t.reason}}"\\n`;
        }});
        fname = `JW_Quant_AllTrades_${{sDate}}_${{eDate}}.csv`;
      }} else {{
        csv = "일자,SOXL종가,TQQQ종가,TQQQ수량,그리드수량,SOXL총수량,통합평단,현금잔고,총평가액,MDD\\n";
        currentDaily.forEach(d => {{
          csv += `${{d.date}},${{d.close.toFixed(2)}},${{(d.tqqqClose || 0).toFixed(2)}},${{d.anchorQty}},${{d.gridQty}},${{d.totHolding}},${{d.totAvg.toFixed(2)}},${{d.cash.toFixed(2)}},${{d.equity.toFixed(2)}},${{d.dd.toFixed(2)}}%\\n`;
        }});
        fname = `JW_Quant_Daily_${{sDate}}_${{eDate}}.csv`;
      }}
      const blob = new Blob(["\\uFEFF" + csv], {{ type: "text/csv;charset=utf-8;" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = fname;
      a.click();
    }}
  </script>
</body>
</html>"""

    target_path = Path("quantum_dashboard.html")
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Generated {target_path} successfully ({len(html_content)} bytes).")

if __name__ == "__main__":
    main()
