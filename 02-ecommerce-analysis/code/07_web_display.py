import pandas as pd
from flask import Flask, render_template_string, send_file
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import *

app = Flask(__name__)

# ── 数据读取 ──────────────────────────────────────────────

def read_csv_safe(filepath):
    """安全读取 CSV，返回 DataFrame 或 None"""
    if os.path.exists(filepath):
        try:
            return pd.read_csv(filepath, encoding="utf-8-sig")
        except Exception as e:
            print(f"读取 CSV 失败：{filepath}, 错误：{e}")
    return None

def df_to_table_html(df):
    """DataFrame 转 HTML 表格，带 data-* 属性便于前端搜索"""
    if df is None:
        return '<p class="empty-msg">数据未生成，请先运行对应分析脚本</p>'
    rows = ""
    for _, row in df.iterrows():
        cells = "".join(f'<td>{v}</td>' for v in row)
        rows += f"<tr>{cells}</tr>\n"
    headers = "".join(f"<th>{c}</th>" for c in df.columns)
    return f'''<table class="data-table">
        <thead><tr>{headers}</tr></thead>
        <tbody>{rows}</tbody></table>'''

# ── 读取所有数据 ──────────────────────────────────────────

tables_path = get_tables_path()
figures_path = get_figures_path()
html_path = get_html_path()

funnel_df = read_csv_safe(os.path.join(tables_path, "转化漏斗分析结果.csv"))
rfm_df = read_csv_safe(os.path.join(tables_path, "RFM 用户分层统计.csv"))
rfm_detail_df = read_csv_safe(os.path.join(tables_path, "RFM 用户分层详细数据.csv"))
repeat_df = read_csv_safe(os.path.join(tables_path, "复购率统计.csv"))
user_img_df = read_csv_safe(os.path.join(tables_path, "用户活跃度画像.csv"))

# ── 提取 KPI 数值 ────────────────────────────────────────

def get_kpis():
    kpis = {}
    if funnel_df is not None and len(funnel_df) > 0:
        buy_row = funnel_df[funnel_df["转化环节"] == "购买"]
        if not buy_row.empty:
            kpis["buy_users"] = int(buy_row.iloc[0]["去重用户数"])
            kpis["overall_rate"] = buy_row.iloc[0].get("整体转化率（%）", "2.15%")
        pv_row = funnel_df[funnel_df["转化环节"] == "浏览"]
        if not pv_row.empty:
            kpis["pv_users"] = int(pv_row.iloc[0]["去重用户数"])
    if repeat_df is not None and len(repeat_df) > 0:
        kpis["repeat_rate"] = float(repeat_df.iloc[0].get("复购率 (%)", 0))
        kpis["repeat_buyers"] = int(repeat_df.iloc[0].get("复购用户数", 0))
    if rfm_df is not None:
        kpis["vip_count"] = int(rfm_df[rfm_df["用户分层"].str.contains("重要价值", na=False)]["用户数量"].sum()) if not rfm_df.empty else 0
    if user_img_df is not None:
        high = user_img_df[user_img_df["用户分层"] == "高活跃"]
        kpis["high_active"] = int(high.iloc[0]["用户数"]) if not high.empty else 0
    return kpis

# ── HTML 模板 ─────────────────────────────────────────────

html_template = """
<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>电商用户行为分析</title>
    <style>
        :root {
            --bg: #f7f7f5;
            --card-bg: #fff;
            --text: #1b1b1f;
            --text-2: #6b6b76;
            --text-3: #9a9aaa;
            --border: #e8e8e6;
            --border-2: #d4d4d2;
            --accent: #2b6cb0;
            --accent-light: #ebf2fa;
            --green: #2d7a4f;
            --green-bg: #ecfdf5;
            --amber: #a16207;
            --amber-bg: #fffbeb;
            --sidebar-bg: #1b1b1f;
            --sidebar-hover: #2a2a2e;
            --sidebar-active-bg: #35353a;
            --radius: 6px;
        }
        [data-theme="dark"] {
            --bg: #141414;
            --card-bg: #1e1e1e;
            --text: #e4e4e7;
            --text-2: #a1a1aa;
            --text-3: #71717a;
            --border: #2e2e2e;
            --border-2: #3f3f3f;
            --accent: #6da0d4;
            --accent-light: #1a2735;
            --green: #4ade80;
            --green-bg: #132a1e;
            --amber: #fbbf24;
            --amber-bg: #2a2200;
            --sidebar-bg: #0e0e0e;
            --sidebar-hover: #1a1a1a;
            --sidebar-active-bg: #252525;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
                         'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.55;
            display: flex;
            min-height: 100vh;
            -webkit-font-smoothing: antialiased;
        }

        /* ── 侧边栏 ── */
        .sidebar {
            width: 220px;
            background: var(--sidebar-bg);
            padding: 20px 0;
            position: fixed;
            top: 0; left: 0; bottom: 0;
            z-index: 100;
            display: flex;
            flex-direction: column;
            border-right: 1px solid rgba(255,255,255,0.06);
        }
        .sidebar-brand {
            padding: 0 20px 20px;
            border-bottom: 1px solid rgba(255,255,255,0.06);
            margin-bottom: 12px;
        }
        .sidebar-brand h2 {
            font-size: 0.95rem;
            font-weight: 600;
            color: #fff;
        }
        .sidebar-brand p {
            font-size: 0.7rem;
            color: #777;
            margin-top: 2px;
        }
        .nav-list { list-style: none; flex: 1; padding: 8px 0; }
        .nav-item {
            padding: 9px 20px;
            cursor: pointer;
            font-size: 0.84rem;
            color: #888;
            border-left: 2px solid transparent;
            transition: color 0.15s, background 0.15s;
        }
        .nav-item:hover { color: #ccc; background: var(--sidebar-hover); }
        .nav-item.active {
            color: #fff;
            background: var(--sidebar-active-bg);
            border-left-color: var(--accent);
            font-weight: 500;
        }
        .sidebar-footer {
            padding: 12px 20px;
            border-top: 1px solid rgba(255,255,255,0.06);
            color: #555;
            font-size: 0.7rem;
        }

        /* ── 主内容区 ── */
        .main {
            margin-left: 220px;
            flex: 1;
            padding: 28px 32px;
            min-width: 0;
        }
        .topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
        }
        .topbar h1 {
            font-size: 1.25rem;
            font-weight: 600;
            letter-spacing: -0.01em;
        }
        .topbar-actions { display: flex; gap: 10px; align-items: center; }

        /* ── 主题切换 ── */
        .theme-toggle {
            width: 40px; height: 22px;
            background: var(--border-2);
            border-radius: 11px;
            cursor: pointer;
            position: relative;
            border: none;
        }
        .theme-toggle::after {
            content: '';
            width: 16px; height: 16px;
            background: #fff;
            border-radius: 50%;
            position: absolute;
            top: 3px; left: 3px;
            transition: transform 0.2s;
        }
        [data-theme="dark"] .theme-toggle { background: #555; }
        [data-theme="dark"] .theme-toggle::after { transform: translateX(18px); }

        /* ── KPI 卡片 ── */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }
        .kpi-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 20px;
        }
        .kpi-label {
            font-size: 0.75rem;
            color: var(--text-3);
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 700;
            line-height: 1.2;
            font-variant-numeric: tabular-nums;
        }
        .kpi-sub {
            font-size: 0.75rem;
            color: var(--text-3);
            margin-top: 4px;
        }

        /* ── 卡片通用 ── */
        .section { display: none; }
        .section.active { display: block; }
        .card-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
            margin-bottom: 16px;
        }
        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            overflow: hidden;
        }
        .card-header {
            padding: 14px 20px;
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .card-title {
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--text);
        }
        .card-body {
            padding: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 300px;
        }
        .card-body img {
            max-width: 100%;
            height: auto;
            cursor: pointer;
        }
        .card-full { grid-column: 1 / -1; }

        /* ── 表格 ── */
        .table-wrap { width: 100%; overflow-x: auto; }
        .data-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.82rem;
        }
        .data-table th {
            background: var(--bg);
            font-weight: 600;
            text-align: left;
            padding: 10px 14px;
            white-space: nowrap;
            cursor: pointer;
            user-select: none;
            color: var(--text-2);
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            border-bottom: 1px solid var(--border);
        }
        .data-table th:hover { color: var(--text); }
        .data-table td {
            padding: 10px 14px;
            border-bottom: 1px solid var(--border);
            color: var(--text);
        }
        .data-table tbody tr:hover { background: var(--accent-light); }
        .search-box {
            padding: 6px 10px;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            background: var(--bg);
            color: var(--text);
            font-size: 0.8rem;
            width: 200px;
            outline: none;
        }
        .search-box:focus { border-color: var(--border-2); }
        .empty-msg {
            color: var(--text-3);
            text-align: center;
            padding: 40px 0;
            font-size: 0.9rem;
        }

        /* ── 图片模态框 ── */
        .modal-overlay {
            display: none;
            position: fixed;
            inset: 0;
            background: rgba(0,0,0,0.7);
            z-index: 1000;
            justify-content: center;
            align-items: center;
            cursor: zoom-out;
        }
        .modal-overlay.show { display: flex; }
        .modal-overlay img {
            max-width: 90vw;
            max-height: 90vh;
            border-radius: 4px;
        }
        .modal-close {
            position: fixed;
            top: 16px; right: 20px;
            color: #ccc;
            font-size: 1.8rem;
            cursor: pointer;
            z-index: 1001;
            background: none;
            border: none;
        }
        .modal-close:hover { color: #fff; }
        .btn-icon {
            background: none;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 4px 10px;
            cursor: pointer;
            color: var(--text-3);
            font-size: 0.75rem;
        }
        .btn-icon:hover { color: var(--text); border-color: var(--border-2); }

        /* ── iframe ── */
        .iframe-wrap {
            width: 100%;
            height: 520px;
            border: none;
            display: block;
        }

        /* ── 移动端 ── */
        .hamburger {
            display: none;
            background: none;
            border: none;
            font-size: 1.3rem;
            cursor: pointer;
            color: var(--text);
        }
        .sidebar-overlay {
            display: none;
            position: fixed;
            inset: 0;
            background: rgba(0,0,0,0.4);
            z-index: 99;
        }
        @media (max-width: 768px) {
            .sidebar { transform: translateX(-100%); }
            .sidebar.open { transform: translateX(0); }
            .sidebar-overlay.show { display: block; }
            .main { margin-left: 0; padding: 16px; }
            .hamburger { display: block; }
            .card-grid { grid-template-columns: 1fr; }
            .kpi-grid { grid-template-columns: repeat(2, 1fr); }
            .search-box { width: 100%; }
        }
        @media (max-width: 480px) {
            .kpi-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>

<!-- 侧边栏 -->
<div class="sidebar-overlay" id="sidebarOverlay"></div>
<nav class="sidebar" id="sidebar">
    <div class="sidebar-brand">
        <h2>电商行为分析</h2>
        <p>User Behavior Analytics</p>
    </div>
    <ul class="nav-list">
        <li class="nav-item active" data-tab="overview">总览</li>
        <li class="nav-item" data-tab="traffic">流量分析</li>
        <li class="nav-item" data-tab="funnel">转化漏斗</li>
        <li class="nav-item" data-tab="rfm">用户分层</li>
        <li class="nav-item" data-tab="profile">用户画像</li>
    </ul>
    <div class="sidebar-footer">
        <span style="font-size:0.75rem;opacity:0.5;">Flask + pyecharts</span>
    </div>
</nav>

<!-- 主内容 -->
<div class="main">
    <div class="topbar">
        <div style="display:flex;align-items:center;gap:12px;">
            <button class="hamburger" id="hamburger">&#9776;</button>
            <h1 id="pageTitle">总览概览</h1>
        </div>
        <div class="topbar-actions">
            <button class="theme-toggle" id="themeToggle" title="切换主题"></button>
        </div>
    </div>

    <!-- ===== 总览 ===== -->
    <div class="section active" id="sec-overview">
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">浏览用户数</div>
                <div class="kpi-value">{{ kpis.pv_users | default(0) | int }}</div>
                <div class="kpi-sub">总浏览去重用户</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">购买转化率</div>
                <div class="kpi-value">{{ kpis.overall_rate | default('N/A') }}</div>
                <div class="kpi-sub">浏览→购买整体转化</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">复购率</div>
                <div class="kpi-value">{{ kpis.repeat_rate | default(0) }}%</div>
                <div class="kpi-sub">{{ kpis.repeat_buyers | default(0) | int }} 人复购</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">高活跃用户</div>
                <div class="kpi-value">{{ kpis.high_active | default(0) | int }}</div>
                <div class="kpi-sub">活跃度 Top 群体</div>
            </div>
        </div>

        <div class="card-grid">
            <div class="card">
                <div class="card-header">
                    <span class="card-title">日流量 PV/UV 趋势</span>
                    <button class="btn-icon" onclick="openModal('/img/pvuv')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/pvuv" alt="日流量 PV/UV 趋势图"
                         onclick="openModal('/img/pvuv')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">24 小时行为分布</span>
                    <button class="btn-icon" onclick="openModal('/img/hour')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/hour" alt="24 小时行为分布图"
                         onclick="openModal('/img/hour')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">热销商品 TOP10</span>
                    <button class="btn-icon" onclick="openModal('/img/hot')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/hot" alt="热销商品 TOP10"
                         onclick="openModal('/img/hot')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">RFM 用户分层</span>
                    <button class="btn-icon" onclick="openModal('/img/rfm')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/rfm" alt="RFM 用户分层饼图"
                         onclick="openModal('/img/rfm')" loading="lazy">
                </div>
            </div>
        </div>
    </div>

    <!-- ===== 流量分析 ===== -->
    <div class="section" id="sec-traffic">
        <div class="card-grid">
            <div class="card">
                <div class="card-header">
                    <span class="card-title">日度 PV/UV 趋势</span>
                    <button class="btn-icon" onclick="openModal('/img/pvuv')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/pvuv" alt="日度 PV/UV 趋势图"
                         onclick="openModal('/img/pvuv')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">24 小时行为分布</span>
                    <button class="btn-icon" onclick="openModal('/img/hour')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/hour" alt="24 小时行为分布图"
                         onclick="openModal('/img/hour')" loading="lazy">
                </div>
            </div>
        </div>
    </div>

    <!-- ===== 转化漏斗 ===== -->
    <div class="section" id="sec-funnel">
        <div class="card-grid">
            <div class="card">
                <div class="card-header">
                    <span class="card-title">转化漏斗图</span>
                    <button class="btn-icon" onclick="openModal('/img/funnel')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/funnel" alt="用户行为转化漏斗"
                         onclick="openModal('/img/funnel')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">漏斗分析明细</span>
                </div>
                <div class="card-body" style="align-items:flex-start;">
                    <div class="table-wrap">{{ funnel_html | safe }}</div>
                </div>
            </div>
            <div class="card card-full">
                <div class="card-header">
                    <span class="card-title">交互式漏斗分析</span>
                </div>
                <div class="card-body" style="padding:0;display:block;">
                    <iframe class="iframe-wrap" id="funnelIframe" height="520"></iframe>
                </div>
            </div>
        </div>
    </div>

    <!-- ===== 用户分层 ===== -->
    <div class="section" id="sec-rfm">
        <div class="card-grid">
            <div class="card">
                <div class="card-header">
                    <span class="card-title">RFM 分层分布</span>
                    <button class="btn-icon" onclick="openModal('/img/rfm')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/rfm" alt="RFM 用户分层饼图"
                         onclick="openModal('/img/rfm')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">RFM 分层统计</span>
                </div>
                <div class="card-body" style="align-items:flex-start;">
                    <div class="table-wrap">{{ rfm_html | safe }}</div>
                </div>
            </div>
            <div class="card card-full">
                <div class="card-header">
                    <span class="card-title">RFM 用户明细</span>
                    <input type="text" class="search-box" placeholder="搜索用户..."
                           oninput="filterTable(this, 'rfm-detail-table')">
                </div>
                <div class="card-body" style="align-items:flex-start;">
                    <div class="table-wrap" id="rfm-detail-table">{{ rfm_detail_html | safe }}</div>
                </div>
            </div>
        </div>
    </div>

    <!-- ===== 用户画像 ===== -->
    <div class="section" id="sec-profile">
        <div class="card-grid">
            <div class="card">
                <div class="card-header">
                    <span class="card-title">热销商品 TOP10</span>
                    <button class="btn-icon" onclick="openModal('/img/hot')">&#128269; 放大</button>
                </div>
                <div class="card-body">
                    <img src="/img/hot" alt="热销商品 TOP10"
                         onclick="openModal('/img/hot')" loading="lazy">
                </div>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">用户活跃度分布</span>
                </div>
                <div class="card-body" style="align-items:flex-start;">
                    <div class="table-wrap">{{ user_img_html | safe }}</div>
                </div>
            </div>
            <div class="card card-full">
                <div class="card-header">
                    <span class="card-title">复购率统计</span>
                </div>
                <div class="card-body" style="align-items:flex-start;">
                    <div class="table-wrap">{{ repeat_html | safe }}</div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- 图片模态框 -->
<div class="modal-overlay" id="modal">
    <button class="modal-close" onclick="closeModal()">&times;</button>
    <img id="modalImg" src="" alt="">
</div>

<script>
// ── Tab 切换 ──
const navItems = document.querySelectorAll('.nav-item');
const sections = document.querySelectorAll('.section');
const pageTitle = document.getElementById('pageTitle');
const titles = {
    overview: '总览概览', traffic: '流量分析',
    funnel: '转化漏斗', rfm: '用户分层', profile: '用户画像'
};

navItems.forEach(item => {
    item.addEventListener('click', () => {
        const tab = item.dataset.tab;
        navItems.forEach(n => n.classList.remove('active'));
        item.classList.add('active');
        sections.forEach(s => s.classList.remove('active'));
        document.getElementById('sec-' + tab).classList.add('active');
        pageTitle.textContent = titles[tab] || '';
        // iframe 需要在可见后才加载，否则高度为 0
        if (tab === 'funnel') {
            const iframe = document.getElementById('funnelIframe');
            if (!iframe.src) iframe.src = '/funnel_html';
        }
        // 移动端自动收起侧边栏
        document.getElementById('sidebar').classList.remove('open');
        document.getElementById('sidebarOverlay').classList.remove('show');
    });
});

// ── 主题切换 ──
const toggle = document.getElementById('themeToggle');
const saved = localStorage.getItem('theme');
if (saved) document.documentElement.dataset.theme = saved;
toggle.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    localStorage.setItem('theme', next);
});

// ── 图片模态框 ──
function openModal(src) {
    document.getElementById('modalImg').src = src;
    document.getElementById('modal').classList.add('show');
    document.body.style.overflow = 'hidden';
}
function closeModal() {
    document.getElementById('modal').classList.remove('show');
    document.body.style.overflow = '';
}
document.getElementById('modal').addEventListener('click', e => {
    if (e.target === e.currentTarget) closeModal();
});
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeModal();
});

// ── 表格搜索 ──
function filterTable(input, wrapId) {
    const q = input.value.toLowerCase();
    const rows = document.querySelector('#' + wrapId + ' tbody');
    if (!rows) return;
    rows.querySelectorAll('tr').forEach(tr => {
        tr.style.display = tr.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
}

// ── 表格排序 ──
document.querySelectorAll('.data-table thead th').forEach((th, idx) => {
    th.addEventListener('click', () => {
        const table = th.closest('table');
        const tbody = table.querySelector('tbody');
        const rows = Array.from(tbody.querySelectorAll('tr'));
        const asc = !th.classList.contains('sorted-asc');
        table.querySelectorAll('th').forEach(h => h.classList.remove('sorted','sorted-asc','sorted-desc'));
        th.classList.add('sorted', asc ? 'sorted-asc' : 'sorted-desc');
        rows.sort((a, b) => {
            const va = a.children[idx]?.textContent.trim() || '';
            const vb = b.children[idx]?.textContent.trim() || '';
            const na = parseFloat(va.replace(/[%%,]/g, ''));
            const nb = parseFloat(vb.replace(/[%%,]/g, ''));
            if (!isNaN(na) && !isNaN(nb)) return asc ? na - nb : nb - na;
            return asc ? va.localeCompare(vb, 'zh') : vb.localeCompare(va, 'zh');
        });
        rows.forEach(r => tbody.appendChild(r));
    });
});

// ── 移动端侧边栏 ──
document.getElementById('hamburger').addEventListener('click', () => {
    document.getElementById('sidebar').classList.add('open');
    document.getElementById('sidebarOverlay').classList.add('show');
});
document.getElementById('sidebarOverlay').addEventListener('click', () => {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('sidebarOverlay').classList.remove('show');
});

</script>
</body>
</html>
"""


@app.route('/')
def index():
    kpis = get_kpis()
    funnel_html = df_to_table_html(funnel_df)
    rfm_html = df_to_table_html(rfm_df)
    rfm_detail_html = df_to_table_html(rfm_detail_df)
    repeat_html = df_to_table_html(repeat_df)
    user_img_html = df_to_table_html(user_img_df)
    return render_template_string(html_template,
        kpis=kpis,
        funnel_html=funnel_html,
        rfm_html=rfm_html,
        rfm_detail_html=rfm_detail_html,
        repeat_html=repeat_html,
        user_img_html=user_img_html)


# ── 图片路由 ─────────────────────────────────────────────

@app.route('/img/pvuv')
def pvuv():
    img_path = os.path.join(figures_path, "日度PV_UV趋势图.png")
    return send_file(img_path, mimetype='image/png') if os.path.exists(img_path) else ("PV/UV图不存在", 404)

@app.route('/img/hour')
def hour():
    img_path = os.path.join(figures_path, "24小时行为分布图.png")
    return send_file(img_path, mimetype='image/png') if os.path.exists(img_path) else ("24小时图不存在", 404)

@app.route('/img/hot')
def hot():
    img_path = os.path.join(figures_path, "热销商品 TOP10.png")
    return send_file(img_path, mimetype='image/png') if os.path.exists(img_path) else ("热销图不存在", 404)

@app.route('/img/funnel')
def funnel_route():
    img_path = os.path.join(figures_path, "用户行为转化漏斗.png")
    return send_file(img_path, mimetype='image/png') if os.path.exists(img_path) else ("漏斗图不存在", 404)

@app.route('/img/rfm')
def rfm_route():
    img_path = os.path.join(figures_path, "RFM 用户分层饼图.png")
    return send_file(img_path, mimetype='image/png') if os.path.exists(img_path) else ("RFM图不存在", 404)

@app.route('/funnel_html')
def funnel_html_route():
    html_file = os.path.join(html_path, "用户行为转化漏斗.html")
    if not os.path.exists(html_file):
        return "漏斗HTML不存在", 404
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    # 把 CDN 地址替换为本地路由，避免外网加载失败
    content = content.replace(
        'https://assets.pyecharts.org/assets/v6/echarts.min.js',
        '/js/echarts.min.js'
    )
    return content, 200, {'Content-Type': 'text/html'}


@app.route('/js/echarts.min.js')
def echarts_js():
    js_file = os.path.join(html_path, "echarts.min.js")
    return send_file(js_file, mimetype='application/javascript') if os.path.exists(js_file) else ("echarts.min.js不存在", 404)


if __name__ == '__main__':
    print(" 大屏已启动：http://127.0.0.1:5000")
    print(f" 图片路径：{figures_path}")
    app.run(debug=True, port=5000)
