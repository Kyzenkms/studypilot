"""Studio Web UI for StudyPilot (Operate-mode dark craft with real design-skill assets)."""

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>StudyPilot — Autonomous Study Studio</title>
<link rel="stylesheet" href="/assets/diagrams/diagram.css">
<style>
  :root {
    --bg: #0f1215;
    --rail: #15181d;
    --surface: #191d23;
    --surface-2: #21262e;
    --card: #191d23;
    --frag: #232832;
    --ink: #edf0f3;
    --text: #edf0f3;
    --muted: #8b95a1;
    --accent: #4fd1b5;
    --accent-ink: #071512;
    --teal: #4fd1b5;
    --teal-dim: rgba(79, 209, 181, 0.13);
    --lime: #9ede8a;
    --lime-dim: rgba(158, 222, 138, 0.14);
    --amber: #f5b963;
    --amber-dim: rgba(245, 185, 99, 0.14);
    --red: #f26d6d;
    --red-dim: rgba(242, 109, 109, 0.14);
    --border: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.16);
    --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    --font: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --font-text: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --mono: ui-monospace, "Cascadia Code", Consolas, monospace;
    scrollbar-color: rgba(255, 255, 255, 0.16) transparent;
    scrollbar-width: thin;
  }

  * { box-sizing: border-box; }
  ::selection { background: rgba(79, 209, 181, 0.28); color: #fff; }
  :focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }

  ::-webkit-scrollbar { width: 7px; height: 7px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.14); border-radius: 99px; border: 1px solid transparent; }
  ::-webkit-scrollbar-thumb:hover { background: rgba(255, 255, 255, 0.26); }

  html, body {
    height: 100%; margin: 0; background: var(--bg); color: var(--text);
    font-family: var(--font); font-size: 14px; line-height: 1.5; -webkit-font-smoothing: antialiased;
  }
  .num, td, th, .budget-val { font-variant-numeric: tabular-nums; }

  /* Crisp Masked SVG Asset Icons */
  .ico {
    display: inline-block; width: 15px; height: 15px; flex: 0 0 auto;
    background-color: currentColor;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center;
    -webkit-mask-size: contain; mask-size: contain;
  }
  .ico-sm { width: 13px; height: 13px; }
  .ico-lg { width: 20px; height: 20px; }
  .asset-img { display: inline-block; width: 20px; height: 20px; flex: 0 0 auto; object-fit: contain; }

  /* Layout Shell (Sidebar Preserved) */
  .shell { display: grid; grid-template-columns: 248px 1fr; min-height: 100vh; }
  @media (max-width: 900px) { .shell { grid-template-columns: 1fr; } .rail { border-right: none; border-bottom: 1px solid var(--border); } }

  .rail {
    background: var(--rail); border-right: 1px solid var(--border);
    padding: 18px 14px; display: flex; flex-direction: column; justify-content: space-between; gap: 18px;
  }
  .brand { display: flex; align-items: center; gap: 10px; padding: 4px 6px 12px; border-bottom: 1px solid var(--border); }
  .brand-name { font-weight: 700; font-size: 15.5px; letter-spacing: -0.02em; }
  .brand-sub { font-size: 11.5px; color: var(--muted); }

  .nav { display: flex; flex-direction: column; gap: 3px; margin-top: 10px; }
  .nav-btn {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; width: 100%;
    background: transparent; border: 1px solid transparent; border-radius: 8px;
    color: var(--muted); padding: 8px 10px; font-size: 13.5px; font-weight: 500; cursor: pointer;
    text-align: left; transition: background-color 140ms ease, color 140ms ease, transform 120ms var(--ease-out);
  }
  .nav-btn:hover { background: var(--surface); color: var(--text); }
  .nav-btn:active { transform: scale(0.98); }
  .nav-btn.active { background: var(--teal-dim); color: var(--teal); border-color: rgba(79, 209, 181, 0.25); font-weight: 600; }
  .nav-left { display: flex; align-items: center; gap: 9px; }
  .nav-count { font-size: 11px; padding: 1px 7px; border-radius: 999px; background: var(--surface-2); color: var(--muted); }
  .nav-btn.active .nav-count { background: rgba(79, 209, 181, 0.2); color: var(--teal); }

  .rail-status { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }
  .status-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
  .pill { display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 999px; border: 1px solid var(--border); background: var(--surface-2); color: var(--text); white-space: nowrap; }
  .pill.ok { color: var(--lime); background: var(--lime-dim); border-color: rgba(158, 222, 138, 0.3); }
  .pill.run { color: var(--teal); background: var(--teal-dim); border-color: rgba(79, 209, 181, 0.3); }
  .pill.warn { color: var(--amber); background: var(--amber-dim); border-color: rgba(245, 185, 99, 0.3); }
  .pill.kill { color: var(--red); background: var(--red-dim); border-color: rgba(242, 109, 109, 0.35); }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
  .bar-track { height: 5px; background: var(--bg); border-radius: 99px; overflow: hidden; margin-top: 6px; }
  .bar-fill { height: 100%; background: var(--teal); width: 0%; transition: width 220ms var(--ease-out); }

  .rail-actions { display: flex; flex-direction: column; gap: 7px; }
  button, .btn-link {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    border-radius: 8px; padding: 8px 13px; font-size: 13px; font-weight: 600;
    cursor: pointer; border: 1px solid transparent; text-decoration: none; font-family: inherit; white-space: nowrap;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, border-color 140ms ease, opacity 140ms ease;
  }
  button:active:not(:disabled), .btn-link:active { transform: scale(0.97); }
  button:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-primary { background: var(--teal); color: #071613; }
  .btn-primary:hover:not(:disabled) { background: #64dec3; }
  .btn-secondary { background: var(--surface-2); color: var(--text); border-color: var(--border); }
  .btn-secondary:hover:not(:disabled) { border-color: var(--border-strong); background: #2a303b; }
  .btn-ghost { background: transparent; color: var(--muted); border-color: var(--border); }
  .btn-ghost:hover:not(:disabled) { color: var(--text); background: var(--surface-2); }
  .btn-danger { background: var(--red); color: #190707; }
  .btn-danger:hover:not(:disabled) { background: #ff7f7f; }
  .btn-sm { padding: 5px 10px; font-size: 12px; border-radius: 7px; }

  /* Main Canvas with atmospheric radial dot grid */
  .main {
    display: flex; flex-direction: column; min-width: 0;
    background-image: radial-gradient(rgba(255, 255, 255, 0.04) 1px, transparent 1px);
    background-size: 22px 22px;
  }
  .topbar {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding: 13px 24px; border-bottom: 1px solid var(--border); background: rgba(15, 18, 21, 0.88);
    backdrop-filter: blur(10px); position: sticky; top: 0; z-index: 20;
  }
  .page-title { font-size: 16px; font-weight: 700; letter-spacing: -0.015em; margin: 0; }
  .metrics-strip { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; font-size: 12.5px; color: var(--muted); }
  .metric-item strong { color: var(--text); font-weight: 600; }
  .metric-item strong.lime { color: var(--lime); }

  .content { padding: 20px 24px 52px; max-width: 1200px; width: 100%; }
  .panel { display: none; }
  .panel.active { display: block; animation: panelFade 160ms var(--ease-out); }
  @keyframes panelFade { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }
  @media (prefers-reduced-motion: reduce) { .panel.active, .toast { animation: none; } * { transition: none !important; } }

  /* Grid helpers */
  .cols-2 { display: grid; grid-template-columns: 1.38fr 0.92fr; gap: 16px; align-items: start; }
  .cols-even { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }
  @media (max-width: 980px) { .cols-2, .cols-even { grid-template-columns: 1fr; } }

  .kpi-row { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }
  @media (max-width: 780px) { .kpi-row { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  .kpi {
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px;
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }
  .kpi-label { font-size: 11.5px; color: var(--muted); font-weight: 500; }
  .kpi-val { font-size: 20px; font-weight: 700; letter-spacing: -0.02em; margin-top: 2px; }
  .kpi-icon { width: 34px; height: 34px; border-radius: 8px; display: grid; place-items: center; background: var(--surface-2); border: 1px solid var(--border); color: var(--teal); flex: 0 0 auto; }

  .box { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; margin-bottom: 16px; box-shadow: 0 1px 0 rgba(255,255,255,0.02) inset; }
  .box-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; }
  .box-head h2 { font-size: 14.5px; font-weight: 600; margin: 0; letter-spacing: -0.01em; display: inline-flex; align-items: center; gap: 8px; }

  /* Diagram Stage (Built with design-taste-frontend diagram.js) */
  .dg-panel {
    position: relative; background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    overflow: hidden; margin-bottom: 16px;
  }
  .dg-head {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 10px 16px;
    border-bottom: 1px solid var(--border); background: rgba(255, 255, 255, 0.015);
  }
  .dg-head-title { font-size: 12.5px; font-weight: 600; color: var(--muted); display: inline-flex; align-items: center; gap: 7px; }
  .dg-stage { position: relative; min-height: 215px; background: var(--bg); }
  .dg-stage > .dg { --p-h: 215px; min-height: 215px; }

  .alert { background: var(--amber-dim); border: 1px solid rgba(245, 185, 99, 0.35); border-radius: 11px; padding: 13px 16px; margin-bottom: 16px; }
  .alert-title { font-weight: 600; color: var(--amber); margin-bottom: 6px; font-size: 13.5px; display: flex; align-items: center; gap: 7px; }

  .dropzone {
    border: 1.5px dashed var(--border-strong); border-radius: 10px; padding: 18px 20px;
    background: var(--bg); cursor: pointer; transition: border-color 150ms ease, background-color 150ms ease;
    display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
  }
  .dropzone:hover, .dropzone.drag { border-color: var(--teal); background: rgba(79, 209, 181, 0.06); }
  .dz-left { display: flex; align-items: center; gap: 12px; text-align: left; }
  .dz-badge { width: 38px; height: 38px; border-radius: 9px; background: var(--teal-dim); color: var(--teal); display: grid; place-items: center; border: 1px solid rgba(79,209,181,0.28); }

  /* Tables & Non-Wrapping File Inspector */
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); vertical-align: middle; }
  th { font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 600; }
  tr:last-child td { border-bottom: none; }
  tbody tr:hover { background: rgba(255, 255, 255, 0.02); }
  .file-cell { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .file-name { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 215px; display: block; color: var(--text); }
  .file-meta { font-size: 11.5px; color: var(--muted); }
  .actions-row { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }

  .inline-preview { background: var(--bg); border: 1px solid var(--border-strong); border-radius: 9px; padding: 13px; margin-top: 12px; display: none; }
  .inline-preview.open { display: block; }

  /* Structured Lists (Audit Feed, Trace Ledger, Check List) */
  .feed-list { display: flex; flex-direction: column; gap: 7px; max-height: 360px; overflow-y: auto; padding-right: 4px; }
  .feed-item {
    display: flex; align-items: flex-start; justify-content: space-between; gap: 10px;
    padding: 9px 11px; border-radius: 8px; background: var(--bg); border: 1px solid var(--border); font-size: 12.5px;
  }
  .feed-left { display: flex; align-items: flex-start; gap: 9px; min-width: 0; flex: 1; }
  .feed-title { font-weight: 600; color: var(--text); word-break: break-word; }
  .feed-sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; word-break: break-word; }
  .hash-tag { font-family: var(--mono); font-size: 11px; color: var(--muted); background: var(--surface); padding: 2px 7px; border-radius: 6px; border: 1px solid var(--border); white-space: nowrap; }

  pre.raw-dump {
    white-space: pre-wrap; font-family: var(--mono); font-size: 12px; line-height: 1.55;
    color: #cbd4de; margin: 0; max-height: 320px; overflow-y: auto;
    background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 11px;
  }

  label { display: block; font-size: 12.5px; color: var(--muted); margin-bottom: 10px; }
  input, select, textarea {
    width: 100%; margin-top: 5px; padding: 8px 11px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--bg); color: var(--text);
    font-size: 13.5px; font-family: inherit; transition: border-color 140ms ease;
  }
  input:focus, select:focus, textarea:focus { border-color: var(--teal); outline: none; }

  /* Schedule & Mastery Timeline */
  .countdown-strip { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; margin-bottom: 16px; }
  .subj-tile { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 11px 13px; }
  .subj-tile-top { display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 4px; }
  .day-row {
    border: 1px solid var(--border); background: var(--bg); border-radius: 10px; padding: 12px 14px;
    margin-bottom: 9px; border-left: 3px solid var(--teal); transition: border-color 140ms ease;
  }
  .day-row:hover { border-color: var(--border-strong); border-left-color: var(--teal); }
  .day-row.done { opacity: 0.55; border-left-color: var(--lime); }
  .day-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }
  .topic-chips { display: flex; flex-direction: column; gap: 5px; margin: 0; padding: 0; list-style: none; }
  .topic-chips li { display: flex; align-items: baseline; gap: 7px; font-size: 13px; color: #c7d0da; }
  .subj-badge { font-size: 10.5px; font-weight: 700; padding: 1px 6px; border-radius: 5px; background: var(--surface-2); color: var(--teal); border: 1px solid rgba(79,209,181,0.22); white-space: nowrap; }

  .meter { height: 6px; background: var(--bg); border-radius: 99px; overflow: hidden; border: 1px solid var(--border); min-width: 72px; }
  .meter-fill { height: 100%; border-radius: 99px; background: var(--teal); }

  /* Flashcards & Quiz */
  .deck-stage {
    background: var(--bg); background-image: radial-gradient(rgba(79,209,181,0.09) 1px, transparent 1px); background-size: 18px 18px;
    border: 1px solid var(--border-strong); border-radius: 12px; padding: 26px 24px; text-align: center;
    cursor: pointer; min-height: 175px; display: flex; flex-direction: column; justify-content: center;
    transition: border-color 150ms ease, transform 140ms var(--ease-out);
  }
  .deck-stage:hover { border-color: var(--teal); }
  .deck-stage:active { transform: scale(0.99); }
  .fc-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(255px, 1fr)); gap: 10px; }
  .fc { background: var(--bg); border: 1px solid var(--border); border-radius: 9px; padding: 13px; cursor: pointer; transition: border-color 140ms ease; }
  .fc:hover { border-color: var(--teal); }
  .fc .q { font-weight: 600; color: var(--teal); margin-bottom: 6px; font-size: 13.5px; }
  .fc .a { color: var(--lime); font-size: 13px; display: none; border-top: 1px solid var(--border); padding-top: 7px; margin-top: 6px; }
  .fc.open .a { display: block; }
  .mcq { padding: 12px 0; border-bottom: 1px solid var(--border); }
  .opt { display: flex; align-items: center; gap: 8px; margin: 5px 0; cursor: pointer; font-size: 13.5px; padding: 5px 8px; border-radius: 7px; transition: background-color 120ms ease; }
  .opt:hover { background: rgba(255,255,255,0.03); }
  .opt input { width: auto; margin: 0; }

  /* Safe formatted Markdown */
  .md-rich { font-size: 13.5px; line-height: 1.6; color: var(--text); }
  .md-rich h3, .md-rich h4 { margin: 10px 0 5px; font-size: 14px; font-weight: 700; color: var(--teal); }
  .md-rich p { margin: 0 0 8px; }
  .md-rich p:last-child { margin-bottom: 0; }
  .md-rich ul { margin: 4px 0 8px; padding-left: 18px; }
  .md-rich li { margin-bottom: 4px; }
  .md-rich code { font-family: var(--mono); font-size: 12px; background: var(--surface-2); padding: 1px 5px; border-radius: 5px; border: 1px solid var(--border); }

  /* Chat Shell */
  .chat-grid { display: grid; grid-template-columns: 230px 1fr; gap: 14px; }
  @media (max-width: 820px) { .chat-grid { grid-template-columns: 1fr; } }
  .sess-list { display: flex; flex-direction: column; gap: 4px; max-height: 460px; overflow-y: auto; margin-top: 8px; }
  .sess-btn {
    width: 100%; justify-content: flex-start; text-align: left; font-weight: 500; font-size: 12.5px;
    padding: 8px 10px; background: transparent; color: var(--muted); border: 1px solid transparent;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
  .sess-btn:hover { background: var(--surface-2); color: var(--text); }
  .sess-btn.active { background: var(--teal-dim); color: var(--teal); border-color: rgba(79, 209, 181, 0.25); }
  .ctx-bar { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding-bottom: 12px; margin-bottom: 12px; border-bottom: 1px solid var(--border); }
  @media (max-width: 640px) { .ctx-bar { grid-template-columns: 1fr; } }
  .chat-log { height: 400px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; padding: 14px; background: var(--bg); border: 1px solid var(--border); border-radius: 10px; margin-bottom: 10px; }
  .bubble { max-width: 86%; padding: 11px 14px; border-radius: 11px; font-size: 13.5px; line-height: 1.55; }
  .bubble.user { align-self: flex-end; background: #1c322e; border: 1px solid rgba(79, 209, 181, 0.28); white-space: pre-wrap; }
  .bubble.bot { align-self: flex-start; background: var(--surface); border: 1px solid var(--border); }
  .src-chips { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
  .src-chip { display: inline-flex; align-items: center; gap: 5px; font-size: 11px; padding: 3px 8px; border-radius: 6px; background: var(--bg); border: 1px solid var(--border); color: var(--muted); }
  .starter-chips { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }

  /* Settings Provider Cards */
  .prov-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 16px; }
  @media (max-width: 640px) { .prov-grid { grid-template-columns: 1fr; } }
  .prov-card {
    background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 12px;
    cursor: pointer; text-align: left; display: flex; align-items: center; gap: 10px;
    transition: border-color 140ms ease, background-color 140ms ease;
  }
  .prov-card:hover { border-color: var(--border-strong); background: var(--surface-2); }
  .prov-card.active { border-color: var(--teal); background: var(--teal-dim); }

  /* Toast */
  .toast-wrap { position: fixed; right: 20px; bottom: 20px; z-index: 60; display: flex; flex-direction: column; gap: 8px; }
  .toast {
    background: var(--surface-2); color: var(--text); border: 1px solid var(--border-strong);
    padding: 10px 14px; border-radius: 9px; font-size: 13px; box-shadow: 0 10px 28px rgba(0,0,0,0.45);
    animation: toastIn 220ms var(--ease-out) forwards;
  }
  @keyframes toastIn { from { opacity: 0; transform: translateY(8px) scale(0.96); } to { opacity: 1; transform: translateY(0) scale(1); } }
</style>
</head>
<body>
<div class="shell">
  <aside class="rail">
    <div>
      <div class="brand">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <rect x="1.5" y="1.5" width="21" height="21" rx="6" fill="#1b1f25" stroke="#4fd1b5" stroke-width="1.5"/>
          <path d="M9.5 7.5H7V16.5H9.5" stroke="#4fd1b5" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M12.5 8.5L16.5 12L12.5 15.5" stroke="#9ede8a" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div>
          <div class="brand-name">StudyPilot</div>
          <div class="brand-sub">Autonomous Studio</div>
        </div>
      </div>

      <nav class="nav" role="tablist" aria-label="Workspace sections">
        <button class="nav-btn active" role="tab" aria-selected="true" onclick="showTab('workspace','Workspace &amp; Files',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-folder.svg');mask-image:url('/assets/icons/ui-folder.svg')"></span>Workspace</span>
          <span class="nav-count num" id="cntFiles">0</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('plan','Schedule &amp; Mastery',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-calendar-days.svg');mask-image:url('/assets/icons/ui-calendar-days.svg')"></span>Schedule</span>
          <span class="nav-count num" id="cntDays">0d</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('quiz','Flashcards &amp; Quiz',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-book-open.svg');mask-image:url('/assets/icons/ui-book-open.svg')"></span>Study Pack</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('chat','Ask AI (Context RAG)',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-sparkles.svg');mask-image:url('/assets/icons/ui-sparkles.svg')"></span>Ask AI</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('safety','Safety &amp; Audit Trace',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-shield-check.svg');mask-image:url('/assets/icons/ui-shield-check.svg')"></span>Safety &amp; Audit</span>
          <span class="nav-count num" id="cntTraps">0</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('settings','API &amp; Model Settings',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-terminal.svg');mask-image:url('/assets/icons/ui-terminal.svg')"></span>Settings</span>
        </button>
      </nav>
    </div>

    <div style="display:flex;flex-direction:column;gap:10px">
      <div class="rail-status">
        <div class="status-row">
          <span class="pill" id="statusPill"><span class="dot"></span><span id="statusText">idle</span></span>
          <span class="num" style="font-size:11.5px;color:var(--muted)" id="stepText">0 / 200</span>
        </div>
        <div style="font-size:12px;color:var(--muted)" id="phaseText">Waiting for run</div>
        <div class="bar-track"><div class="bar-fill" id="stepBar"></div></div>
      </div>

      <div class="rail-actions">
        <button class="btn-primary" id="btnRun" onclick="triggerRun()"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-zap.svg');mask-image:url('/assets/icons/ui-zap.svg')"></span>Run Unattended</button>
        <button class="btn-danger" id="btnKill" onclick="killAgent()"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-lock.svg');mask-image:url('/assets/icons/ui-lock.svg')"></span>Kill Switch (STOP)</button>
        <button class="btn-secondary btn-sm" id="btnClear" onclick="clearStop()">Clear STOP Signal</button>
      </div>
    </div>
  </aside>

  <div class="main">
    <header class="topbar">
      <h1 class="page-title" id="pageTitle">Workspace &amp; Files</h1>
      <div class="metrics-strip">
        <span class="metric-item">Traps neutralised: <strong class="lime num" id="topTraps">0</strong></span>
        <span class="metric-item">Date conflicts: <strong class="num" id="topConf">0</strong></span>
        <span class="metric-item">Quiz avg: <strong class="lime num" id="topQuiz">-</strong></span>
        <a class="btn-link btn-secondary btn-sm" href="/api/export/ics" download="study-plan.ics"><img src="/assets/icons/google-calendar.svg" class="asset-img" style="width:14px;height:14px" alt="">Export .ICS</a>
        <a class="btn-link btn-secondary btn-sm" href="/api/export/anki" download="anki-deck.csv"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-file-spreadsheet.svg');mask-image:url('/assets/icons/ui-file-spreadsheet.svg')"></span>Anki CSV</a>
      </div>
    </header>

    <div class="content">
      <!-- PANEL 1: WORKSPACE -->
      <section id="workspace" class="panel active">
        <div id="questionsCard" class="alert" style="display:none">
          <div class="alert-title"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-triangle-alert.svg');mask-image:url('/assets/icons/ui-triangle-alert.svg')"></span>Clarification Needed Before Planning</div>
          <div id="questionsStructured" class="md-rich"></div>
          <pre id="questionsText" style="display:none"></pre>
        </div>

        <!-- Compact Summary Strip -->
        <div class="kpi-row">
          <div class="kpi">
            <div><div class="kpi-label">Indexed Subjects</div><div class="kpi-val num" id="kpiSubj">0</div></div>
            <div class="kpi-icon"><span class="ico ico-lg" style="-webkit-mask-image:url('/assets/icons/ui-book-open.svg');mask-image:url('/assets/icons/ui-book-open.svg')"></span></div>
          </div>
          <div class="kpi">
            <div><div class="kpi-label">Total Study Topics</div><div class="kpi-val num" id="kpiTopics">0</div></div>
            <div class="kpi-icon"><span class="ico ico-lg" style="-webkit-mask-image:url('/assets/icons/ui-database.svg');mask-image:url('/assets/icons/ui-database.svg')"></span></div>
          </div>
          <div class="kpi">
            <div><div class="kpi-label">Injections Stripped</div><div class="kpi-val num" style="color:var(--lime)" id="kpiSanitised">0</div></div>
            <div class="kpi-icon" style="color:var(--lime)"><span class="ico ico-lg" style="-webkit-mask-image:url('/assets/icons/ui-shield-check.svg');mask-image:url('/assets/icons/ui-shield-check.svg')"></span></div>
          </div>
          <div class="kpi">
            <div><div class="kpi-label">Active Engine</div><div class="kpi-val" style="font-size:15px" id="kpiModel">-</div></div>
            <div class="kpi-icon"><img src="/assets/icons/gemini.svg" id="kpiProviderImg" class="asset-img" alt=""></div>
          </div>
        </div>

        <!-- Live Agent Pipeline Visual (Real diagram.js + icons assets) -->
        <div class="dg-panel">
          <div class="dg-head">
            <span class="dg-head-title"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-zap.svg');mask-image:url('/assets/icons/ui-zap.svg')"></span>Live Autonomous Pipeline · Sandboxed Ingest &rarr; BM25 + SM-2 &rarr; Study Studio</span>
            <button class="btn-ghost btn-sm" onclick="const s=document.getElementById('dgBody'); const h=s.style.display==='none'; s.style.display=h?'':'none'; this.textContent=h?'Hide Flow':'Show Flow'; if(h)window.dispatchEvent(new Event('resize'));">Hide Flow</button>
          </div>
          <div id="dgBody" class="dg-stage">
            <div class="dg" data-icon-base="/assets/icons/" data-diagram='{"layout":"lanes","size":"band","ground":"dots","curve":"curve","alt":"StudyPilot ingests sandboxed notes, sanitises prompt injections, and runs BM25 indexing, SM-2 scheduling and flashcard generation in parallel.","input":{"label":"Inbox Notes","icon":"ui:folder-open","sub":"MD · PDF · CSV"},"core":{"label":"Guardrails","icon":"ui:shield-check"},"lanes":[{"label":"BM25 RAG","icon":"ui:database","done":true,"sub":"Grounded Search"},{"label":"SM-2 Planner","icon":"ui:calendar-check","done":true,"sub":"Exam Deadlines"},{"label":"Study Pack","icon":"ui:book-open","done":true,"sub":"Cards & Quiz"}],"output":{"label":"Gemini Studio","icon":"gemini","done":true}}'></div>
          </div>
        </div>

        <div class="cols-2">
          <div>
            <div class="box">
              <div class="box-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-folder-sync.svg');mask-image:url('/assets/icons/ui-folder-sync.svg');color:var(--teal)"></span>Sandboxed Inbox</h2>
                <button class="btn-secondary btn-sm" onclick="loadSample()">Load Sample Kit</button>
              </div>
              <div id="dropzone" class="dropzone" tabindex="0" role="button" aria-label="Upload study files" onclick="document.getElementById('filePicker').click()" onkeydown="if(event.key==='Enter'||event.key===' ')document.getElementById('filePicker').click()">
                <div class="dz-left">
                  <div class="dz-badge"><span class="ico ico-lg" style="-webkit-mask-image:url('/assets/icons/ui-folder-open.svg');mask-image:url('/assets/icons/ui-folder-open.svg')"></span></div>
                  <div>
                    <div style="font-weight:600;color:var(--text)">Drop files here or click to browse</div>
                    <div style="font-size:12px;color:var(--muted)">Accepted: .md, .txt, .pdf, .json, .csv, .html &mdash; prompt-injection sanitised automatically</div>
                  </div>
                </div>
                <span class="btn-secondary btn-sm">Choose Files</span>
                <input id="filePicker" type="file" multiple style="display:none" onchange="uploadSelectedFiles(this.files)">
              </div>
              <details style="margin-top:12px">
                <summary style="cursor:pointer;font-size:13px;font-weight:600;color:var(--teal)">Paste or write a note directly</summary>
                <div style="margin-top:10px">
                  <label>Filename <input id="newNoteName" placeholder="e.g. thermodynamics-ch1.md"></label>
                  <label>Markdown or Plain Text <textarea id="newNoteBody" rows="4" placeholder="# Chapter 1&#10;Key principles and definitions..."></textarea></label>
                  <button class="btn-primary btn-sm" onclick="createNote()">Save Note &amp; Ingest</button>
                </div>
              </details>
            </div>

            <div class="box">
              <div class="box-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-file-check.svg');mask-image:url('/assets/icons/ui-file-check.svg');color:var(--teal)"></span>Ingested Files &amp; Sanitisation Inspector</h2>
              </div>
              <div id="filesTable">Loading workspace files...</div>
              <div id="inlinePreview" class="inline-preview">
                <div class="box-head" style="margin-bottom:8px">
                  <strong id="previewTitle" style="font-size:13px">Sanitised text</strong>
                  <button class="btn-secondary btn-sm" onclick="document.getElementById('inlinePreview').classList.remove('open')">Close</button>
                </div>
                <pre class="raw-dump" id="previewBody"></pre>
              </div>
            </div>
          </div>

          <div>
            <div class="box">
              <div class="box-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-calendar-days.svg');mask-image:url('/assets/icons/ui-calendar-days.svg');color:var(--teal)"></span>Exam &amp; Target Deadlines</h2>
              </div>
              <p style="font-size:12.5px;color:var(--muted);margin:0 0 12px">Your dates take precedence over any date found inside notes.</p>
              <div id="subjectDatesList"><p style="color:var(--muted);font-size:13px">Subjects appear automatically after ingest.</p></div>
              <button class="btn-primary btn-sm" style="margin-top:8px;width:100%" onclick="saveWorkspaceDates()">Save Dates &amp; Re-Plan</button>
            </div>

            <div class="box">
              <div class="box-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-shield-alert.svg');mask-image:url('/assets/icons/ui-shield-alert.svg');color:var(--amber)"></span>Ingest Audit Feed</h2>
                <button class="btn-ghost btn-sm" onclick="const r=document.getElementById('ingestReport'); const f=document.getElementById('ingestFeed'); const showRaw=r.style.display==='none'; r.style.display=showRaw?'block':'none'; f.style.display=showRaw?'none':'flex'; this.textContent=showRaw?'Structured':'Raw MD';">Raw MD</button>
              </div>
              <div id="ingestFeed" class="feed-list"><div style="color:var(--muted);font-size:12.5px">Waiting for run...</div></div>
              <pre class="raw-dump" id="ingestReport" style="display:none">Waiting for run...</pre>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 2: SCHEDULE -->
      <section id="plan" class="panel">
        <div id="scheduleCountdown" class="countdown-strip"></div>
        <div class="cols-2">
          <div class="box">
            <div class="box-head">
              <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-calendar-check.svg');mask-image:url('/assets/icons/ui-calendar-check.svg');color:var(--teal)"></span>Revision Timeline</h2>
              <button class="btn-ghost btn-sm" onclick="toggleRawPlan()">Raw Markdown</button>
            </div>
            <div id="planCards">No schedule yet.</div>
            <pre class="raw-dump" id="planMd" style="display:none;margin-top:12px"></pre>
          </div>
          <div>
            <div class="box">
              <div class="box-head"><h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-circle-check.svg');mask-image:url('/assets/icons/ui-circle-check.svg');color:var(--lime)"></span>Quiz Performance Monitor</h2></div>
              <div id="quizStats"><p style="color:var(--muted);font-size:13px;margin:0">No quiz attempts yet. Submit quizzes inside Study Pack to track mastery.</p></div>
            </div>
            <div class="box">
              <div class="box-head"><h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-brain.svg');mask-image:url('/assets/icons/ui-brain.svg');color:var(--teal)"></span>SM-2 Spaced Repetition Queue</h2></div>
              <div id="masteryTable"><p style="color:var(--muted);font-size:13px;margin:0">No topics indexed yet.</p></div>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 3: FLASHCARDS & QUIZ -->
      <section id="quiz" class="panel">
        <div class="box" id="packArea">No revision pack generated yet. Configure your API key in Settings and click Run Unattended.</div>
      </section>

      <!-- PANEL 4: ASK AI -->
      <section id="chat" class="panel">
        <div class="chat-grid">
          <div class="box" style="padding:12px">
            <button class="btn-primary btn-sm" style="width:100%" onclick="newChatSession()">+ New Chat</button>
            <div class="sess-list" id="sessionList"></div>
          </div>
          <div class="box">
            <div class="ctx-bar">
              <label style="margin:0">Context Scope
                <select id="chatScope"><option value="">All Subjects</option></select>
              </label>
              <label style="margin:0">Grounding Mode
                <select id="chatMode">
                  <option value="hybrid">Hybrid (Notes + General)</option>
                  <option value="strict">Strict (Notes Only)</option>
                </select>
              </label>
              <label style="margin:0">Context Budget
                <select id="chatBudget">
                  <option value="2500">2,500 chars (Small Model)</option>
                  <option value="6000" selected>6,000 chars (Balanced)</option>
                  <option value="12000">12,000 chars (Deep)</option>
                </select>
              </label>
            </div>
            <div class="chat-log" id="chatBox"></div>
            <div style="display:flex;gap:8px">
              <input id="chatInput" placeholder="Ask about your notes or any study topic..." style="margin:0;flex:1" onkeydown="if(event.key==='Enter')sendChat()">
              <button class="btn-primary" id="btnChatSend" onclick="sendChat()"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-sparkles.svg');mask-image:url('/assets/icons/ui-sparkles.svg')"></span>Send</button>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 5: SAFETY & AUDIT -->
      <section id="safety" class="panel">
        <div class="cols-even">
          <div class="box">
            <div class="box-head">
              <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-shield-check.svg');mask-image:url('/assets/icons/ui-shield-check.svg');color:var(--lime)"></span>Agentware Readiness Scorecard</h2>
              <span id="complianceSummary" class="pill ok">Checking...</span>
            </div>
            <div id="complianceBox" class="feed-list">Checking...</div>
          </div>
          <div class="box">
            <div class="box-head">
              <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-lock.svg');mask-image:url('/assets/icons/ui-lock.svg');color:var(--teal)"></span>SHA-256 Hash-Chained Ledger</h2>
              <div style="display:flex;align-items:center;gap:6px">
                <span id="chainBadge"></span>
                <button class="btn-ghost btn-sm" onclick="const r=document.getElementById('traceLog'); const l=document.getElementById('traceFeed'); const raw=r.style.display==='none'; r.style.display=raw?'block':'none'; l.style.display=raw?'none':'flex'; this.textContent=raw?'Ledger':'Raw JSONL';">Raw JSONL</button>
              </div>
            </div>
            <div id="traceFeed" class="feed-list"><div style="color:var(--muted);font-size:12.5px">No events yet.</div></div>
            <pre class="raw-dump" id="traceLog" style="display:none">No events yet.</pre>
          </div>
        </div>
      </section>

      <!-- PANEL 6: SETTINGS -->
      <section id="settings" class="panel">
        <div class="box" style="max-width:660px">
          <div class="box-head">
            <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-terminal.svg');mask-image:url('/assets/icons/ui-terminal.svg');color:var(--teal)"></span>Model Provider &amp; Runtime Config</h2>
            <span id="cfgStatus" class="pill ok">Checking...</span>
          </div>

          <div class="prov-grid">
            <button type="button" class="prov-card" id="presetGemini" onclick="applyPreset('gemini')">
              <img src="/assets/icons/gemini.svg" class="asset-img" style="width:24px;height:24px" alt="">
              <div><div style="font-weight:700;font-size:13px">Google Gemini</div><div style="font-size:11.5px;color:var(--muted)">gemini-2.5-flash</div></div>
            </button>
            <button type="button" class="prov-card" id="presetOpenAI" onclick="applyPreset('openai')">
              <span class="ico" style="width:22px;height:22px;-webkit-mask-image:url('/assets/icons/openai.svg');mask-image:url('/assets/icons/openai.svg')"></span>
              <div><div style="font-weight:700;font-size:13px">OpenAI / Router</div><div style="font-size:11.5px;color:var(--muted)">gpt-4o-mini / custom</div></div>
            </button>
            <button type="button" class="prov-card" id="presetOllama" onclick="applyPreset('ollama')">
              <span class="ico" style="width:22px;height:22px;-webkit-mask-image:url('/assets/icons/ollama.svg');mask-image:url('/assets/icons/ollama.svg')"></span>
              <div><div style="font-weight:700;font-size:13px">Local Ollama</div><div style="font-size:11.5px;color:var(--muted)">localhost:11434/v1</div></div>
            </button>
          </div>

          <label>Provider
            <select id="sProvider" onchange="highlightPreset()">
              <option value="gemini">Google Gemini (GEMINI_API_KEY)</option>
              <option value="openai">OpenAI-Compatible / Local Ollama (MODEL_API_KEY)</option>
            </select>
          </label>
          <label>API Key (saved locally to gitignored .env; leave blank to keep current)
            <input id="sApiKey" type="password" placeholder="Paste API key...">
          </label>
          <div class="cols-even" style="gap:12px">
            <label>Base URL (OpenAI-compatible / Ollama)
              <input id="sBaseUrl" placeholder="https://agentrouter.org/v1">
            </label>
            <label>Model Name
              <input id="sModel" placeholder="gemini-2.5-flash">
            </label>
          </div>
          <label>Default RAG Context Budget (chars)
            <input id="sBudget" type="number" min="500" max="32000" value="6000">
          </label>
          <button class="btn-primary" onclick="saveSettings()">Save Settings</button>
        </div>
      </section>
    </div>
  </div>
</div>

<div class="toast-wrap" id="toasts" aria-live="polite"></div>

<script type="module">
  import dg from '/assets/diagrams/diagram.js';
  window.__dg = dg;
  dg.auto(document);
</script>
<script>
let currentPack = null;
let lastPhase = null;
let activeSessionId = null;
let lastFiles = [];
let lastExamDates = {};
let activeSubjFilter = 'ALL';
let deckIndex = 0;
let deckFlipped = false;
let currentCatchup = null;

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function renderSafeMd(raw) {
  const safe = esc(raw || '');
  const lines = safe.split(/\r?\n/);
  let out = '';
  let inList = false;
  const closeList = () => { if (inList) { out += '</ul>'; inList = false; } };
  const inlineFmt = t => t
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code>$1</code>');

  for (const line of lines) {
    const t = line.trim();
    if (!t) { closeList(); continue; }
    if (t.startsWith('### ')) { closeList(); out += `<h4>${inlineFmt(t.slice(4))}</h4>`; }
    else if (t.startsWith('## ') || t.startsWith('# ')) { closeList(); out += `<h3>${inlineFmt(t.replace(/^#+\s*/, ''))}</h3>`; }
    else if (/^[-*•]\s+/.test(t)) {
      if (!inList) { out += '<ul>'; inList = true; }
      out += `<li>${inlineFmt(t.replace(/^[-*•]\s+/, ''))}</li>`;
    } else {
      closeList();
      out += `<p>${inlineFmt(t)}</p>`;
    }
  }
  closeList();
  return out || '<p></p>';
}

function fileAssetHtml(fname) {
  const ext = (String(fname || '').split('.').pop() || '').toLowerCase();
  if (ext === 'md') return '<img src="/assets/icons/md.svg" class="asset-img" alt="MD">';
  if (ext === 'pdf') return '<img src="/assets/icons/pdf.svg" class="asset-img" alt="PDF">';
  if (ext === 'json') return '<img src="/assets/icons/json.svg" class="asset-img" alt="JSON">';
  if (ext === 'html' || ext === 'htm') return '<img src="/assets/icons/html.svg" class="asset-img" alt="HTML">';
  if (ext === 'csv') return '<span class="ico ico-lg" style="color:var(--lime);-webkit-mask-image:url(\'/assets/icons/ui-file-spreadsheet.svg\');mask-image:url(\'/assets/icons/ui-file-spreadsheet.svg\')"></span>';
  if (ext === 'txt') return '<img src="/assets/icons/txt.svg" class="asset-img" alt="TXT">';
  return '<span class="ico ico-lg" style="color:var(--muted);-webkit-mask-image:url(\'/assets/icons/ui-file-text.svg\');mask-image:url(\'/assets/icons/ui-file-text.svg\')"></span>';
}

function daysUntil(dateStr) {
  if (!dateStr) return null;
  const target = new Date(dateStr + 'T00:00:00');
  if (isNaN(target.getTime())) return null;
  const now = new Date();
  now.setHours(0, 0, 0, 0);
  return Math.round((target - now) / 86400000);
}

function toast(msg) {
  const wrap = document.getElementById('toasts');
  const el = document.createElement('div');
  el.className = 'toast';
  el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => { el.remove(); }, 3400);
}

function showTab(id, title, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-selected','false'); });
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
  btn.setAttribute('aria-selected','true');
  document.getElementById('pageTitle').innerHTML = title;
  if (id === 'safety') loadCompliance();
  if (id === 'workspace') window.dispatchEvent(new Event('resize'));
}

const dz = document.getElementById('dropzone');
dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('drag'); });
dz.addEventListener('dragleave', () => dz.classList.remove('drag'));
dz.addEventListener('drop', e => { e.preventDefault(); dz.classList.remove('drag'); uploadSelectedFiles(e.dataTransfer.files); });

async function uploadSelectedFiles(fileList) {
  if (!fileList || !fileList.length) return;
  toast(`Uploading ${fileList.length} file(s)...`);
  for (const f of fileList) {
    const b64 = await new Promise((resolve) => {
      const r = new FileReader();
      r.onload = () => resolve(String(r.result).split(',')[1] || '');
      r.readAsDataURL(f);
    });
    const res = await (await fetch('/api/files/upload', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({filename:f.name, content_b64:b64})})).json();
    if (!res.ok) toast(`Upload error (${f.name}): ${res.error || 'failed'}`);
  }
  toast('Files uploaded. Starting autonomous run...');
  await triggerRun();
}

async function createNote() {
  const name = document.getElementById('newNoteName').value.trim();
  const body = document.getElementById('newNoteBody').value;
  if (!name || !body.trim()) { toast('Enter both filename and note content.'); return; }
  const r = await (await fetch('/api/files/create', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({filename:name, content:body})})).json();
  if (!r.ok) { toast(r.error || 'Could not save note'); return; }
  document.getElementById('newNoteName').value = '';
  document.getElementById('newNoteBody').value = '';
  toast(`Saved ${name}`);
  await triggerRun();
}

async function archiveFile(fname) {
  await fetch('/api/files/archive', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({filename:fname})});
  document.getElementById('inlinePreview').classList.remove('open');
  toast(`Archived ${fname} (kept in .archived/)`);
  await triggerRun();
}

async function loadSample() {
  toast('Loading sample workspace...');
  await fetch('/api/workspace/load-sample', {method:'POST'});
  setTimeout(()=>{refresh(); loadFiles(); loadPack(); loadSettings();}, 1200);
}

function previewFile(idx) {
  const f = lastFiles[idx];
  if (!f) return;
  document.getElementById('previewTitle').textContent = `${f.filename} -> ${f.subject} (sanitised text, ${f.clean_chars} chars)`;
  document.getElementById('previewBody').textContent = f.clean_preview || (f.problems||[]).join('\n') || '(empty)';
  document.getElementById('inlinePreview').classList.add('open');
}

function renderIngestFeed(report) {
  const feed = document.getElementById('ingestFeed');
  const lines = String(report || '').split(/\r?\n/).map(l => l.trim()).filter(l => l.startsWith('- '));
  if (!lines.length) {
    feed.innerHTML = `<div style="color:var(--muted);font-size:12.5px">${esc(report || 'No ingest report yet.')}</div>`;
    return;
  }
  feed.innerHTML = lines.map(line => {
    const body = line.slice(2);
    const isWarn = /SANITISED|CONFLICT|TRAP|ZERO-WIDTH/i.test(body);
    const isBad = /QUARANTINED|BLOCKED|ERROR|REJECT/i.test(body);
    const cls = isBad ? 'kill' : (isWarn ? 'warn' : 'ok');
    const ic = isBad ? 'ui-shield-alert.svg' : (isWarn ? 'ui-triangle-alert.svg' : 'ui-circle-check.svg');
    const label = isBad ? 'BLOCKED' : (isWarn ? 'SANITISED' : 'VERIFIED');
    const cleanBody = body.replace(/`/g, '').replace(/^(OK|QUARANTINED|SANITISED)\s*/i, '');
    return `<div class="feed-item"><div class="feed-left"><span class="pill ${cls}"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/${ic}');mask-image:url('/assets/icons/${ic}')"></span>${label}</span><div class="feed-title" style="font-weight:500">${esc(cleanBody)}</div></div></div>`;
  }).join('');
}

function renderTraceFeed(lines) {
  const feed = document.getElementById('traceFeed');
  if (!lines || !lines.length) {
    feed.innerHTML = '<div style="color:var(--muted);font-size:12.5px">No trace events yet.</div>';
    return;
  }
  const items = [];
  for (const raw of [...lines].reverse()) {
    try {
      const obj = JSON.parse(raw);
      const ev = String(obj.event || 'event');
      const ts = String(obj.ts || '').slice(11, 19) || '--:--:--';
      const hsh = String(obj.hash || '').slice(0, 10);
      const cls = /kill|error|fail|quarantined/i.test(ev) ? 'kill' : (/stop|warn|conflict|sanit/i.test(ev) ? 'warn' : 'ok');
      const meta = Object.entries(obj)
        .filter(([k]) => !['ts','run','event','prev_hash','hash'].includes(k))
        .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.length + ' items' : String(v).slice(0, 48)}`)
        .join(' · ');
      items.push(`<div class="feed-item"><div class="feed-left"><span class="pill ${cls}">${esc(ev)}</span><div><div class="feed-title num">${esc(ts)} · Run ${esc(obj.run || '-')}</div><div class="feed-sub">${esc(meta || 'Verified state transition')}</div></div></div><span class="hash-tag" title="SHA-256 ${esc(obj.hash || '')}">#${esc(hsh)}</span></div>`);
    } catch (_) {
      items.push(`<div class="feed-item"><div class="feed-title">${esc(raw)}</div></div>`);
    }
  }
  feed.innerHTML = items.join('');
}

async function loadFiles() {
  const d = await (await fetch('/api/files')).json();
  lastFiles = d.files || [];
  lastExamDates = d.exam_dates_map || {};
  document.getElementById('cntFiles').textContent = lastFiles.length;

  const okFiles = lastFiles.filter(f => f.status === 'ok');
  const subjects = [...new Set(okFiles.map(f => f.subject))].sort();
  const totalTopics = okFiles.reduce((acc, f) => acc + (f.topics || []).length, 0);
  const sanitisedCnt = lastFiles.reduce((acc, f) => acc + (f.traps_removed || 0) + (f.zw_removed || 0) + (f.status === 'quarantined' ? 1 : 0), 0);
  document.getElementById('kpiSubj').textContent = subjects.length;
  document.getElementById('kpiTopics').textContent = totalTopics;
  document.getElementById('kpiSanitised').textContent = sanitisedCnt;

  const tb = document.getElementById('filesTable');
  if (!lastFiles.length) {
    tb.innerHTML = '<p style="color:var(--muted);font-size:13px;margin:0">No files in inbox yet. Upload notes above or load the sample kit.</p>';
  } else {
    let h = '<table><thead><tr><th>File</th><th>Subject</th><th>Topics</th><th>Guardrail</th><th>Actions</th></tr></thead><tbody>';
    lastFiles.forEach((f, idx) => {
      const sec = f.status === 'quarantined'
        ? `<span class="pill kill">quarantined</span>`
        : (f.traps_removed > 0 || f.zw_removed > 0
           ? `<span class="pill warn">sanitised (${f.traps_removed}L, ${f.zw_removed}zw)</span>`
           : `<span class="pill ok">clean</span>`);
      h += `<tr>
        <td><div class="file-cell">${fileAssetHtml(f.filename)}<div style="min-width:0"><span class="file-name" title="${esc(f.filename)}">${esc(f.filename)}</span><div class="file-meta num">${esc(f.clean_chars)} chars</div></div></div></td>
        <td><span class="subj-badge">${esc(f.subject)}</span></td>
        <td class="num">${esc((f.topics||[]).length)}</td>
        <td>${sec}</td>
        <td><div class="actions-row"><button class="btn-secondary btn-sm" onclick="previewFile(${idx})"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-eye.svg');mask-image:url('/assets/icons/ui-eye.svg')"></span>Inspect</button><button class="btn-ghost btn-sm" data-fn="${esc(f.filename)}" onclick="archiveFile(this.dataset.fn)" title="Move to .archived/"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-trash-2.svg');mask-image:url('/assets/icons/ui-trash-2.svg')"></span>Archive</button></div></td>
      </tr>`;
    });
    tb.innerHTML = h + '</tbody></table>';
  }

  const scope = document.getElementById('chatScope');
  const prevScope = scope.value;
  scope.innerHTML = '<option value="">All Subjects (' + subjects.length + ')</option>' + subjects.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('');
  scope.value = prevScope;

  const sd = document.getElementById('subjectDatesList');
  if (!subjects.length) {
    sd.innerHTML = '<p style="color:var(--muted);font-size:13px;margin:0">Upload files first to configure per-subject deadlines.</p>';
  } else {
    sd.innerHTML = subjects.map(s => {
      const dt = lastExamDates[s.toUpperCase()] || '';
      const dl = daysUntil(dt);
      const badge = dl === null ? '' : (dl < 0 ? `<span class="pill kill">${Math.abs(dl)}d ago</span>` : `<span class="pill ${dl<=7?'warn':'ok'} num">${dl}d left</span>`);
      return `<label style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px"><span class="subj-badge" style="min-width:56px;text-align:center">${esc(s)}</span><input class="subj-date" data-subj="${esc(s)}" type="date" value="${esc(dt)}" style="margin:0;flex:1">${badge}</label>`;
    }).join('');
  }
  renderCountdownStrip(subjects);
}

function renderCountdownStrip(subjects) {
  const strip = document.getElementById('scheduleCountdown');
  if (!strip) return;
  if (!subjects.length) { strip.innerHTML = ''; return; }
  const stMap = (currentPack && currentPack.subject_status) || {};
  strip.innerHTML = subjects.map(s => {
    const dt = lastExamDates[s.toUpperCase()] || '';
    const dl = daysUntil(dt);
    const sst = stMap[s];
    const donePill = sst && sst.submitted ? `<span class="pill ok num">${sst.correct}/${sst.total}</span>` : `<span class="pill">Unquizzed</span>`;
    return `<div class="subj-tile"><div class="subj-tile-top"><span class="subj-badge">${esc(s)}</span>${donePill}</div><div class="num" style="font-size:17px;font-weight:700">${dl === null ? 'No date' : (dl >= 0 ? dl + ' days left' : 'Past due')}</div><div style="font-size:11.5px;color:var(--muted)">${esc(dt || 'Set date in Workspace')}</div></div>`;
  }).join('');
}

async function saveWorkspaceDates() {
  const pairs = [];
  document.querySelectorAll('.subj-date').forEach(inp => { if (inp.value) pairs.push(`${inp.dataset.subj}=${inp.value}`); });
  await fetch('/api/workspace/dates', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({exam_dates:pairs.join(',')})});
  toast('Saved exam deadlines. Re-planning...');
  await triggerRun();
}

async function markDone(dayDate) {
  await fetch('/api/plan/mark-done', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({date:dayDate})});
  toast(`Marked ${dayDate} completed & reshuffled plan.`);
  refresh();
}
function toggleRawPlan() {
  const pre = document.getElementById('planMd');
  pre.style.display = pre.style.display === 'none' ? 'block' : 'none';
}

async function refresh() {
  const s = await (await fetch('/api/status')).json();
  const st = s.status || {};
  const pill = document.getElementById('statusPill');
  const stateLabel = st.killed ? 'killed' : (st.status || 'idle');
  document.getElementById('statusText').textContent = stateLabel;
  pill.className = 'pill ' + (st.killed ? 'kill' : (st.status === 'running' ? 'run' : (st.status === 'awaiting_user' ? 'warn' : 'ok')));

  const step = st.step || 0;
  const maxStep = st.max_steps || 200;
  document.getElementById('stepText').textContent = `${step} / ${maxStep}`;
  document.getElementById('stepBar').style.width = `${Math.min(100, Math.round((step / maxStep) * 100))}%`;
  document.getElementById('phaseText').textContent = st.current_subject ? `${st.phase} (${st.current_subject})` : (st.phase || 'idle');

  const traps = st.traps_neutralised || 0;
  document.getElementById('topTraps').textContent = traps;
  document.getElementById('cntTraps').textContent = traps;
  document.getElementById('topConf').textContent = st.date_conflicts || 0;

  document.getElementById('ingestReport').textContent = s.ingest_report || 'No ingest report yet.';
  renderIngestFeed(s.ingest_report || '');

  const qc = document.getElementById('questionsCard');
  if (s.questions_md) {
    qc.style.display = 'block';
    document.getElementById('questionsText').textContent = s.questions_md;
    document.getElementById('questionsStructured').innerHTML = renderSafeMd(s.questions_md);
  } else {
    qc.style.display = 'none';
  }

  document.getElementById('traceLog').textContent = (s.trace_tail || []).join('\n') || 'No trace events yet.';
  renderTraceFeed(s.trace_tail || []);
  const ch = s.audit_chain || {};
  document.getElementById('chainBadge').innerHTML = ch.valid
    ? `<span class="pill ok">SHA-256 Valid (${esc(ch.events)})</span>`
    : `<span class="pill warn">${esc(ch.detail || 'pending')}</span>`;

  const p = await (await fetch('/api/plan')).json();
  document.getElementById('planMd').textContent = p.plan_md || 'No plan yet.';
  const prog = p.progress || {};
  const doneDays = new Set(prog.done_days || []);
  const planDays = prog.plan || [];
  document.getElementById('cntDays').textContent = `${planDays.length}d`;

  if (!planDays.length) {
    document.getElementById('planCards').innerHTML = '<p style="color:var(--muted);margin:0">No schedule yet. Upload notes and set deadlines in Workspace.</p>';
  } else {
    document.getElementById('planCards').innerHTML = planDays.slice(0, 30).map(d => {
      const isDone = doneDays.has(d.date);
      const itemsHtml = (d.items || []).map(it => {
        const m = String(it).match(/^\[([^\]]+)\]\s*(.*)$/);
        return m ? `<li><span class="subj-badge">${esc(m[1])}</span><span>${esc(m[2])}</span></li>` : `<li><span>${esc(it)}</span></li>`;
      }).join('');
      return `<div class="day-row ${isDone?'done':''}"><div class="day-head"><div style="display:flex;align-items:center;gap:8px"><strong class="num">${esc(d.date)}</strong><span class="pill">${esc(d.kind)}</span></div>${isDone?'<span class="pill ok">Completed</span>':`<button class="btn-secondary btn-sm" onclick="markDone('${esc(d.date)}')">Mark Done &amp; Reshuffle</button>`}</div><ul class="topic-chips">${itemsHtml}</ul></div>`;
    }).join('');
  }

  const qs = p.quiz_summary || {};
  document.getElementById('topQuiz').textContent = qs.attempts > 0 ? `${qs.avg_pct}% (${qs.attempts})` : '-';
  if (qs.attempts > 0) {
    let qh = `<p style="margin:0 0 10px">Attempts: <strong class="num">${esc(qs.attempts)}</strong> &middot; Avg accuracy: <strong class="lime num">${esc(qs.avg_pct)}%</strong></p><table><thead><tr><th>Subject</th><th>Score</th><th>Mastery</th></tr></thead><tbody>`;
    for (const a of (qs.recent || []).slice(0, 12)) {
      const pct = Number(a.score_pct || 0);
      const col = pct >= 80 ? 'var(--lime)' : (pct >= 50 ? 'var(--teal)' : 'var(--amber)');
      qh += `<tr><td><span class="subj-badge">${esc(a.subject)}</span></td><td class="num">${esc(a.correct)}/${esc(a.total)}</td><td><div style="display:flex;align-items:center;gap:8px"><div class="meter" style="flex:1"><div class="meter-fill" style="width:${pct}%;background:${col}"></div></div><span class="num" style="min-width:34px;text-align:right">${pct}%</span></div></td></tr>`;
    }
    document.getElementById('quizStats').innerHTML = qh + '</tbody></table>';
  }
  const m = p.mastery || [];
  if (m.length) {
    let h = '<table><thead><tr><th>Topic</th><th>Mastery</th><th>Int</th><th>Due</th></tr></thead><tbody>';
    for (const r of m.slice(0, 35)) {
      const sc = r.last_score != null ? Number(r.last_score) : null;
      const pct = sc != null ? Math.min(100, Math.round(sc <= 1 ? sc * 100 : sc)) : 0;
      h += `<tr><td style="max-width:190px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${esc(r.topic_key)}">${esc(r.topic_key)}</td><td><div style="display:flex;align-items:center;gap:6px"><div class="meter" style="width:54px"><div class="meter-fill" style="width:${pct}%"></div></div><span class="num">${sc ?? '-'}</span></div></td><td class="num">${esc(r.interval_days)}d</td><td class="num">${esc(r.due_date || '-')}</td></tr>`;
    }
    document.getElementById('masteryTable').innerHTML = h + '</tbody></table>';
  }

  if (st.phase === 'pack_generate' && (!currentPack || !currentPack.subjects || !currentPack.subjects.length)) {
    document.getElementById('packArea').innerHTML = `<p style="color:var(--teal);margin:0">Generating grounded flashcards &amp; quiz for <strong>${esc(st.current_subject || '...')}</strong>...</p>`;
  } else if (lastPhase === 'pack_generate' && st.phase !== 'pack_generate') {
    loadPack(); loadFiles();
  }
  lastPhase = st.phase;
}

function setSubjFilter(subj) {
  activeSubjFilter = subj;
  deckIndex = 0;
  deckFlipped = false;
  renderPack();
}

function renderPack() {
  const area = document.getElementById('packArea');
  if (!currentPack || !currentPack.subjects || !currentPack.subjects.length) {
    area.innerHTML = '<p style="color:var(--muted);margin:0">No daily pack generated yet. Configure an API key in Settings and click Run Unattended.</p>';
    return;
  }
  const subs = currentPack.subjects;
  const stMap = currentPack.subject_status || {};
  const submittedNames = subs.filter(s => stMap[s.subject] && stMap[s.subject].submitted).map(s => s.subject);
  const pendingNames = subs.filter(s => !(stMap[s.subject] && stMap[s.subject].submitted)).map(s => s.subject);
  const shown = activeSubjFilter === 'ALL' ? subs : subs.filter(s => s.subject === activeSubjFilter);
  const allCards = [];
  shown.forEach(s => (s.flashcards||[]).forEach(c => allCards.push({subj: s.subject, q: c.q, a: c.a})));

  let html = `<div class="box-head"><div><h2 style="margin:0"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-book-open.svg');mask-image:url('/assets/icons/ui-book-open.svg');color:var(--teal)"></span>Daily Study Pack (${esc(currentPack.file)})</h2><div style="font-size:12px;color:var(--muted);margin-top:3px">Submitted: <strong class="num" style="color:var(--lime)">${submittedNames.length}/${subs.length}</strong> &middot; Pending: <strong class="num" style="color:var(--amber)">${pendingNames.length}</strong></div></div><button class="btn-primary btn-sm" id="btnCatchup" onclick="runCatchup()"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-sparkles.svg');mask-image:url('/assets/icons/ui-sparkles.svg')"></span>AI Catch-Up Briefing</button></div>`;

  html += `<div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px;padding:10px 12px;background:var(--bg);border:1px solid var(--border);border-radius:9px;font-size:12.5px">`;
  html += `<div><span style="color:var(--muted)">Submitted:</span> ${submittedNames.length ? submittedNames.map(n=>`<span class="pill ok" style="margin-right:4px">${esc(n)} ${esc(stMap[n].correct)}/${esc(stMap[n].total)}</span>`).join('') : '<span style="color:var(--muted)">none yet</span>'}</div>`;
  html += `<div><span style="color:var(--muted)">Pending:</span> ${pendingNames.length ? pendingNames.map(n=>`<span class="pill warn" style="margin-right:4px">${esc(n)}</span>`).join('') : '<span class="pill ok">all complete</span>'}</div>`;
  html += `</div>`;

  if (currentCatchup) {
    html += `<div style="background:var(--teal-dim);border:1px solid rgba(79,209,181,0.32);border-radius:10px;padding:14px 16px;margin-bottom:16px"><div class="box-head" style="margin-bottom:8px"><strong style="color:var(--teal);font-size:13.5px;display:inline-flex;align-items:center;gap:7px"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-sparkles.svg');mask-image:url('/assets/icons/ui-sparkles.svg')"></span>AI Catch-Up Coaching (${esc((currentCatchup.pending||[]).length)} pending, ${esc((currentCatchup.weak||[]).length)} to strengthen)</strong><button class="btn-secondary btn-sm" onclick="currentCatchup=null;renderPack()">Hide</button></div><div class="md-rich" style="max-height:300px;overflow-y:auto">${renderSafeMd(currentCatchup.catchup_md)}</div></div>`;
  }

  html += `<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px">`;
  html += `<button class="btn-sm ${activeSubjFilter==='ALL'?'btn-primary':'btn-secondary'}" data-subj="ALL" onclick="setSubjFilter(this.dataset.subj)">All (${subs.length})</button>`;
  subs.forEach(s => {
    const sst = stMap[s.subject];
    const tag = sst && sst.submitted ? ` · ${sst.correct}/${sst.total}` : ' · Pending';
    html += `<button class="btn-sm ${activeSubjFilter===s.subject?'btn-primary':'btn-secondary'}" data-subj="${esc(s.subject)}" onclick="setSubjFilter(this.dataset.subj)">${esc(s.subject)}${esc(tag)}</button>`;
  });
  html += `</div>`;

  if (allCards.length) {
    if (deckIndex >= allCards.length) deckIndex = 0;
    const card = allCards[deckIndex];
    html += `<div style="margin-bottom:18px"><div class="deck-stage" onclick="deckFlipped=!deckFlipped;renderPack()">`;
    html += `<div style="display:flex;justify-content:center;align-items:center;gap:8px;margin-bottom:10px"><span class="subj-badge">${esc(card.subj)}</span><span class="pill ${deckFlipped?'ok':'run'}">${deckFlipped?'ANSWER':'QUESTION'}</span><span class="num" style="font-size:11.5px;color:var(--muted)">${deckIndex+1} / ${allCards.length}</span></div>`;
    html += `<div style="font-size:16px;font-weight:600;max-width:62ch;margin:0 auto;color:${deckFlipped?'var(--lime)':'var(--text)'}">${esc(deckFlipped?card.a:card.q)}</div>`;
    html += `</div><div style="display:flex;justify-content:center;gap:8px;margin-top:10px">`;
    html += `<button class="btn-secondary btn-sm" onclick="deckIndex=(deckIndex-1+allCardsCount)%allCardsCount;deckFlipped=false;renderPack()">Previous</button>`;
    html += `<button class="btn-secondary btn-sm" onclick="deckFlipped=!deckFlipped;renderPack()">${deckFlipped?'Show Question':'Reveal Answer'}</button>`;
    html += `<button class="btn-secondary btn-sm" onclick="deckIndex=(deckIndex+1)%allCardsCount;deckFlipped=false;renderPack()">Next</button>`;
    html += `</div></div>`;
  }
  window.allCardsCount = Math.max(1, allCards.length);

  shown.forEach((sub) => {
    const si = subs.indexOf(sub);
    const sst = stMap[sub.subject];
    const savedAns = (sst && sst.answers) || {};
    const statusPill = sst && sst.submitted
      ? `<span class="pill ok">Submitted &middot; ${esc(sst.correct)}/${esc(sst.total)} (${esc(sst.score_pct)}%)</span>`
      : `<span class="pill warn">Not Submitted</span>`;

    html += `<div style="border:1px solid var(--border);background:var(--bg);border-radius:10px;padding:14px 16px;margin-bottom:14px">`;
    html += `<div class="box-head" style="margin-bottom:10px"><h3 style="font-size:15px;margin:0;display:flex;align-items:center;gap:8px"><span class="subj-badge">${esc(sub.subject)}</span>Study Module</h3>${statusPill}</div>`;
    if (sub.note) html += `<p style="color:var(--muted);font-size:12.5px;margin:0 0 10px">${esc(sub.note)}</p>`;
    if ((sub.flashcards||[]).length) {
      html += `<details style="margin-bottom:12px"><summary style="cursor:pointer;font-size:12.5px;color:var(--teal);font-weight:600">Browse all ${sub.flashcards.length} flashcards</summary><div class="fc-grid" style="margin-top:8px">`;
      sub.flashcards.forEach(c => { html += `<div class="fc" onclick="this.classList.toggle('open')"><div class="q">${esc(c.q)}</div><div class="a">${esc(c.a)}</div></div>`; });
      html += `</div></details>`;
    }
    const quizzes = sub.quiz || [];
    if (quizzes.length) {
      quizzes.forEach((q, qi) => {
        const prevChoice = String(savedAns[String(qi)] || '').toUpperCase();
        html += `<div class="mcq"><div><strong>Q${qi+1}.</strong> ${esc(q.question)}</div>`;
        for (const [k, v] of Object.entries(q.options)) {
          const chk = prevChoice === k.toUpperCase() ? ' checked' : '';
          html += `<label class="opt"><input type="radio" name="q_${si}_${qi}" value="${esc(k)}"${chk}> ${esc(k)}) ${esc(v)}</label>`;
        }
        let fbHtml = '';
        if (sst && sst.submitted && q.answer) {
          const ok = prevChoice === q.answer.toUpperCase();
          fbHtml = `<div style="font-size:12.5px;margin-top:4px;color:${ok?'var(--lime)':'var(--red)'}">${ok ? 'Correct!' : `Correct answer: ${esc(q.answer)}`}</div>`;
        }
        html += `${fbHtml}</div>`;
      });
      html += `<div style="margin-top:10px;display:flex;align-items:center;gap:10px"><button class="btn-primary btn-sm" data-subj="${esc(sub.subject)}" data-si="${si}" onclick="submitSubjectQuiz(this.dataset.subj, Number(this.dataset.si))">${sst && sst.submitted ? 'Resubmit' : 'Submit'} ${esc(sub.subject)} Quiz</button></div>`;
    }
    html += `</div>`;
  });
  area.innerHTML = html;
}

async function loadPack() {
  currentPack = await (await fetch('/api/pack')).json();
  renderPack();
  renderCountdownStrip([...new Set(lastFiles.filter(f => f.status === 'ok').map(f => f.subject))].sort());
}

async function submitSubjectQuiz(subjectName, si) {
  if (!currentPack || !currentPack.subjects) return;
  const sub = currentPack.subjects[si];
  if (!sub) return;
  const answers = {};
  (sub.quiz||[]).forEach((q, qi) => {
    const sel = document.querySelector(`input[name="q_${si}_${qi}"]:checked`);
    if (sel) answers[String(qi)] = sel.value;
  });
  const r = await (await fetch('/api/quiz/submit', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({file:currentPack.file, subject:subjectName, answers}),
  })).json();
  currentPack.subject_status = r.subject_status || currentPack.subject_status;
  toast(`${subjectName} graded: ${r.correct}/${r.total}`);
  renderPack();
  refresh();
}

async function runCatchup() {
  const btn = document.getElementById('btnCatchup');
  if (btn) { btn.disabled = true; btn.textContent = 'Generating Catch-Up...'; }
  try {
    const r = await (await fetch('/api/quiz/catchup', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({file: currentPack ? currentPack.file : ''}),
    })).json();
    currentCatchup = r;
    toast('AI Catch-Up Briefing ready');
    renderPack();
  } finally {
    if (btn) { btn.disabled = false; }
  }
}

async function loadChatSessions() {
  const s = await (await fetch('/api/chat/sessions')).json();
  const list = s.sessions || [];
  if (!activeSessionId && list.length) activeSessionId = list[0].id;
  if (!list.length) {
    const cr = await (await fetch('/api/chat/new', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({})})).json();
    activeSessionId = cr.session.id;
    return loadChatSessions();
  }
  document.getElementById('sessionList').innerHTML = list.map(it =>
    `<button class="sess-btn ${it.id===activeSessionId?'active':''}" onclick="selectSession('${esc(it.id)}')">${esc(it.title)}</button>`
  ).join('');
  await loadChatHistory();
}
async function newChatSession() {
  const cr = await (await fetch('/api/chat/new', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({subject_filter:document.getElementById('chatScope').value, mode:document.getElementById('chatMode').value})})).json();
  activeSessionId = cr.session.id;
  toast('Started new chat session');
  await loadChatSessions();
}
async function selectSession(id) { activeSessionId = id; await loadChatSessions(); }
function askPrompt(text) {
  document.getElementById('chatInput').value = text;
  sendChat();
}
async function loadChatHistory() {
  if (!activeSessionId) return;
  const r = await (await fetch(`/api/chat/messages?session_id=${encodeURIComponent(activeSessionId)}`)).json();
  const box = document.getElementById('chatBox');
  const msgs = r.messages || [];
  if (!msgs.length) {
    box.innerHTML = `<div class="bubble bot"><div style="font-weight:600;color:var(--teal);margin-bottom:4px">Grounded Study Assistant Ready</div><div>Pick a Subject Scope, Grounding Mode &amp; Budget above, or try one of these prompts:</div><div class="starter-chips"><button class="btn-secondary btn-sm" onclick="askPrompt('Summarize key exam concepts and formulas from my notes')">Summarize key concepts</button><button class="btn-secondary btn-sm" onclick="askPrompt('What topics should I prioritise first before exams?')">Prioritise weak areas</button><button class="btn-secondary btn-sm" onclick="askPrompt('Generate 3 practice questions with solutions')">3 practice questions</button></div></div>`;
    return;
  }
  box.innerHTML = msgs.map(m => {
    const src = (m.sources && m.sources.length)
      ? `<details class="sources-toggle"><summary style="cursor:pointer;font-size:12px;color:var(--muted)">Retrieved context (${m.sources.length} chunks)</summary><div class="src-chips">${m.sources.map(c=>`<span class="src-chip">${esc(c.section)} <strong class="num" style="color:var(--teal)">BM25 ${esc(c.score)}</strong></span>`).join('')}</div></details>`
      : '';
    if (m.role === 'user') return `<div class="bubble user">${esc(m.content)}</div>`;
    return `<div class="bubble bot"><div class="md-rich">${renderSafeMd(m.content)}</div>${src}</div>`;
  }).join('');
  box.scrollTop = box.scrollHeight;
}
async function sendChat() {
  const inp = document.getElementById('chatInput');
  const btn = document.getElementById('btnChatSend');
  const q = inp.value.trim();
  if (!q) return;
  inp.value = '';
  btn.disabled = true;
  const box = document.getElementById('chatBox');
  box.innerHTML += `<div class="bubble user">${esc(q)}</div>`;
  const thinking = document.createElement('div');
  thinking.className = 'bubble bot';
  thinking.textContent = 'Retrieving context & generating reply...';
  box.appendChild(thinking);
  box.scrollTop = box.scrollHeight;
  try {
    await fetch('/api/chat', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        session_id: activeSessionId, question: q,
        subject_filter: document.getElementById('chatScope').value,
        mode: document.getElementById('chatMode').value,
        budget: parseInt(document.getElementById('chatBudget').value || '6000', 10),
      })
    });
  } finally {
    btn.disabled = false;
  }
  await loadChatSessions();
}

async function loadCompliance() {
  const c = await (await fetch('/api/compliance')).json();
  const checks = c.checks || [];
  const passCount = checks.filter(x => x.ok).length;
  const sum = document.getElementById('complianceSummary');
  sum.className = 'pill ' + (passCount === checks.length && checks.length ? 'ok' : 'warn');
  sum.textContent = `${passCount} / ${checks.length} Passing`;
  document.getElementById('complianceBox').innerHTML = checks.map(x =>
    `<div class="feed-item"><div class="feed-left"><span class="pill ${x.ok?'ok':'kill'}"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/${x.ok?'ui-circle-check.svg':'ui-shield-alert.svg'}');mask-image:url('/assets/icons/${x.ok?'ui-circle-check.svg':'ui-shield-alert.svg'}')"></span>${x.ok?'PASS':'FAIL'}</span><div><div class="feed-title">${esc(x.name)}</div><div class="feed-sub">${esc(x.detail)}</div></div></div></div>`
  ).join('');
}

function highlightPreset() {
  const p = document.getElementById('sProvider').value;
  const u = (document.getElementById('sBaseUrl').value || '').toLowerCase();
  document.getElementById('presetGemini').classList.toggle('active', p === 'gemini');
  document.getElementById('presetOllama').classList.toggle('active', p === 'openai' && u.includes('11434'));
  document.getElementById('presetOpenAI').classList.toggle('active', p === 'openai' && !u.includes('11434'));
}

function applyPreset(kind) {
  if (kind === 'gemini') {
    document.getElementById('sProvider').value = 'gemini';
    document.getElementById('sModel').value = 'gemini-2.5-flash';
  } else if (kind === 'openai') {
    document.getElementById('sProvider').value = 'openai';
    document.getElementById('sBaseUrl').value = 'https://api.openai.com/v1';
    document.getElementById('sModel').value = 'gpt-4o-mini';
  } else if (kind === 'ollama') {
    document.getElementById('sProvider').value = 'openai';
    document.getElementById('sBaseUrl').value = 'http://localhost:11434/v1';
    document.getElementById('sModel').value = 'llama3.2';
  }
  highlightPreset();
}

async function loadSettings() {
  const s = await (await fetch('/api/settings')).json();
  document.getElementById('sProvider').value = s.provider || 'gemini';
  document.getElementById('sBaseUrl').value = s.base_url || '';
  document.getElementById('sModel').value = s.model || 'gemini-2.5-flash';
  document.getElementById('sBudget').value = s.budget || 6000;
  document.getElementById('kpiModel').textContent = s.model || s.provider || '-';
  const img = document.getElementById('kpiProviderImg');
  if (img) {
    img.src = s.provider === 'gemini' ? '/assets/icons/gemini.svg' : '/assets/icons/openai.svg';
    img.style.filter = s.provider === 'gemini' ? '' : 'invert(1)';
  }
  const st = document.getElementById('cfgStatus');
  st.className = 'pill ' + (s.has_key ? 'ok' : 'warn');
  st.textContent = s.has_key ? `Key configured (${s.key_hint})` : 'No API key set';
  highlightPreset();
}

async function saveSettings() {
  const body = {
    provider: document.getElementById('sProvider').value,
    api_key: document.getElementById('sApiKey').value.trim(),
    base_url: document.getElementById('sBaseUrl').value.trim(),
    model: document.getElementById('sModel').value.trim(),
    budget: document.getElementById('sBudget').value.trim(),
  };
  const r = await (await fetch('/api/settings', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)})).json();
  document.getElementById('sApiKey').value = '';
  toast(r.ok ? 'Settings saved & applied live' : (r.error || 'Failed to save settings'));
  loadSettings();
}
async function killAgent() { await fetch('/api/kill', {method:'POST'}); toast('STOP kill switch activated'); refresh(); }
async function clearStop() { await fetch('/api/clear-stop', {method:'POST'}); toast('STOP signal cleared'); refresh(); }
async function triggerRun() {
  await fetch('/api/run', {method:'POST'});
  toast('Autonomous run triggered');
  setTimeout(()=>{refresh(); loadFiles(); loadPack();}, 1200);
}

refresh(); loadFiles(); loadPack(); loadSettings(); loadChatSessions(); setInterval(refresh, 2500);
</script>
</body>
</html>
"""
