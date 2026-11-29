"""Studio Web UI for StudyPilot (Interactive Study Studio with Mini Calendar, Timer, Review Rhythm & Study Flags)."""

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>StudyPilot — Autonomous Study Studio</title>
<link rel="stylesheet" href="/assets/diagrams/diagram.css">
<style>
  :root {
    --bg: #0b0d11;
    --rail: #0f1217;
    --surface: #13161d;
    --surface-solid: #13161d;
    --surface-2: #1b1f29;
    --card: #13161d;
    --frag: #1b1f29;
    --ink: #f1f3f5;
    --text: #f1f3f5;
    --muted: #8b94a3;
    --accent: #2dd4bf;
    --accent-2: #94a3b8;
    --accent-ink: #071412;
    --teal: #2dd4bf;
    --teal-dim: rgba(45, 212, 191, 0.12);
    --lime: #86efac;
    --lime-dim: rgba(134, 239, 172, 0.12);
    --amber: #f59e0b;
    --amber-dim: rgba(245, 158, 11, 0.12);
    --red: #f87171;
    --red-dim: rgba(248, 113, 113, 0.12);
    --border: rgba(255, 255, 255, 0.075);
    --border-strong: rgba(255, 255, 255, 0.15);
    --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    --font: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --font-text: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --mono: ui-monospace, "Cascadia Code", Consolas, monospace;
    scrollbar-color: rgba(255, 255, 255, 0.14) transparent;
    scrollbar-width: thin;
  }

  * { box-sizing: border-box; }
  ::selection { background: rgba(63, 217, 184, 0.28); color: #fff; }
  :focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }

  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.14); border-radius: 99px; }
  ::-webkit-scrollbar-thumb:hover { background: rgba(255, 255, 255, 0.26); }

  html, body {
    height: 100%; margin: 0; background: var(--bg); color: var(--text);
    font-family: var(--font); font-size: 14px; line-height: 1.5; -webkit-font-smoothing: antialiased;
  }
  .num, td, th { font-variant-numeric: tabular-nums; }

  .ico {
    display: inline-block; width: 15px; height: 15px; flex: 0 0 auto; background-color: currentColor;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center;
    -webkit-mask-size: contain; mask-size: contain;
  }
  .ico-sm { width: 13px; height: 13px; }
  .ico-lg { width: 19px; height: 19px; }
  .asset-img { display: inline-block; width: 20px; height: 20px; flex: 0 0 auto; object-fit: contain; }

  /* Shell & Left Sidebar (Preserved) */
  .shell { display: grid; grid-template-columns: 248px 1fr; min-height: 100vh; }
  @media (max-width: 920px) { .shell { grid-template-columns: 1fr; } .rail { border-right: none; border-bottom: 1px solid var(--border); } }

  .rail {
    background: var(--rail);
    border-right: 1px solid var(--border);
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
  .nav-btn:hover { background: rgba(255,255,255,0.04); color: var(--text); }
  .nav-btn:active { transform: scale(0.98); }
  .nav-btn.active { background: rgba(255,255,255,0.08); color: var(--text); border-color: rgba(255, 255, 255, 0.11); font-weight: 600; }
  .nav-left { display: flex; align-items: center; gap: 9px; }
  .nav-btn.active .nav-left .ico { color: var(--teal); }
  .nav-count { font-size: 11px; padding: 1px 6px; border-radius: 5px; background: rgba(255,255,255,0.06); color: var(--muted); }
  .nav-btn.active .nav-count { background: rgba(255,255,255,0.12); color: var(--text); }

  .rail-status { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }
  .status-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px; }

  /* Subtle Semantic Indicators */
  .tag {
    display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; font-weight: 600;
    padding: 2px 7px; border-radius: 5px; border: 1px solid var(--border);
    background: rgba(255,255,255,0.035); color: var(--muted); white-space: nowrap;
  }
  .tag.ok { color: var(--lime); background: var(--lime-dim); border-color: rgba(134, 239, 172, 0.25); }
  .tag.run { color: var(--teal); background: var(--teal-dim); border-color: rgba(45, 212, 191, 0.25); }
  .tag.warn { color: var(--amber); background: var(--amber-dim); border-color: rgba(245, 158, 11, 0.28); }
  .tag.kill { color: var(--red); background: var(--red-dim); border-color: rgba(248, 113, 113, 0.3); }
  .stage-txt { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 500; white-space: nowrap; }
  .sdot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; flex: 0 0 auto; }
  .bar-track { height: 4px; background: rgba(255,255,255,0.07); border-radius: 99px; overflow: hidden; margin-top: 7px; }
  .bar-fill { height: 100%; background: var(--teal); width: 0%; transition: width 240ms var(--ease-out); }

  .rail-actions { display: flex; flex-direction: column; gap: 7px; }
  button, .btn-link {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    border-radius: 8px; padding: 8px 13px; font-size: 13px; font-weight: 600;
    cursor: pointer; border: 1px solid transparent; text-decoration: none; font-family: inherit; white-space: nowrap;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, border-color 140ms ease, opacity 140ms ease;
  }
  button:active:not(:disabled), .btn-link:active { transform: scale(0.97); }
  button:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-primary { background: #f1f3f5; color: #0b0d11; }
  .btn-primary:hover:not(:disabled) { background: #ffffff; }
  .btn-secondary { background: var(--surface-2); color: var(--text); border-color: var(--border); }
  .btn-secondary:hover:not(:disabled) { border-color: var(--border-strong); background: #232834; }
  .btn-ghost { background: transparent; color: var(--muted); border-color: transparent; }
  .btn-ghost:hover:not(:disabled) { color: var(--text); background: rgba(255,255,255,0.05); }
  .btn-amber { background: var(--amber-dim); color: #fbbf24; border-color: rgba(245, 158, 11, 0.3); }
  .btn-amber:hover:not(:disabled) { background: rgba(245, 158, 11, 0.2); }
  .btn-danger { background: rgba(248, 113, 113, 0.13); color: #fca5a5; border-color: rgba(248, 113, 113, 0.28); }
  .btn-danger:hover:not(:disabled) { background: rgba(248, 113, 113, 0.22); border-color: rgba(248, 113, 113, 0.45); }
  .btn-sm { padding: 5px 10px; font-size: 12px; border-radius: 7px; }
  .btn-xs { padding: 3px 8px; font-size: 11px; border-radius: 6px; }

  /* Restrained Atmospheric Canvas (no harsh cyan/blue spots) */
  .main {
    display: flex; flex-direction: column; min-width: 0;
    background: radial-gradient(ellipse 80% 35% at 50% -10%, rgba(255, 255, 255, 0.035), transparent 72%), var(--bg);
  }
  .topbar {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding: 13px 24px; border-bottom: 1px solid var(--border);
    background: rgba(12, 15, 20, 0.78); backdrop-filter: blur(12px); position: sticky; top: 0; z-index: 20;
  }
  .page-title { font-size: 16px; font-weight: 700; letter-spacing: -0.015em; margin: 0; }
  .metrics-strip { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; font-size: 12.5px; color: var(--muted); }
  .metric-item strong { color: var(--text); font-weight: 600; }
  .metric-item strong.lime { color: var(--lime); }

  .content { padding: 18px 24px 36px; max-width: 1240px; width: 100%; }
  .panel { display: none; }
  .panel.active { display: block; animation: panelFade 160ms var(--ease-out); }
  @keyframes panelFade { from { opacity: 0; transform: translateY(3px); } to { opacity: 1; transform: translateY(0); } }
  @media (prefers-reduced-motion: reduce) { .panel.active, .toast { animation: none; } * { transition: none !important; } }

  /* Seamless Blended Surface Cards (fewer heavy nested layers) */
  .cols-2 { display: grid; grid-template-columns: 1.25fr 0.95fr; gap: 16px; align-items: start; }
  .cols-even { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }
  @media (max-width: 980px) { .cols-2, .cols-even { grid-template-columns: 1fr; } }

  .card-surface {
    background: var(--surface); backdrop-filter: blur(8px);
    border: 1px solid var(--border); border-radius: 13px; padding: 16px 18px; margin-bottom: 14px;
  }
  .section-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; }
  .section-head h2 { font-size: 14.5px; font-weight: 600; margin: 0; letter-spacing: -0.01em; display: inline-flex; align-items: center; gap: 8px; }

  .kpi-row { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px; }
  @media (max-width: 780px) { .kpi-row { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  .kpi {
    background: linear-gradient(180deg, rgba(255,255,255,0.04) 0%, rgba(255,255,255,0.015) 100%);
    border: 1px solid var(--border); border-radius: 11px; padding: 11px 14px;
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }
  .kpi-label { font-size: 11.5px; color: var(--muted); }
  .kpi-val { font-size: 19px; font-weight: 700; letter-spacing: -0.02em; margin-top: 2px; }
  .kpi-accent { color: var(--teal); opacity: 0.9; }

  /* Diagram Stage */
  .dg-panel { background: var(--surface); border: 1px solid var(--border); border-radius: 13px; overflow: hidden; margin-bottom: 14px; }
  .dg-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 9px 16px; border-bottom: 1px solid var(--border); }
  .dg-head-title { font-size: 12.5px; font-weight: 600; color: var(--muted); display: inline-flex; align-items: center; gap: 7px; }
  .dg-stage { position: relative; min-height: 200px; background: rgba(10,13,18,0.6); }
  .dg-stage > .dg { --p-h: 200px; min-height: 200px; }

  .alert { background: var(--amber-dim); border: 1px solid rgba(246, 189, 96, 0.35); border-radius: 11px; padding: 13px 16px; margin-bottom: 14px; }
  .alert-title { font-weight: 600; color: var(--amber); margin-bottom: 6px; font-size: 13.5px; display: flex; align-items: center; gap: 7px; }

  .dropzone {
    border: 1.5px dashed var(--border-strong); border-radius: 10px; padding: 14px 16px;
    background: rgba(0,0,0,0.2); cursor: pointer; transition: border-color 150ms ease, background-color 150ms ease;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .dropzone:hover, .dropzone.drag { border-color: var(--teal); background: rgba(63, 217, 184, 0.06); }
  .dz-left { display: flex; align-items: center; gap: 11px; }

  /* Scrollable bounded tables so panels never get huge */
  .scroll-pane { max-height: 330px; overflow-y: auto; padding-right: 4px; }
  .scroll-pane-sm { max-height: 250px; overflow-y: auto; padding-right: 4px; }

  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 8px 9px; border-bottom: 1px solid var(--border); vertical-align: middle; }
  th { font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 600; position: sticky; top: 0; background: #161b24; z-index: 2; }
  tr:last-child td { border-bottom: none; }
  tbody tr:hover { background: rgba(255, 255, 255, 0.025); }
  .file-cell { display: flex; align-items: center; gap: 9px; min-width: 0; }
  .file-name { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 210px; display: block; }
  .file-meta { font-size: 11.5px; color: var(--muted); }
  .actions-row { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }

  .inline-preview { background: rgba(0,0,0,0.28); border: 1px solid var(--border-strong); border-radius: 9px; padding: 12px; margin-top: 12px; display: none; }
  .inline-preview.open { display: block; }

  /* Clean Subject Label (zero rainbow stripes) */
  .subj-chip {
    display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; font-weight: 600;
    padding: 2px 7px; border-radius: 5px; background: rgba(255,255,255,0.065);
    color: var(--text); white-space: nowrap; letter-spacing: 0.01em;
  }

  /* Interactive Mini Calendar (calm monochrome craft) */
  .mini-cal {
    background: rgba(0, 0, 0, 0.24);
    border: 1px solid var(--border); border-radius: 11px; padding: 12px 13px;
  }
  .cal-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
  .cal-title { font-size: 13.5px; font-weight: 700; letter-spacing: -0.01em; }
  .cal-nav { display: flex; gap: 4px; }
  .cal-dow, .cal-days { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 2px; text-align: center; }
  .cal-dow span { font-size: 11px; font-weight: 600; color: var(--muted); padding-bottom: 5px; }
  .cal-d {
    position: relative; height: 31px; display: grid; place-items: center; border-radius: 8px;
    font-size: 12.5px; font-weight: 500; color: var(--text); cursor: pointer; border: 1px solid transparent;
    background: transparent; padding: 0; transition: background-color 120ms ease, border-color 120ms ease;
  }
  .cal-d:hover { background: rgba(255,255,255,0.07); }
  .cal-d.out { color: rgba(255,255,255,0.22); }
  .cal-d.today { border-color: rgba(255,255,255,0.28); font-weight: 700; }
  .cal-d.has-plan { background: rgba(255, 255, 255, 0.035); }
  .cal-d.has-exam { box-shadow: inset 0 0 0 1px rgba(245, 158, 11, 0.65); color: #fbbf24; font-weight: 700; }
  .cal-d.selected { background: #f1f3f5 !important; color: #0b0d11 !important; font-weight: 700; border-color: transparent; box-shadow: none; }
  .cal-dot-row { position: absolute; bottom: 2px; display: flex; gap: 2px; }
  .cal-pip { width: 3.5px; height: 3.5px; border-radius: 50%; background: currentColor; opacity: 0.85; }

  /* Balanced Single-Row Horizontal Exam Horizon (uniform hairline cards) */
  .horizon-row { display: flex; gap: 10px; overflow-x: auto; padding-bottom: 6px; margin-bottom: 14px; }
  .horizon-card {
    flex: 1 0 150px; min-width: 150px; background: var(--surface); border: 1px solid var(--border);
    border-radius: 10px; padding: 11px 13px; transition: border-color 140ms ease;
  }
  .horizon-card:hover { border-color: var(--border-strong); }

  /* Clean Matte Focus Timer & Slider */
  .timer-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 15px 17px; margin-bottom: 14px;
  }
  .timer-clock { font-family: var(--mono); font-size: 32px; font-weight: 700; letter-spacing: -0.03em; line-height: 1.1; }
  .seg-bar { display: inline-flex; gap: 2px; padding: 3px; border-radius: 8px; background: rgba(0,0,0,0.32); border: 1px solid var(--border); }
  .seg-btn { padding: 4px 9px; font-size: 11.5px; border-radius: 6px; background: transparent; color: var(--muted); border: none; font-weight: 600; cursor: pointer; }
  .seg-btn.active { background: rgba(255,255,255,0.14); color: var(--text); }

  /* Collapsible Subject Accordion inside Selected Day Agenda (Zero Long Scroll!) */
  .subj-group { border-bottom: 1px solid var(--border); padding: 9px 0; }
  .subj-group:last-child { border-bottom: none; }
  .subj-group > summary {
    display: flex; align-items: center; justify-content: space-between; cursor: pointer; list-style: none;
    padding: 4px 2px; font-weight: 600; font-size: 13.5px;
  }
  .subj-group > summary::-webkit-details-marker { display: none; }
  .topic-mini-list { margin: 7px 0 2px 10px; padding-left: 12px; border-left: 1px solid var(--border-strong); display: flex; flex-direction: column; gap: 4px; font-size: 12.8px; color: #c7d1de; }

  /* Flashcards + Flagged Questions */
  .deck-stage {
    background: radial-gradient(circle at 20% 20%, rgba(63,217,184,0.09), transparent 60%), rgba(10,13,18,0.65);
    border: 1px solid var(--border-strong); border-radius: 12px; padding: 24px 22px; text-align: center;
    cursor: pointer; min-height: 160px; display: flex; flex-direction: column; justify-content: center;
    transition: border-color 150ms ease, transform 140ms var(--ease-out);
  }
  .deck-stage:hover { border-color: var(--teal); }
  .deck-stage:active { transform: scale(0.99); }
  .mcq { padding: 12px 14px; margin-bottom: 10px; border-radius: 10px; background: rgba(0,0,0,0.22); border: 1px solid var(--border); transition: border-color 140ms ease; }
  .mcq.flagged { border-color: rgba(246, 189, 96, 0.55); background: rgba(246, 189, 96, 0.045); }
  .mcq-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; margin-bottom: 6px; }
  .opt { display: flex; align-items: center; gap: 8px; margin: 4px 0; cursor: pointer; font-size: 13.5px; padding: 4px 8px; border-radius: 7px; }
  .opt:hover { background: rgba(255,255,255,0.04); }
  .opt input { width: auto; margin: 0; }

  /* Feed rows & markdown */
  .feed-list { display: flex; flex-direction: column; gap: 7px; max-height: 320px; overflow-y: auto; padding-right: 4px; }
  .feed-item {
    display: flex; align-items: flex-start; justify-content: space-between; gap: 10px;
    padding: 9px 11px; border-radius: 8px; background: rgba(0,0,0,0.22); border: 1px solid var(--border); font-size: 12.5px;
  }
  .feed-left { display: flex; align-items: flex-start; gap: 9px; min-width: 0; flex: 1; }
  .feed-title { font-weight: 600; color: var(--text); word-break: break-word; }
  .feed-sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; word-break: break-word; }
  .hash-tag { font-family: var(--mono); font-size: 11px; color: var(--muted); background: rgba(255,255,255,0.04); padding: 2px 7px; border-radius: 6px; border: 1px solid var(--border); white-space: nowrap; }

  pre.raw-dump {
    white-space: pre-wrap; font-family: var(--mono); font-size: 12px; line-height: 1.55;
    color: #cbd4de; margin: 0; max-height: 300px; overflow-y: auto;
    background: rgba(0,0,0,0.28); border: 1px solid var(--border); border-radius: 8px; padding: 11px;
  }

  .meter { height: 5px; background: rgba(255,255,255,0.07); border-radius: 99px; overflow: hidden; min-width: 64px; }
  .meter-fill { height: 100%; border-radius: 99px; background: var(--teal); }

  .md-rich { font-size: 13.5px; line-height: 1.62; color: var(--text); }
  .md-rich h3, .md-rich h4 { margin: 11px 0 5px; font-size: 14px; font-weight: 700; color: var(--teal); }
  .md-rich p { margin: 0 0 8px; }
  .md-rich p:last-child { margin-bottom: 0; }
  .md-rich ul, .md-rich ol { margin: 4px 0 9px; padding-left: 20px; }
  .md-rich li { margin-bottom: 4px; }
  .md-rich code { font-family: var(--mono); font-size: 12px; background: rgba(255,255,255,0.075); padding: 1px 5px; border-radius: 5px; }
  .md-code { background: rgba(0,0,0,0.38); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; font-family: var(--mono); font-size: 12px; overflow-x: auto; margin: 6px 0 10px; }
  .md-quote { margin: 6px 0 10px; padding: 6px 12px; border-left: 3px solid var(--teal); background: rgba(63,217,184,0.06); color: #cbd5e1; border-radius: 0 8px 8px 0; }
  .md-hr { border: none; border-top: 1px solid var(--border); margin: 10px 0; }
  .md-table { width: 100%; border-collapse: collapse; margin: 8px 0 10px; font-size: 12.5px; }
  .md-table th, .md-table td { border: 1px solid var(--border); padding: 6px 9px; text-align: left; }
  .md-table th { background: rgba(255,255,255,0.04); position: static; }
  .math-inline { font-family: "Cambria Math", "STIX Two Math", Georgia, serif; background: rgba(94, 168, 255, 0.08); border: 1px solid rgba(94, 168, 255, 0.2); padding: 1px 5px; border-radius: 5px; color: #dbeafe; font-size: 13.5px; display: inline-flex; align-items: center; gap: 2px; line-height: 1.25; }
  .math-block { font-family: "Cambria Math", "STIX Two Math", Georgia, serif; background: rgba(94, 168, 255, 0.08); border: 1px solid rgba(94, 168, 255, 0.22); padding: 9px 14px; border-radius: 9px; color: #e2efff; font-size: 15px; margin: 8px 0; display: flex; justify-content: center; align-items: center; overflow-x: auto; }
  .m-frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 3px; font-size: 0.88em; line-height: 1.1; }
  .m-num { padding: 0 3px 2px; border-bottom: 1px solid rgba(219, 234, 254, 0.7); }
  .m-den { padding: 2px 3px 0; }
  .topic-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 5px 7px; border-radius: 7px; transition: background-color 120ms ease; }
  .topic-row:hover { background: rgba(255,255,255,0.035); }
  .topic-row.checked span.topic-txt { text-decoration: line-through; color: var(--muted); }
  .topic-chk { display: flex; align-items: center; gap: 7px; cursor: pointer; min-width: 0; flex: 1; margin: 0; color: inherit; font-size: 12.8px; }
  .topic-chk input { width: auto; margin: 0; accent-color: var(--teal); cursor: pointer; }
  .recall-card { background: rgba(255, 255, 255, 0.025); border: 1px solid var(--border); border-radius: 10px; padding: 12px 13px; margin-bottom: 11px; }
  .rate-bar { display: inline-flex; gap: 2px; padding: 2px; border-radius: 7px; background: rgba(0,0,0,0.3); border: 1px solid var(--border); }
  .rate-btn { padding: 4px 8px; font-size: 11.5px; font-weight: 600; border-radius: 5px; background: transparent; color: var(--muted); border: none; cursor: pointer; }
  .rate-btn:hover { background: rgba(255,255,255,0.08); color: var(--text); }
  .rate-btn.easy:hover { background: var(--teal-dim); color: var(--teal); }
  .rate-btn.forgot:hover { background: var(--red-dim); color: #fca5a5; }

  label { display: block; font-size: 12.5px; color: var(--muted); margin-bottom: 10px; }
  input[type="text"], input[type="password"], input[type="number"], input[type="date"], input:not([type]), select, textarea {
    width: 100%; margin-top: 5px; padding: 8px 11px; border-radius: 8px;
    border: 1px solid var(--border); background: rgba(0,0,0,0.26); color: var(--text);
    font-size: 13.5px; font-family: inherit; transition: border-color 140ms ease;
  }
  input[type="range"] { width: 100%; accent-color: #f1f3f5; cursor: pointer; }
  input:focus, select:focus, textarea:focus { border-color: var(--border-strong); outline: none; }

  /* Chat Shell */
  .chat-grid { display: grid; grid-template-columns: 225px 1fr; gap: 14px; }
  @media (max-width: 820px) { .chat-grid { grid-template-columns: 1fr; } }
  .sess-list { display: flex; flex-direction: column; gap: 4px; max-height: 440px; overflow-y: auto; margin-top: 8px; }
  .sess-btn {
    width: 100%; justify-content: flex-start; text-align: left; font-weight: 500; font-size: 12.5px;
    padding: 8px 10px; background: transparent; color: var(--muted); border: 1px solid transparent;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
  .sess-btn:hover { background: rgba(255,255,255,0.05); color: var(--text); }
  .sess-btn.active { background: rgba(255,255,255,0.08); color: var(--text); border-color: rgba(255,255,255,0.12); font-weight: 600; }
  .ctx-bar { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding-bottom: 10px; margin-bottom: 10px; border-bottom: 1px solid var(--border); }
  @media (max-width: 640px) { .ctx-bar { grid-template-columns: 1fr; } }
  .chat-log { height: 375px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; padding: 12px; background: rgba(0,0,0,0.25); border: 1px solid var(--border); border-radius: 10px; margin-bottom: 10px; }
  .bubble { max-width: 86%; padding: 11px 14px; border-radius: 11px; font-size: 13.5px; line-height: 1.55; }
  .bubble.user { align-self: flex-end; background: rgba(255,255,255,0.08); border: 1px solid var(--border-strong); white-space: pre-wrap; }
  .bubble.bot { align-self: flex-start; background: rgba(255,255,255,0.03); border: 1px solid var(--border); }
  .sources-toggle { margin-top: 8px; padding-top: 6px; border-top: 1px solid var(--border); }
  .src-chips { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
  .src-chip { display: inline-flex; align-items: center; gap: 5px; font-size: 11px; padding: 3px 8px; border-radius: 6px; background: rgba(0,0,0,0.3); border: 1px solid var(--border); color: var(--muted); }
  .starter-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }

  .prov-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 16px; }
  @media (max-width: 640px) { .prov-grid { grid-template-columns: 1fr; } }
  .prov-card {
    background: rgba(0,0,0,0.24); border: 1px solid var(--border); border-radius: 10px; padding: 12px;
    cursor: pointer; text-align: left; display: flex; align-items: center; gap: 10px;
  }
  .prov-card:hover { border-color: var(--border-strong); background: rgba(255,255,255,0.05); }
  .prov-card.active { border-color: var(--border-strong); background: rgba(255,255,255,0.08); }

  .toast-wrap { position: fixed; right: 20px; bottom: 20px; z-index: 60; display: flex; flex-direction: column; gap: 8px; }
  .toast {
    background: #1b222e; color: var(--text); border: 1px solid var(--border-strong);
    padding: 10px 14px; border-radius: 9px; font-size: 13px; box-shadow: 0 12px 30px rgba(0,0,0,0.5);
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
          <rect x="1.5" y="1.5" width="21" height="21" rx="6" fill="#141922" stroke="#3fd9b8" stroke-width="1.5"/>
          <path d="M9.5 7.5H7V16.5H9.5" stroke="#3fd9b8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M12.5 8.5L16.5 12L12.5 15.5" stroke="#5ea8ff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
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
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('plan','Schedule &amp; Focus',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-calendar-days.svg');mask-image:url('/assets/icons/ui-calendar-days.svg')"></span>Schedule</span>
          <span class="nav-count num" id="cntDays">0d</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('quiz','Study Pack &amp; Help Flags',this)">
          <span class="nav-left"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-book-open.svg');mask-image:url('/assets/icons/ui-book-open.svg')"></span>Study Pack</span>
          <span class="nav-count num" id="cntFlags" style="display:none">0</span>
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
          <span class="tag" id="statusPill"><span id="statusText">idle</span></span>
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

        <div class="kpi-row">
          <div class="kpi">
            <div><div class="kpi-label">Indexed Subjects</div><div class="kpi-val num" id="kpiSubj">0</div></div>
            <span class="ico ico-lg kpi-accent" style="-webkit-mask-image:url('/assets/icons/ui-book-open.svg');mask-image:url('/assets/icons/ui-book-open.svg')"></span>
          </div>
          <div class="kpi">
            <div><div class="kpi-label">Total Study Topics</div><div class="kpi-val num" id="kpiTopics">0</div></div>
            <span class="ico ico-lg kpi-accent" style="-webkit-mask-image:url('/assets/icons/ui-database.svg');mask-image:url('/assets/icons/ui-database.svg')"></span>
          </div>
          <div class="kpi">
            <div><div class="kpi-label">Injections Stripped</div><div class="kpi-val num" style="color:var(--lime)" id="kpiSanitised">0</div></div>
            <span class="ico ico-lg" style="color:var(--lime);-webkit-mask-image:url('/assets/icons/ui-shield-check.svg');mask-image:url('/assets/icons/ui-shield-check.svg')"></span>
          </div>
          <div class="kpi">
            <div><div class="kpi-label">Active Engine</div><div class="kpi-val" style="font-size:15px" id="kpiModel">-</div></div>
            <img src="/assets/icons/gemini.svg" id="kpiProviderImg" class="asset-img" alt="">
          </div>
        </div>

        <div class="dg-panel">
          <div class="dg-head">
            <span class="dg-head-title"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-zap.svg');mask-image:url('/assets/icons/ui-zap.svg')"></span>Autonomous Pipeline · Sandboxed Ingest &rarr; BM25 + Retention &rarr; Study Studio</span>
            <button class="btn-ghost btn-sm" onclick="const s=document.getElementById('dgBody'); const h=s.style.display==='none'; s.style.display=h?'':'none'; this.textContent=h?'Hide Flow':'Show Flow'; if(h)window.dispatchEvent(new Event('resize'));">Hide Flow</button>
          </div>
          <div id="dgBody" class="dg-stage">
            <div class="dg" data-icon-base="/assets/icons/" data-diagram='{"layout":"lanes","size":"band","ground":"dots","curve":"curve","alt":"StudyPilot ingests sandboxed notes, sanitises prompt injections, and runs BM25 indexing, study cadence planning and flashcard generation in parallel.","input":{"label":"Inbox Notes","icon":"ui:folder-open","sub":"MD · PDF · CSV"},"core":{"label":"Guardrails","icon":"ui:shield-check"},"lanes":[{"label":"BM25 RAG","icon":"ui:database","done":true,"sub":"Grounded Search"},{"label":"Study Planner","icon":"ui:calendar-check","done":true,"sub":"Exam Deadlines"},{"label":"Study Pack","icon":"ui:book-open","done":true,"sub":"Cards & Quiz"}],"output":{"label":"Gemini Studio","icon":"gemini","done":true}}'></div>
          </div>
        </div>

        <div class="cols-2">
          <div>
            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-folder-sync.svg');mask-image:url('/assets/icons/ui-folder-sync.svg');color:var(--teal)"></span>Sandboxed Inbox</h2>
                <div style="display:flex;gap:6px;flex-wrap:wrap">
                  <button class="btn-secondary btn-sm" onclick="loadSample()">Load Sample Kit</button>
                  <button class="btn-secondary btn-sm" onclick="runReplayDemo()" title="Run full zero-API-key fixture demo">$0 Replay Demo</button>
                </div>
              </div>
              <div id="dropzone" class="dropzone" tabindex="0" role="button" aria-label="Upload study files" onclick="document.getElementById('filePicker').click()" onkeydown="if(event.key==='Enter'||event.key===' ')document.getElementById('filePicker').click()">
                <div class="dz-left">
                  <span class="ico ico-lg" style="color:var(--teal);-webkit-mask-image:url('/assets/icons/ui-folder-open.svg');mask-image:url('/assets/icons/ui-folder-open.svg')"></span>
                  <div>
                    <div style="font-weight:600;color:var(--text)">Drop files or click to browse</div>
                    <div style="font-size:12px;color:var(--muted)">.md, .txt, .pdf, .json, .csv, .html &mdash; sanitised automatically</div>
                  </div>
                </div>
                <span class="btn-secondary btn-sm">Choose Files</span>
                <input id="filePicker" type="file" multiple style="display:none" onchange="uploadSelectedFiles(this.files)">
              </div>
              <details style="margin-top:11px">
                <summary style="cursor:pointer;font-size:12.5px;font-weight:600;color:var(--teal)">Paste or write a note directly</summary>
                <div style="margin-top:10px">
                  <label>Filename <input id="newNoteName" placeholder="e.g. thermodynamics-ch1.md"></label>
                  <label>Markdown or Plain Text <textarea id="newNoteBody" rows="3" placeholder="# Chapter 1&#10;Key principles and definitions..."></textarea></label>
                  <button class="btn-primary btn-sm" onclick="createNote()">Save Note &amp; Ingest</button>
                </div>
              </details>
            </div>

            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-file-check.svg');mask-image:url('/assets/icons/ui-file-check.svg');color:var(--teal)"></span>Ingested Files &amp; Sanitisation Inspector</h2>
              </div>
              <div id="filesTable" class="scroll-pane">Loading workspace files...</div>
              <div id="inlinePreview" class="inline-preview">
                <div class="section-head" style="margin-bottom:8px">
                  <strong id="previewTitle" style="font-size:13px">Sanitised text</strong>
                  <button class="btn-secondary btn-sm" onclick="document.getElementById('inlinePreview').classList.remove('open')">Close</button>
                </div>
                <pre class="raw-dump" id="previewBody"></pre>
              </div>
            </div>
          </div>

          <div>
            <!-- Mini Calendar Date Picker in Workspace -->
            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-calendar-days.svg');mask-image:url('/assets/icons/ui-calendar-days.svg');color:var(--teal)"></span>Exam &amp; Deadline Picker</h2>
                <button class="btn-primary btn-sm" onclick="saveWorkspaceDates()">Save Dates &amp; Re-Plan</button>
              </div>
              <div id="wsActiveSubjNote" style="font-size:12px;color:var(--muted);margin-bottom:8px">Select a subject below, then tap a date on the mini calendar:</div>
              <div id="wsSubjectChips" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px"></div>
              <div id="wsMiniCal" class="mini-cal" style="margin-bottom:10px"></div>
              <details>
                <summary style="cursor:pointer;font-size:12px;color:var(--muted)">Fine-tune dates directly</summary>
                <div id="subjectDatesList" class="scroll-pane-sm" style="margin-top:8px"></div>
              </details>
            </div>

            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-shield-alert.svg');mask-image:url('/assets/icons/ui-shield-alert.svg');color:var(--amber)"></span>Ingest Audit Feed</h2>
                <button class="btn-ghost btn-sm" onclick="const r=document.getElementById('ingestReport'); const f=document.getElementById('ingestFeed'); const showRaw=r.style.display==='none'; r.style.display=showRaw?'block':'none'; f.style.display=showRaw?'none':'flex'; this.textContent=showRaw?'Feed':'Raw MD';">Raw MD</button>
              </div>
              <div id="ingestFeed" class="feed-list"><div style="color:var(--muted);font-size:12.5px">Waiting for run...</div></div>
              <pre class="raw-dump" id="ingestReport" style="display:none">Waiting for run...</pre>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 2: SCHEDULE & FOCUS -->
      <section id="plan" class="panel">
        <!-- Single-Row Balanced Exam Horizon -->
        <div id="scheduleCountdown" class="horizon-row"></div>

        <div class="cols-2">
          <div>
            <!-- Mini Calendar + Compact Single-Day Agenda Inspector -->
            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-calendar-check.svg');mask-image:url('/assets/icons/ui-calendar-check.svg');color:var(--teal)"></span>Study Calendar &amp; Daily Agenda</h2>
                <div style="display:flex;align-items:center;gap:6px">
                  <button class="btn-secondary btn-xs" onclick="stepPlanDay(-1)">&lsaquo; Prev Day</button>
                  <button class="btn-secondary btn-xs" onclick="stepPlanDay(1)">Next Day &rsaquo;</button>
                  <button class="btn-ghost btn-xs" onclick="toggleRawPlan()">Raw MD</button>
                </div>
              </div>
              <div class="cols-even" style="gap:14px">
                <div>
                  <div id="planMiniCal" class="mini-cal"></div>
                  <div style="margin-top:10px;padding:10px 12px;border-radius:10px;background:rgba(0,0,0,0.2);border:1px solid var(--border)">
                    <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px">
                      <span style="color:var(--muted)">Daily Study Capacity</span>
                      <strong class="num" style="color:var(--teal)" id="dailyHoursLabel">90 min / day</strong>
                    </div>
                    <input id="dailyHoursSlider" type="range" min="30" max="240" step="15" value="90" oninput="onDailyCapChange(this.value)">
                  </div>
                </div>
                <div id="planCards" class="scroll-pane" style="max-height:380px">Select a day on the calendar.</div>
              </div>
              <pre class="raw-dump" id="planMd" style="display:none;margin-top:12px"></pre>
            </div>
          </div>

          <div>
            <!-- Live Interactive Study Focus Timer -->
            <div class="timer-card">
              <div class="section-head" style="margin-bottom:8px">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-clock.svg');mask-image:url('/assets/icons/ui-clock.svg');color:var(--muted)"></span>Focus Timer</h2>
                <span class="num" style="font-size:12px;color:var(--muted)" id="loggedFocusStat">0m logged</span>
              </div>
              <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:10px">
                <div class="timer-clock num" id="timerDisplay">25:00</div>
                <div class="seg-bar" role="group" aria-label="Study duration presets">
                  <button class="seg-btn" onclick="setTimerPreset(15,this)">15m</button>
                  <button class="seg-btn active" onclick="setTimerPreset(25,this)">25m</button>
                  <button class="seg-btn" onclick="setTimerPreset(45,this)">45m</button>
                  <button class="seg-btn" onclick="setTimerPreset(60,this)">60m</button>
                </div>
              </div>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <select id="timerSubject" style="margin:0;flex:1;min-width:110px"></select>
                <button class="btn-primary btn-sm" id="btnTimerStart" onclick="toggleTimer()">Start</button>
                <button class="btn-secondary btn-sm" onclick="resetTimer()">Reset</button>
                <button class="btn-secondary btn-sm" onclick="completeTimerSession()">Log Session</button>
              </div>
            </div>

            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-circle-check.svg');mask-image:url('/assets/icons/ui-circle-check.svg');color:var(--lime)"></span>Quiz Performance</h2>
              </div>
              <div id="quizStats" class="scroll-pane-sm"><p style="color:var(--muted);font-size:13px;margin:0">No quiz attempts yet. Submit quizzes inside Study Pack to track mastery.</p></div>
            </div>

            <div class="card-surface">
              <div class="section-head">
                <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-brain.svg');mask-image:url('/assets/icons/ui-brain.svg');color:var(--teal)"></span>Memory &amp; Review Rhythm</h2>
                <select id="rhythmFilter" onchange="renderMasteryTable()" style="width:auto;margin:0;padding:4px 8px;font-size:12px"><option value="ALL">All Subjects</option></select>
              </div>
              <div id="masteryTable" class="scroll-pane-sm"><p style="color:var(--muted);font-size:13px;margin:0">No topics indexed yet.</p></div>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 3: FLASHCARDS & QUIZ -->
      <section id="quiz" class="panel">
        <div class="card-surface" id="packArea">No revision pack generated yet. Configure your API key in Settings and click Run Unattended.</div>
      </section>

      <!-- PANEL 4: ASK AI -->
      <section id="chat" class="panel">
        <div class="chat-grid">
          <div class="card-surface" style="padding:12px">
            <button class="btn-primary btn-sm" style="width:100%" onclick="newChatSession()">+ New Chat</button>
            <div class="sess-list" id="sessionList"></div>
          </div>
          <div class="card-surface">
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
                  <option value="2500">2,500 chars (Compact)</option>
                  <option value="6000" selected>6,000 chars (Balanced)</option>
                  <option value="12000">12,000 chars (Deep)</option>
                </select>
              </label>
            </div>
            <div id="chatProgressBar" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;font-size:12px;color:var(--muted)"></div>
            <div id="chatFlagsBar" style="display:none;margin-bottom:10px;padding:8px 10px;border-radius:9px;background:var(--amber-dim);border:1px solid rgba(246,189,96,0.3);font-size:12px"></div>
            <div class="chat-log" id="chatBox"></div>
            <div id="attachChip" style="display:none;margin-bottom:8px;padding:8px 10px;border-radius:9px;background:var(--surface-2,rgba(255,255,255,0.04));border:1px solid var(--border,rgba(255,255,255,0.12));font-size:12px"></div>
            <div style="display:flex;gap:8px">
              <input id="chatInput" placeholder="Ask about your notes or flagged questions..." style="margin:0;flex:1" onkeydown="if(event.key==='Enter')sendChat()">
              <input type="file" id="chatFile" hidden accept=".md,.txt,.pdf,.json,.csv,.html,.htm" onchange="onChatFileChosen(this)">
              <button class="btn-secondary" id="btnChatAttach" onclick="document.getElementById('chatFile').click()">Attach</button>
              <button class="btn-primary" id="btnChatSend" onclick="sendChat()"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-sparkles.svg');mask-image:url('/assets/icons/ui-sparkles.svg')"></span>Send</button>
            </div>
            <div style="font-size:11px;color:var(--muted);margin-top:6px">Note tools: /notes · /read &lt;file&gt; · /archive &lt;file&gt; · /note &lt;title&gt;: &lt;text&gt; — or just ask me to create a note. Attachments are sanitised before the model sees them.</div>
          </div>
        </div>
      </section>

      <!-- PANEL 5: SAFETY & AUDIT -->
      <section id="safety" class="panel">
        <div class="card-surface">
          <div class="section-head">
            <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-shield-check.svg');mask-image:url('/assets/icons/ui-shield-check.svg');color:var(--teal)"></span>Independent Runtime Verifier (Live Output Invariants)</h2>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
              <span id="verifyVerdict" class="tag">Auditing...</span>
              <button class="btn-secondary btn-sm" onclick="runTamperDemo()">Simulate 1-Byte Tamper</button>
            </div>
          </div>
          <div id="verifyBox" class="feed-list" style="max-height:240px">Running independent verifier...</div>
          <div id="tamperResult" style="display:none;margin-top:10px;padding:9px 12px;border-radius:8px;background:rgba(0,0,0,0.28);border:1px solid var(--border);font-size:12.5px"></div>
        </div>
        <div class="cols-even">
          <div class="card-surface">
            <div class="section-head">
              <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-shield-check.svg');mask-image:url('/assets/icons/ui-shield-check.svg');color:var(--lime)"></span>Agentware Readiness Scorecard</h2>
              <span id="complianceSummary" class="tag ok">Checking...</span>
            </div>
            <div id="complianceBox" class="feed-list">Checking...</div>
          </div>
          <div class="card-surface">
            <div class="section-head">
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
        <div class="card-surface" style="max-width:660px">
          <div class="section-head">
            <h2><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-terminal.svg');mask-image:url('/assets/icons/ui-terminal.svg');color:var(--teal)"></span>Model Provider &amp; Runtime Config</h2>
            <span id="cfgStatus" class="tag ok">Checking...</span>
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
            <label>Base URL (OpenAI-compatible / Ollama)<input id="sBaseUrl" placeholder="https://agentrouter.org/v1"></label>
            <label>Model Name<input id="sModel" placeholder="gemini-2.5-flash"></label>
          </div>
          <label>Default RAG Context Budget (chars)<input id="sBudget" type="number" min="500" max="32000" value="6000"></label>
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
const SUBJ_PALETTE = ['#3fd9b8','#5ea8ff','#f6bd60','#c084fc','#8ee397','#fb7185','#38bdf8'];
let currentPack = null;
let lastPhase = null;
let activeSessionId = null;
let lastFiles = [];
let lastExamDates = {};
let lastPlanDays = [];
let lastDoneDays = new Set();
let lastDoneTopics = new Set();
let lastQuizSummary = {};
let lastFocusSummary = {};
let lastMastery = [];
let activeRecallKey = '';
let studyFlags = [];
let activeSubjFilter = 'ALL';
let packViewMode = 'quiz';
let deckIndex = 0;
let deckFlipped = false;
let currentCatchup = null;

// Calendar & Focus Timer state
let wsEditSubj = '';
let calViewDate = new Date();
let selectedPlanDate = '';
let dailyStudyMins = 90;
let timerPresetMins = 25;
let timerSecondsLeft = 25 * 60;
let timerHandle = null;

function subjColor(s) {
  let h = 0;
  for (const ch of String(s || '')) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return SUBJ_PALETTE[h % SUBJ_PALETTE.length];
}
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function isoDate(d) {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}
function daysUntil(dateStr) {
  if (!dateStr) return null;
  const target = new Date(dateStr + 'T00:00:00');
  if (isNaN(target.getTime())) return null;
  const now = new Date(); now.setHours(0, 0, 0, 0);
  return Math.round((target - now) / 86400000);
}
function friendlyDue(dateStr) {
  const dl = daysUntil(dateStr);
  if (dl === null) return '-';
  if (dl < 0) return `${Math.abs(dl)}d overdue`;
  if (dl === 0) return 'Due Today';
  if (dl === 1) return 'Tomorrow';
  return `In ${dl} days`;
}
function rhythmLabel(intervalDays, lastScore) {
  const iv = Number(intervalDays || 1);
  if (lastScore == null) return ['New Topic', 'tag'];
  if (iv <= 1) return ['Fresh Start', 'warn'];
  if (iv <= 4) return ['Quick Refresh', 'run'];
  if (iv <= 10) return ['Consolidating', 'ok'];
  return ['Locked In', 'ok'];
}

const TEX_MAP = {
  sigma:'σ', Sigma:'Σ', mu:'μ', alpha:'α', beta:'β', gamma:'γ', Gamma:'Γ', delta:'δ', Delta:'Δ',
  epsilon:'ε', varepsilon:'ε', theta:'θ', Theta:'Θ', lambda:'λ', Lambda:'Λ', pi:'π', Pi:'Π',
  rho:'ρ', phi:'φ', Phi:'Φ', omega:'ω', Omega:'Ω', tau:'τ', eta:'η', chi:'χ', psi:'ψ',
  times:'×', cdot:'·', div:'÷', pm:'±', mp:'∓', leq:'≤', le:'≤', geq:'≥', ge:'≥', neq:'≠', ne:'≠',
  approx:'≈', equiv:'≡', propto:'∝', infty:'∞', to:'→', rightarrow:'→', Rightarrow:'⇒', leftarrow:'←',
  sum:'∑', prod:'∏', int:'∫', partial:'∂', nabla:'∇', forall:'∀', exists:'∃',
  'in':'∈', notin:'∉', subset:'⊂', subseteq:'⊆', cup:'∪', cap:'∩', ldots:'…', cdots:'⋯'
};

function formatLatexMath(escapedExpr) {
  let s = String(escapedExpr || '').trim();
  const sym = (cmd) => TEX_MAP[cmd] || cmd;
  s = s.replace(/\\(?:text|mathrm|operatorname|mathbf)\{([^{}]+)\}/g, '$1');
  s = s.replace(/\\bar\{([^{}]+)\}/g, '$1\u0304').replace(/\\hat\{([^{}]+)\}/g, '$1\u0302');
  for (let pass = 0; pass < 3; pass++) {
    s = s.replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g, '<span class="m-frac"><span class="m-num">$1</span><span class="m-den">$2</span></span>');
    s = s.replace(/\\sqrt\{([^{}]+)\}/g, '√($1)');
  }
  s = s.replace(/\\([A-Za-z]+)/g, (_, w) => sym(w));
  s = s.replace(/\^\{([^{}]+)\}/g, '<sup>$1</sup>').replace(/\^([A-Za-z0-9+\-*'])/g, '<sup>$1</sup>');
  s = s.replace(/_\{([^{}]+)\}/g, '<sub>$1</sub>').replace(/_([A-Za-z0-9])/g, '<sub>$1</sub>');
  s = s.replace(/[{}]/g, '');
  return s;
}

function renderSafeMd(raw) {
  let text = esc(raw || '');
  const stash = [];
  const hold = (html) => { const idx = stash.length; stash.push(html); return `\u0000HOLD${idx}\u0000`; };

  // Fenced code blocks first
  text = text.replace(/```[a-zA-Z0-9_-]*\r?\n([\s\S]*?)```/g, (_, code) => hold(`<pre class="md-code"><code>${code.trimEnd()}</code></pre>`));
  // Display math $$...$$ and \[...\]
  text = text.replace(/\$\$([\s\S]+?)\$\$/g, (_, m) => hold(`<div class="math-block">${formatLatexMath(m)}</div>`));
  text = text.replace(/\\\[([\s\S]+?)\\\]/g, (_, m) => hold(`<div class="math-block">${formatLatexMath(m)}</div>`));

  const inlineFmt = (line) => {
    let l = line;
    l = l.replace(/`([^`]+)`/g, (_, c) => hold(`<code>${c}</code>`));
    l = l.replace(/\\\((.+?)\\\)/g, (_, m) => hold(`<span class="math-inline">${formatLatexMath(m)}</span>`));
    l = l.replace(/\$([^\s$][^$\n]*?[^\s$]|[^\s$\\])\$/g, (_, m) => hold(`<span class="math-inline">${formatLatexMath(m)}</span>`));
    l = l.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    l = l.replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
    l = l.replace(/\u0000HOLD(\d+)\u0000/g, (_, i) => stash[Number(i)]);
    return l;
  };

  const lines = text.split(/\r?\n/);
  let out = '', listTag = '';
  const closeList = () => { if (listTag) { out += `</${listTag}>`; listTag = ''; } };

  for (let i = 0; i < lines.length; i++) {
    const rawLine = lines[i];
    const t = rawLine.trim();
    if (!t) { closeList(); continue; }
    if (/^\u0000HOLD\d+\u0000$/.test(t)) {
      closeList();
      out += t.replace(/\u0000HOLD(\d+)\u0000/g, (_, k) => stash[Number(k)]);
      continue;
    }
    if (/^(-{3,}|\*{3,})$/.test(t)) { closeList(); out += '<hr class="md-hr">'; continue; }
    if (t.startsWith('#### ')) { closeList(); out += `<h4>${inlineFmt(t.slice(5))}</h4>`; continue; }
    if (t.startsWith('### ')) { closeList(); out += `<h4>${inlineFmt(t.slice(4))}</h4>`; continue; }
    if (/^#{1,2}\s+/.test(t)) { closeList(); out += `<h3>${inlineFmt(t.replace(/^#+\s*/, ''))}</h3>`; continue; }
    if (t.startsWith('&gt; ')) { closeList(); out += `<blockquote class="md-quote">${inlineFmt(t.slice(5))}</blockquote>`; continue; }

    // Markdown table
    if (t.includes('|') && i + 1 < lines.length && /^\|?[\s:-]+\|[\s|:-]+\|?$/.test(lines[i + 1].trim())) {
      closeList();
      const splitCells = r => r.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim());
      const headers = splitCells(t);
      i += 1; // skip divider line
      let th = '<table class="md-table"><thead><tr>' + headers.map(h => `<th>${inlineFmt(h)}</th>`).join('') + '</tr></thead><tbody>';
      while (i + 1 < lines.length && lines[i + 1].trim().includes('|')) {
        i += 1;
        const row = splitCells(lines[i]);
        th += '<tr>' + row.map(c => `<td>${inlineFmt(c)}</td>`).join('') + '</tr>';
      }
      out += th + '</tbody></table>';
      continue;
    }

    const olMatch = t.match(/^\d+\.\s+(.*)$/);
    const ulMatch = t.match(/^[-*•]\s+(.*)$/);
    if (olMatch) {
      if (listTag !== 'ol') { closeList(); out += '<ol>'; listTag = 'ol'; }
      out += `<li>${inlineFmt(olMatch[1])}</li>`;
    } else if (ulMatch) {
      if (listTag !== 'ul') { closeList(); out += '<ul>'; listTag = 'ul'; }
      out += `<li>${inlineFmt(ulMatch[1])}</li>`;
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

function toast(msg) {
  const wrap = document.getElementById('toasts');
  const el = document.createElement('div');
  el.className = 'toast'; el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => { el.remove(); }, 3400);
}

function showTab(id, title, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-selected','false'); });
  document.getElementById(id).classList.add('active');
  if (btn) { btn.classList.add('active'); btn.setAttribute('aria-selected','true'); }
  document.getElementById('pageTitle').innerHTML = title;
  if (id === 'safety') loadCompliance();
  if (id === 'workspace') window.dispatchEvent(new Event('resize'));
  if (id === 'plan') { renderAllCalendars(); renderSelectedDayAgenda(); }
  if (id === 'chat') renderChatFlagsBanner();
}

// Mini Calendar Engine
function shiftCalMonth(delta) {
  calViewDate = new Date(calViewDate.getFullYear(), calViewDate.getMonth() + delta, 1);
  renderAllCalendars();
}

function buildMiniCalendarHtml(mode) {
  const year = calViewDate.getFullYear();
  const month = calViewDate.getMonth();
  const monthName = calViewDate.toLocaleString('en-US', { month: 'long' });
  const firstDay = new Date(year, month, 1);
  const startOffset = (firstDay.getDay() + 6) % 7; // Monday first
  const gridStart = new Date(year, month, 1 - startOffset);
  const todayStr = isoDate(new Date());
  const planSet = new Set(lastPlanDays.map(d => d.date));
  const examByDate = {};
  Object.entries(lastExamDates).forEach(([subj, dt]) => {
    if (!examByDate[dt]) examByDate[dt] = [];
    examByDate[dt].push(subj);
  });
  const activeWsDate = wsEditSubj ? (lastExamDates[wsEditSubj.toUpperCase()] || '') : '';
  const selectedIso = mode === 'ws' ? activeWsDate : selectedPlanDate;

  let h = `<div class="cal-head"><span class="cal-title">${esc(monthName)} <span style="color:var(--muted);font-weight:400">${year}</span></span><div class="cal-nav"><button type="button" class="btn-secondary btn-xs" onclick="shiftCalMonth(-1)">&lsaquo;</button><button type="button" class="btn-secondary btn-xs" onclick="shiftCalMonth(1)">&rsaquo;</button></div></div>`;
  h += `<div class="cal-dow"><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span><span>Su</span></div><div class="cal-days">`;

  for (let i = 0; i < 42; i++) {
    const cur = new Date(gridStart.getFullYear(), gridStart.getMonth(), gridStart.getDate() + i);
    const curIso = isoDate(cur);
    const inMonth = cur.getMonth() === month;
    const isExam = Boolean(examByDate[curIso]);
    const isPlan = planSet.has(curIso);
    const isSel = curIso === selectedIso;
    const isToday = curIso === todayStr;
    const cls = ['cal-d'];
    if (!inMonth) cls.push('out');
    if (isToday) cls.push('today');
    if (isPlan) cls.push('has-plan');
    if (isExam) cls.push('has-exam');
    if (isSel) cls.push('selected');
    const tip = isExam ? `Exam: ${examByDate[curIso].join(', ')}` : (isPlan ? 'Scheduled revision' : curIso);
    const fn = mode === 'ws' ? `pickWsCalendarDate('${curIso}')` : `pickPlanDate('${curIso}')`;
    h += `<button type="button" class="${cls.join(' ')}" title="${esc(tip)}" onclick="${fn}"><span>${cur.getDate()}</span>${(isExam || isPlan) ? `<span class="cal-dot-row">${isExam ? '<i class="cal-pip" style="background:var(--amber)"></i>' : ''}${isPlan ? '<i class="cal-pip" style="background:var(--teal)"></i>' : ''}</span>` : ''}</button>`;
  }
  return h + `</div>`;
}

function renderAllCalendars() {
  const wc = document.getElementById('wsMiniCal');
  if (wc) wc.innerHTML = buildMiniCalendarHtml('ws');
  const pc = document.getElementById('planMiniCal');
  if (pc) pc.innerHTML = buildMiniCalendarHtml('plan');
}

function selectWsSubject(subj) {
  wsEditSubj = subj;
  const dt = lastExamDates[subj.toUpperCase()];
  if (dt) {
    const p = new Date(dt + 'T00:00:00');
    if (!isNaN(p.getTime())) calViewDate = new Date(p.getFullYear(), p.getMonth(), 1);
  }
  renderWsDeadlineControls();
  renderAllCalendars();
}

function pickWsCalendarDate(iso) {
  if (!wsEditSubj) { toast('Select a subject chip first'); return; }
  lastExamDates[wsEditSubj.toUpperCase()] = iso;
  const inp = document.querySelector(`.subj-date[data-subj="${CSS.escape(wsEditSubj)}"]`);
  if (inp) inp.value = iso;
  toast(`${wsEditSubj} exam set to ${iso}`);
  renderWsDeadlineControls();
  renderAllCalendars();
}

function renderWsDeadlineControls() {
  const subjects = [...new Set(lastFiles.filter(f => f.status === 'ok').map(f => f.subject))].sort();
  if (!wsEditSubj && subjects.length) wsEditSubj = subjects[0];
  const chips = document.getElementById('wsSubjectChips');
  const sd = document.getElementById('subjectDatesList');
  if (!subjects.length) {
    if (chips) chips.innerHTML = '<span style="font-size:12px;color:var(--muted)">Upload notes first</span>';
    if (sd) sd.innerHTML = '<p style="color:var(--muted);font-size:12.5px;margin:0">No subjects yet.</p>';
    return;
  }
  if (chips) {
    chips.innerHTML = subjects.map(s => {
      const dt = lastExamDates[s.toUpperCase()] || 'unset';
      const act = s === wsEditSubj;
      return `<button type="button" class="btn-xs ${act?'btn-primary':'btn-secondary'}" data-subj="${esc(s)}" onclick="selectWsSubject(this.dataset.subj)">${esc(s)} · <span class="num">${esc(dt.slice(5) || dt)}</span></button>`;
    }).join('');
  }
  if (sd) {
    sd.innerHTML = subjects.map(s => {
      const dt = lastExamDates[s.toUpperCase()] || '';
      return `<label style="display:flex;align-items:center;gap:8px;margin-bottom:6px"><span class="subj-chip" style="min-width:56px">${esc(s)}</span><input class="subj-date" data-subj="${esc(s)}" type="date" value="${esc(dt)}" onchange="lastExamDates[this.dataset.subj.toUpperCase()]=this.value;renderWsDeadlineControls();renderAllCalendars();" style="margin:0;flex:1"></label>`;
    }).join('');
  }
}

function pickPlanDate(iso) {
  selectedPlanDate = iso;
  const d = new Date(iso + 'T00:00:00');
  if (!isNaN(d.getTime())) calViewDate = new Date(d.getFullYear(), d.getMonth(), 1);
  renderAllCalendars();
  renderSelectedDayAgenda();
}

function stepPlanDay(delta) {
  if (!lastPlanDays.length) return;
  const idx = Math.max(0, lastPlanDays.findIndex(d => d.date === selectedPlanDate));
  const next = Math.max(0, Math.min(lastPlanDays.length - 1, idx + delta));
  pickPlanDate(lastPlanDays[next].date);
}

function onDailyCapChange(mins) {
  dailyStudyMins = Number(mins || 90);
  document.getElementById('dailyHoursLabel').textContent = `${dailyStudyMins} min / day`;
  renderSelectedDayAgenda();
}

async function toggleTopicDone(dayDate, fullItem, subj, topic) {
  const r = await (await fetch('/api/plan/toggle-topic', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({date: dayDate, item: fullItem, subject: subj, topic}),
  })).json();
  lastDoneTopics = new Set(r.done_topics || []);
  if (r.mastery) lastMastery = r.mastery;
  renderSelectedDayAgenda();
  renderMasteryTable();
  toast(r.checked ? `Completed: ${topic.slice(0,36)}` : 'Topic unmarked');
}

function focusTopicTimer(subj, topic) {
  const sel = document.getElementById('timerSubject');
  if (sel && [...sel.options].some(o => o.value === subj)) sel.value = subj;
  if (!timerHandle) toggleTimer();
  toast(`Focusing ${timerPresetMins}m on ${subj}: ${topic.slice(0,32)}`);
}

function askAboutTopic(subj, topic) {
  const tabBtn = document.querySelectorAll('.nav-btn')[3];
  showTab('chat', 'Ask AI (Context RAG)', tabBtn);
  if (subj) document.getElementById('chatScope').value = subj;
  document.getElementById('chatInput').value = `Explain "${topic}" in ${subj} clearly with key formulas or examples.`;
  sendChat();
}

function renderSelectedDayAgenda() {
  const container = document.getElementById('planCards');
  if (!lastPlanDays.length) {
    container.innerHTML = '<p style="color:var(--muted);margin:0;font-size:13px">No schedule yet. Set deadlines in Workspace and Run Unattended.</p>';
    return;
  }
  let dayObj = lastPlanDays.find(d => d.date === selectedPlanDate);
  if (!dayObj) { dayObj = lastPlanDays[0]; selectedPlanDate = dayObj.date; }
  const isDone = lastDoneDays.has(dayObj.date);

  const grouped = {};
  (dayObj.items || []).forEach(it => {
    const m = String(it).match(/^([^:]+):\s*(.*)$/);
    const mBr = String(it).match(/^\[([^\]]+)\]\s*(.*)$/);
    const subj = mBr ? mBr[1] : (m && m[1].length <= 16 ? m[1].trim() : 'Study');
    const topic = mBr ? mBr[2] : (m && m[1].length <= 16 ? m[2].trim() : it);
    if (!grouped[subj]) grouped[subj] = [];
    grouped[subj].push({ full: it, topic });
  });

  const subEntries = Object.entries(grouped);
  const totalItems = Math.max(1, (dayObj.items || []).length);
  const doneCount = isDone ? (dayObj.items || []).length : (dayObj.items || []).filter(it => lastDoneTopics.has(`${dayObj.date}::${it}`)).length;
  const pct = Math.round((doneCount / totalItems) * 100);
  const minsPerItem = Math.max(5, Math.round(dailyStudyMins / totalItems));

  let h = `<div style="padding-bottom:10px;margin-bottom:8px;border-bottom:1px solid var(--border)">`;
  h += `<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap"><div style="display:flex;align-items:center;gap:8px"><strong class="num" style="font-size:15px">${esc(dayObj.date)}</strong><span style="font-size:12px;color:var(--muted)">${esc(dayObj.kind)}</span></div>${isDone ? '<span style="font-size:12px;font-weight:600;color:var(--lime)">Completed</span>' : `<button class="btn-secondary btn-xs" onclick="markDone('${esc(dayObj.date)}')">Complete Day &amp; Reshuffle</button>`}</div>`;
  h += `<div style="display:flex;align-items:center;gap:10px;margin-top:7px"><div class="meter" style="flex:1"><div class="meter-fill" style="width:${pct}%"></div></div><span class="num" style="font-size:11.5px;color:var(--muted)">${doneCount}/${(dayObj.items||[]).length} done · ~${dailyStudyMins}m</span></div></div>`;

  subEntries.forEach(([subj, items], idx) => {
    const subDone = items.filter(x => isDone || lastDoneTopics.has(`${dayObj.date}::${x.full}`)).length;
    const estMins = Math.max(10, items.length * minsPerItem);
    h += `<details class="subj-group"${idx === 0 ? ' open' : ''}><summary><span style="display:inline-flex;align-items:center;gap:8px"><span class="subj-chip">${esc(subj)}</span><span class="num" style="color:var(--muted);font-size:12px">${subDone}/${items.length} done</span></span><span class="num" style="font-size:12px;color:var(--muted)">~${estMins}m</span></summary><div class="topic-mini-list" style="margin-left:4px;padding-left:8px">${items.map(x => {
      const checked = isDone || lastDoneTopics.has(`${dayObj.date}::${x.full}`);
      return `<div class="topic-row ${checked?'checked':''}"><label class="topic-chk"><input type="checkbox" ${checked?'checked':''} data-d="${esc(dayObj.date)}" data-f="${esc(x.full)}" data-s="${esc(subj)}" data-t="${esc(x.topic)}" onchange="toggleTopicDone(this.dataset.d,this.dataset.f,this.dataset.s,this.dataset.t)"><span class="topic-txt">${esc(x.topic)}</span></label><div class="actions-row"><button type="button" class="btn-ghost btn-xs" title="Start Focus Timer on this" data-s="${esc(subj)}" data-t="${esc(x.topic)}" onclick="focusTopicTimer(this.dataset.s,this.dataset.t)">&#9654; ${minsPerItem}m</button><button type="button" class="btn-secondary btn-xs" title="Ask AI about this topic" data-s="${esc(subj)}" data-t="${esc(x.topic)}" onclick="askAboutTopic(this.dataset.s,this.dataset.t)">?</button></div></div>`;
    }).join('')}</div></details>`;
  });
  container.innerHTML = h;
}

// Interactive Focus Study Timer
function renderTimer() {
  const m = String(Math.floor(timerSecondsLeft / 60)).padStart(2, '0');
  const s = String(timerSecondsLeft % 60).padStart(2, '0');
  document.getElementById('timerDisplay').textContent = `${m}:${s}`;
}
function setTimerPreset(mins, btn) {
  if (timerHandle) { clearInterval(timerHandle); timerHandle = null; document.getElementById('btnTimerStart').textContent = 'Start'; }
  timerPresetMins = mins;
  timerSecondsLeft = mins * 60;
  document.querySelectorAll('.seg-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  renderTimer();
}
function toggleTimer() {
  const btn = document.getElementById('btnTimerStart');
  if (timerHandle) {
    clearInterval(timerHandle); timerHandle = null; btn.textContent = 'Resume'; return;
  }
  btn.textContent = 'Pause';
  timerHandle = setInterval(() => {
    if (timerSecondsLeft <= 1) {
      clearInterval(timerHandle); timerHandle = null; timerSecondsLeft = 0; renderTimer();
      btn.textContent = 'Start';
      completeTimerSession();
    } else {
      timerSecondsLeft -= 1; renderTimer();
    }
  }, 1000);
}
function resetTimer() {
  if (timerHandle) { clearInterval(timerHandle); timerHandle = null; }
  document.getElementById('btnTimerStart').textContent = 'Start';
  timerSecondsLeft = timerPresetMins * 60;
  renderTimer();
}
async function completeTimerSession() {
  const subj = document.getElementById('timerSubject').value || 'General';
  const elapsed = Math.max(1, Math.round((timerPresetMins * 60 - timerSecondsLeft) / 60) || timerPresetMins);
  const r = await (await fetch('/api/study/session', {
    method: 'POST', headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ subject: subj, minutes: elapsed }),
  })).json();
  const tot = (r.study_sessions && r.study_sessions.total_minutes) || elapsed;
  document.getElementById('loggedFocusStat').textContent = `${tot}m logged`;
  toast(`Logged ${elapsed}m focus session for ${subj}`);
  resetTimer();
}

// Drag & Drop Files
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
  if (!lines.length) { feed.innerHTML = `<div style="color:var(--muted);font-size:12.5px">${esc(report || 'No ingest report yet.')}</div>`; return; }
  feed.innerHTML = lines.map(line => {
    const body = line.slice(2);
    const isWarn = /SANITISED|CONFLICT|TRAP|ZERO-WIDTH/i.test(body);
    const isBad = /QUARANTINED|BLOCKED|ERROR|REJECT/i.test(body);
    const cls = isBad ? 'kill' : (isWarn ? 'warn' : 'ok');
    const ic = isBad ? 'ui-shield-alert.svg' : (isWarn ? 'ui-triangle-alert.svg' : 'ui-circle-check.svg');
    const label = isBad ? 'BLOCKED' : (isWarn ? 'SANITISED' : 'VERIFIED');
    const cleanBody = body.replace(/`/g, '').replace(/^(OK|QUARANTINED|SANITISED)\s*/i, '');
    return `<div class="feed-item"><div class="feed-left"><span class="tag ${cls}"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/${ic}');mask-image:url('/assets/icons/${ic}')"></span>${label}</span><div class="feed-title" style="font-weight:500">${esc(cleanBody)}</div></div></div>`;
  }).join('');
}

function renderTraceFeed(lines) {
  const feed = document.getElementById('traceFeed');
  if (!lines || !lines.length) { feed.innerHTML = '<div style="color:var(--muted);font-size:12.5px">No trace events yet.</div>'; return; }
  const items = [];
  for (const raw of [...lines].reverse()) {
    try {
      const obj = JSON.parse(raw);
      const ev = String(obj.event || 'event');
      const ts = String(obj.ts || '').slice(11, 19) || '--:--:--';
      const hsh = String(obj.hash || '').slice(0, 10);
      const cls = /kill|error|fail|quarantined/i.test(ev) ? 'kill' : (/stop|warn|conflict|sanit/i.test(ev) ? 'warn' : 'ok');
      const meta = Object.entries(obj).filter(([k]) => !['ts','run','event','prev_hash','hash'].includes(k))
        .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.length + ' items' : String(v).slice(0, 48)}`).join(' · ');
      items.push(`<div class="feed-item"><div class="feed-left"><span class="tag ${cls}">${esc(ev)}</span><div><div class="feed-title num">${esc(ts)} · Run ${esc(obj.run || '-')}</div><div class="feed-sub">${esc(meta || 'Verified state transition')}</div></div></div><span class="hash-tag" title="SHA-256 ${esc(obj.hash || '')}">#${esc(hsh)}</span></div>`);
    } catch (_) { items.push(`<div class="feed-item"><div class="feed-title">${esc(raw)}</div></div>`); }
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
    tb.innerHTML = '<p style="color:var(--muted);font-size:13px;margin:0">No files in inbox yet.</p>';
  } else {
    let h = '<table><thead><tr><th>File</th><th>Subject</th><th>Topics</th><th>Guardrail</th><th>Actions</th></tr></thead><tbody>';
    lastFiles.forEach((f, idx) => {
      const sec = f.status === 'quarantined'
        ? `<span class="tag kill">quarantined</span>`
        : (f.traps_removed > 0 || f.zw_removed > 0 ? `<span class="tag warn">sanitised (${f.traps_removed}L, ${f.zw_removed}zw)</span>` : `<span class="tag ok">clean</span>`);
      h += `<tr><td><div class="file-cell">${fileAssetHtml(f.filename)}<div style="min-width:0"><span class="file-name" title="${esc(f.filename)}">${esc(f.filename)}</span><div class="file-meta num">${esc(f.clean_chars)} chars</div></div></div></td><td><span class="subj-chip">${esc(f.subject)}</span></td><td class="num">${esc((f.topics||[]).length)}</td><td>${sec}</td><td><div class="actions-row"><button class="btn-secondary btn-xs" onclick="previewFile(${idx})">Inspect</button><button class="btn-ghost btn-xs" data-fn="${esc(f.filename)}" onclick="archiveFile(this.dataset.fn)">Archive</button></div></td></tr>`;
    });
    tb.innerHTML = h + '</tbody></table>';
  }

  ['chatScope','timerSubject','rhythmFilter'].forEach(selId => {
    const el = document.getElementById(selId);
    if (!el) return;
    const prev = el.value;
    if (selId === 'timerSubject') {
      el.innerHTML = subjects.length ? subjects.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('') : '<option value="General">General</option>';
    } else {
      el.innerHTML = `<option value="${selId==='rhythmFilter'?'ALL':''}">All Subjects (${subjects.length})</option>` + subjects.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('');
    }
    if ([...el.options].some(o => o.value === prev)) el.value = prev;
  });

  renderWsDeadlineControls();
  renderAllCalendars();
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
    const scoreTxt = sst && sst.submitted
      ? `<span class="num" style="font-size:11.5px;font-weight:600;color:var(--lime)">${sst.correct}/${sst.total}</span>`
      : `<span style="font-size:11.5px;color:var(--muted)">Pending</span>`;
    return `<div class="horizon-card"><div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:4px"><strong style="font-size:13.5px">${esc(s)}</strong>${scoreTxt}</div><div class="num" style="font-size:17px;font-weight:700">${dl === null ? 'No date' : (dl >= 0 ? dl + 'd left' : 'Past due')}</div><div class="num" style="font-size:11.5px;color:var(--muted)">${esc(dt || 'Pick date')}</div></div>`;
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

async function revealRecallHint(subj, topic) {
  const box = document.getElementById('recallHintBox');
  if (!box) return;
  box.style.display = 'block';
  box.textContent = 'Searching notes...';
  const r = await (await fetch(`/api/rag/preview?subject=${encodeURIComponent(subj)}&topic=${encodeURIComponent(topic)}`)).json();
  box.innerHTML = `<div class="md-rich" style="font-size:12px">${renderSafeMd(r.snippet || 'No excerpt found in notes.')}</div>`;
}

function selectRecallTopic(topicKey) {
  activeRecallKey = topicKey;
  renderMasteryTable();
}

async function rateMastery(subj, topic, quality) {
  const r = await (await fetch('/api/mastery/review', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({subject: subj, topic, quality}),
  })).json();
  lastMastery = r.mastery || lastMastery;
  activeRecallKey = ''; // Advance cleanly to next due item
  renderMasteryTable();
  toast(`${subj}: scheduled +${r.item.interval_days}d (${rhythmLabel(r.item.interval_days, r.item.last_score)[0]})`);
}

function renderMasteryTable() {
  const el = document.getElementById('masteryTable');
  const filt = document.getElementById('rhythmFilter') ? document.getElementById('rhythmFilter').value : 'ALL';
  const rows = filt === 'ALL' ? lastMastery : lastMastery.filter(r => r.subject === filt);
  if (!rows.length) { el.innerHTML = '<p style="color:var(--muted);font-size:13px;margin:0">No topics matching filter.</p>'; return; }

  const activeItem = rows.find(r => r.topic_key === activeRecallKey) || rows[0];
  const [stLabel, stCls] = rhythmLabel(activeItem.interval_days, activeItem.last_score);
  const examDt = lastExamDates[(activeItem.subject || '').toUpperCase()];
  const examDl = daysUntil(examDt);
  const whyText = examDl !== null ? `Exam in ${examDl}d` : 'Active queue';

  let h = `<div class="recall-card"><div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:6px;flex-wrap:wrap"><div style="display:flex;align-items:center;gap:8px"><span class="subj-chip">${esc(activeItem.subject)}</span><span class="stage-txt" style="color:${stCls==='ok'?'var(--lime)':(stCls==='run'?'var(--teal)':'var(--muted)')}"><span class="sdot"></span>${esc(stLabel)}</span></div><span style="font-size:11.5px;color:var(--muted)" class="num">${esc(friendlyDue(activeItem.due_date))} · ${esc(whyText)}</span></div>`;
  h += `<div style="font-weight:600;font-size:13.5px;margin-bottom:8px">${esc(activeItem.topic || activeItem.topic_key)}</div>`;
  h += `<div id="recallHintBox" style="display:none;margin-bottom:8px;padding:8px 10px;border-radius:7px;background:rgba(0,0,0,0.28);border:1px solid var(--border);max-height:110px;overflow-y:auto"></div>`;
  h += `<div style="display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap"><button type="button" class="btn-secondary btn-xs" data-s="${esc(activeItem.subject)}" data-t="${esc(activeItem.topic)}" onclick="revealRecallHint(this.dataset.s,this.dataset.t)">Show Note Hint</button><div class="rate-bar"><button type="button" class="rate-btn forgot" data-s="${esc(activeItem.subject)}" data-t="${esc(activeItem.topic)}" onclick="rateMastery(this.dataset.s,this.dataset.t,1)">Forgot</button><button type="button" class="rate-btn" data-s="${esc(activeItem.subject)}" data-t="${esc(activeItem.topic)}" onclick="rateMastery(this.dataset.s,this.dataset.t,3)">Hard</button><button type="button" class="rate-btn" data-s="${esc(activeItem.subject)}" data-t="${esc(activeItem.topic)}" onclick="rateMastery(this.dataset.s,this.dataset.t,4)">Good</button><button type="button" class="rate-btn easy" data-s="${esc(activeItem.subject)}" data-t="${esc(activeItem.topic)}" onclick="rateMastery(this.dataset.s,this.dataset.t,5)">Easy</button></div></div></div>`;

  h += '<table><thead><tr><th>Queue Topic</th><th>Stage</th><th>When</th></tr></thead><tbody>';
  for (const r of rows.slice(0, 25)) {
    const [rLabel, rCls] = rhythmLabel(r.interval_days, r.last_score);
    const isCur = r.topic_key === activeItem.topic_key;
    const dotCol = rCls === 'ok' ? 'var(--lime)' : (rCls === 'run' ? 'var(--teal)' : (rCls === 'warn' ? 'var(--amber)' : 'var(--muted)'));
    h += `<tr style="cursor:pointer;${isCur?'background:rgba(255,255,255,0.045)':''}" data-k="${esc(r.topic_key)}" onclick="selectRecallTopic(this.dataset.k)">
      <td><div style="max-width:190px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:${isCur?'600':'400'}" title="Click to practice">${esc(r.topic || r.topic_key)}</div></td>
      <td><span class="stage-txt" style="color:${dotCol}"><span class="sdot"></span>${esc(rLabel)}</span></td>
      <td style="white-space:nowrap;font-size:12px;color:var(--muted)">${esc(friendlyDue(r.due_date))}</td>
    </tr>`;
  }
  el.innerHTML = h + '</tbody></table>';
}

function renderFlagsNavCount() {
  const el = document.getElementById('cntFlags');
  if (!el) return;
  if (studyFlags.length > 0) { el.style.display = ''; el.textContent = studyFlags.length; }
  else { el.style.display = 'none'; }
}

async function refresh() {
  const s = await (await fetch('/api/status')).json();
  const st = s.status || {};
  const pill = document.getElementById('statusPill');
  const stateLabel = st.killed ? 'killed' : (st.status || 'idle');
  document.getElementById('statusText').textContent = stateLabel;
  pill.className = 'tag ' + (st.killed ? 'kill' : (st.status === 'running' ? 'run' : (st.status === 'awaiting_user' ? 'warn' : 'ok')));

  const step = st.step || 0, maxStep = st.max_steps || 200;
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
  if (s.questions_md) { qc.style.display='block'; document.getElementById('questionsText').textContent=s.questions_md; document.getElementById('questionsStructured').innerHTML=renderSafeMd(s.questions_md); }
  else { qc.style.display='none'; }

  document.getElementById('traceLog').textContent = (s.trace_tail || []).join('\n') || 'No trace events yet.';
  renderTraceFeed(s.trace_tail || []);
  const ch = s.audit_chain || {};
  document.getElementById('chainBadge').innerHTML = ch.valid ? `<span class="tag ok">SHA-256 Valid (${esc(ch.events)})</span>` : `<span class="tag warn">${esc(ch.detail || 'pending')}</span>`;

  const p = await (await fetch('/api/plan')).json();
  document.getElementById('planMd').textContent = p.plan_md || 'No plan yet.';
  const prog = p.progress || {};
  lastDoneDays = new Set(prog.done_days || []);
  lastDoneTopics = new Set(prog.done_topics || []);
  lastPlanDays = prog.plan || [];
  document.getElementById('cntDays').textContent = `${lastPlanDays.length}d`;
  if (!selectedPlanDate && lastPlanDays.length) selectedPlanDate = lastPlanDays[0].date;
  renderAllCalendars();
  renderSelectedDayAgenda();

  lastFocusSummary = p.study_sessions || {};
  if (lastFocusSummary.total_minutes != null) document.getElementById('loggedFocusStat').textContent = `${lastFocusSummary.total_minutes}m logged`;
  lastQuizSummary = p.quiz_summary || {};
  if (p.flags) { studyFlags = p.flags; renderFlagsNavCount(); }
  renderChatFlagsBanner();

  const qs = lastQuizSummary;
  document.getElementById('topQuiz').textContent = qs.attempts > 0 ? `${qs.avg_pct}% (${qs.attempts})` : '-';
  if (qs.attempts > 0) {
    let qh = `<p style="margin:0 0 8px;font-size:12.5px">Attempts: <strong class="num">${esc(qs.attempts)}</strong> · Avg accuracy: <strong class="lime num">${esc(qs.avg_pct)}%</strong></p><table><thead><tr><th>Subject</th><th>Score</th><th>Accuracy</th></tr></thead><tbody>`;
    for (const a of (qs.recent || []).slice(0, 10)) {
      const pct = Number(a.score_pct || 0);
      qh += `<tr><td><span class="subj-chip">${esc(a.subject)}</span></td><td class="num">${esc(a.correct)}/${esc(a.total)}</td><td><div style="display:flex;align-items:center;gap:8px"><div class="meter" style="flex:1"><div class="meter-fill" style="width:${pct}%"></div></div><span class="num" style="min-width:34px;text-align:right">${pct}%</span></div></td></tr>`;
    }
    document.getElementById('quizStats').innerHTML = qh + '</tbody></table>';
  }
  lastMastery = p.mastery || [];
  renderMasteryTable();

  if (st.phase === 'pack_generate' && (!currentPack || !currentPack.subjects || !currentPack.subjects.length)) {
    document.getElementById('packArea').innerHTML = `<p style="color:var(--teal);margin:0">Generating grounded flashcards &amp; quiz for <strong>${esc(st.current_subject || '...')}</strong>...</p>`;
  } else if (lastPhase === 'pack_generate' && st.phase !== 'pack_generate') {
    loadPack(); loadFiles();
  }
  lastPhase = st.phase;
}

// Study Pack + "Mark Question for Study" Flagging
function setSubjFilter(subj) {
  activeSubjFilter = subj; deckIndex = 0; deckFlipped = false; renderPack();
}
function isFlagged(itemKey) {
  return studyFlags.some(f => f.item_key === itemKey);
}
async function toggleStudyFlag(itemKey, subject, kind, title) {
  const r = await (await fetch('/api/study/flag', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body:JSON.stringify({item_key: itemKey, subject, kind, title}),
  })).json();
  studyFlags = r.flags || [];
  renderFlagsNavCount();
  renderChatFlagsBanner();
  renderPack();
  toast(r.flagged ? `Marked for AI study help (${subject})` : 'Removed study mark');
}
function askAiAboutFlags(subjectFilter) {
  const items = subjectFilter ? studyFlags.filter(f => f.subject === subjectFilter) : studyFlags;
  const tabBtn = document.querySelectorAll('.nav-btn')[3];
  showTab('chat', 'Ask AI (Context RAG)', tabBtn);
  const promptText = items.length
    ? `Please explain and coach me on the items I marked for study: ${items.map(f => `[${f.subject}] ${f.title}`).join('; ')}`
    : `Help me understand weak areas in ${subjectFilter || 'my notes'}.`;
  document.getElementById('chatInput').value = promptText;
  if (subjectFilter) document.getElementById('chatScope').value = subjectFilter;
  sendChat();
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
  if (activeSubjFilter !== 'ALL' && !subs.some(s => s.subject === activeSubjFilter)) activeSubjFilter = subs[0].subject;
  const activeSub = activeSubjFilter === 'ALL' ? subs[0] : subs.find(s => s.subject === activeSubjFilter);
  const shown = activeSubjFilter === 'ALL' ? [subs[0]] : [activeSub]; // Focus 1 subject cleanly so screen stays compact!
  const allCards = [];
  shown.forEach(s => (s.flashcards||[]).forEach((c, ci) => allCards.push({subj: s.subject, q: c.q, a: c.a, key: `fc:${s.subject}:${ci}`})));

  const gInfo = currentPack.grounding ? ` · Grounded ${currentPack.grounding.grounding_pct}%` : '';
  let html = `<div class="section-head"><div><h2 style="margin:0"><span class="ico" style="-webkit-mask-image:url('/assets/icons/ui-book-open.svg');mask-image:url('/assets/icons/ui-book-open.svg');color:var(--teal)"></span>Study Studio · ${esc(currentPack.file)}</h2><div style="font-size:12px;color:var(--muted);margin-top:3px">Submitted: <strong class="num" style="color:var(--lime)">${submittedNames.length}/${subs.length}</strong> &middot; Pending: <strong class="num" style="color:var(--amber)">${pendingNames.length}</strong> &middot; Marked for help: <strong class="num" style="color:var(--amber)">${studyFlags.length}</strong><span class="num">${esc(gInfo)}</span></div></div><div style="display:flex;gap:7px;flex-wrap:wrap"><button class="btn-amber btn-sm" onclick="askAiAboutFlags('')"><span class="ico ico-sm" style="-webkit-mask-image:url('/assets/icons/ui-sparkles.svg');mask-image:url('/assets/icons/ui-sparkles.svg')"></span>Ask AI About Marked (${studyFlags.length})</button><button class="btn-primary btn-sm" id="btnCatchup" onclick="runCatchup()">AI Catch-Up Briefing</button></div></div>`;

  if (currentCatchup) {
    html += `<div style="background:rgba(255,255,255,0.03);border:1px solid var(--border-strong);border-radius:10px;padding:13px 15px;margin-bottom:14px"><div class="section-head" style="margin-bottom:6px"><strong style="color:var(--text);font-size:13.5px">AI Catch-Up Coaching (${esc((currentCatchup.pending||[]).length)} pending · ${esc(currentCatchup.flagged_count || 0)} marked for study)</strong><button class="btn-secondary btn-xs" onclick="currentCatchup=null;renderPack()">Hide</button></div><div class="md-rich" style="max-height:240px;overflow-y:auto">${renderSafeMd(currentCatchup.catchup_md)}</div></div>`;
  }

  // Subject switcher + Mode switch (Compact — eliminates vertical sprawl across all 7 subjects!)
  html += `<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid var(--border)"><div style="display:flex;gap:6px;flex-wrap:wrap">`;
  subs.forEach((s, idx) => {
    const sst = stMap[s.subject];
    const isSel = (activeSubjFilter === 'ALL' && idx === 0) || activeSubjFilter === s.subject;
    const tag = sst && sst.submitted ? ` · ${sst.correct}/${sst.total}` : ' · Pending';
    html += `<button class="btn-xs ${isSel?'btn-primary':'btn-secondary'}" data-subj="${esc(s.subject)}" onclick="setSubjFilter(this.dataset.subj)">${esc(s.subject)}${esc(tag)}</button>`;
  });
  html += `</div><div class="seg-bar"><button class="seg-btn ${packViewMode==='quiz'?'active':''}" onclick="packViewMode='quiz';renderPack()">Quiz &amp; Flag</button><button class="seg-btn ${packViewMode==='cards'?'active':''}" onclick="packViewMode='cards';renderPack()">Flashcard Deck (${allCards.length})</button></div></div>`;

  if (packViewMode === 'cards' && allCards.length) {
    if (deckIndex >= allCards.length) deckIndex = 0;
    const card = allCards[deckIndex];
    const fOn = isFlagged(card.key);
    html += `<div style="margin-bottom:14px"><div class="deck-stage" onclick="deckFlipped=!deckFlipped;renderPack()">`;
    html += `<div style="display:flex;justify-content:center;align-items:center;gap:8px;margin-bottom:10px"><span class="subj-chip">${esc(card.subj)}</span><span style="font-size:11.5px;font-weight:600;color:${deckFlipped?'var(--lime)':'var(--muted)'}">${deckFlipped?'ANSWER':'QUESTION'}</span><span class="num" style="font-size:11.5px;color:var(--muted)">${deckIndex+1} / ${allCards.length}</span></div>`;
    html += `<div style="font-size:16px;font-weight:600;max-width:60ch;margin:0 auto;color:${deckFlipped?'var(--lime)':'var(--text)'}">${esc(deckFlipped?card.a:card.q)}</div>`;
    html += `</div><div style="display:flex;justify-content:center;gap:8px;margin-top:10px;flex-wrap:wrap">`;
    html += `<button class="btn-secondary btn-sm" onclick="deckIndex=(deckIndex-1+allCardsCount)%allCardsCount;deckFlipped=false;renderPack()">Previous</button>`;
    html += `<button class="btn-secondary btn-sm" onclick="deckFlipped=!deckFlipped;renderPack()">${deckFlipped?'Show Question':'Reveal Answer'}</button>`;
    html += `<button class="btn-secondary btn-sm" onclick="deckIndex=(deckIndex+1)%allCardsCount;deckFlipped=false;renderPack()">Next</button>`;
    html += `<button class="${fOn?'btn-amber':'btn-secondary'} btn-sm" data-k="${esc(card.key)}" data-s="${esc(card.subj)}" data-q="${esc(card.q)}" onclick="toggleStudyFlag(this.dataset.k,this.dataset.s,'flashcard',this.dataset.q)">${fOn?'Marked for Help':'Mark Card for Study'}</button>`;
    html += `</div></div>`;
  }
  window.allCardsCount = Math.max(1, allCards.length);

  if (packViewMode === 'quiz') {
    const sub = activeSub;
    const si = subs.indexOf(sub);
    const sst = stMap[sub.subject];
    const savedAns = (sst && sst.answers) || {};
    const statusPill = sst && sst.submitted
      ? `<span class="tag ok">Submitted &middot; ${esc(sst.correct)}/${esc(sst.total)} (${esc(sst.score_pct)}%)</span>`
      : `<span class="tag warn">Not Submitted</span>`;

    html += `<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px"><div style="display:flex;align-items:center;gap:8px"><span class="subj-chip">${esc(sub.subject)}</span><strong>Quiz &amp; Study Help Flags</strong></div>${statusPill}</div>`;
    const pg = (currentPack.grounding && currentPack.grounding.per_subject && currentPack.grounding.per_subject[sub.subject]) || null;
    if (pg && pg.matched_sections && pg.matched_sections.length) {
      html += `<div style="font-size:11.5px;color:var(--muted);margin:-4px 0 10px">Grounded <strong class="num" style="color:var(--lime)">${esc(pg.pct)}%</strong> &middot; Sources: ${pg.matched_sections.map(x => `<span>${esc(x)}</span>`).join(', ')}</div>`;
    }
    if (sub.note) html += `<p style="color:var(--muted);font-size:12.5px;margin:0 0 10px">${esc(sub.note)}</p>`;

    const quizzes = sub.quiz || [];
    html += `<div class="scroll-pane" style="max-height:430px">`;
    quizzes.forEach((q, qi) => {
      const fKey = `q:${sub.subject}:${qi}`;
      const fOn = isFlagged(fKey);
      const prevChoice = String(savedAns[String(qi)] || '').toUpperCase();
      html += `<div class="mcq ${fOn?'flagged':''}"><div class="mcq-top"><div><strong>Q${qi+1}.</strong> ${esc(q.question)}</div><button type="button" class="${fOn?'btn-amber':'btn-secondary'} btn-xs" data-k="${esc(fKey)}" data-s="${esc(sub.subject)}" data-q="${esc(q.question)}" onclick="toggleStudyFlag(this.dataset.k,this.dataset.s,'question',this.dataset.q)">${fOn?'Marked for Help':'Mark for Study'}</button></div>`;
      for (const [k, v] of Object.entries(q.options)) {
        const chk = prevChoice === k.toUpperCase() ? ' checked' : '';
        html += `<label class="opt"><input type="radio" name="q_${si}_${qi}" value="${esc(k)}"${chk}> ${esc(k)}) ${esc(v)}</label>`;
      }
      if (sst && sst.submitted && q.answer) {
        const ok = prevChoice === q.answer.toUpperCase();
        html += `<div style="font-size:12.5px;margin-top:4px;color:${ok?'var(--lime)':'var(--red)'}">${ok ? 'Correct!' : `Correct answer: ${esc(q.answer)}`}</div>`;
      }
      html += `</div>`;
    });
    html += `</div>`;
    if (quizzes.length) {
      html += `<div style="margin-top:12px;display:flex;align-items:center;gap:10px;justify-content:space-between;flex-wrap:wrap"><button class="btn-primary btn-sm" data-subj="${esc(sub.subject)}" data-si="${si}" onclick="submitSubjectQuiz(this.dataset.subj, Number(this.dataset.si))">${sst && sst.submitted ? 'Resubmit' : 'Submit'} ${esc(sub.subject)} Quiz</button><span style="font-size:12px;color:var(--muted)">Marked questions automatically guide Ask AI &amp; Catch-Up Coaching</span></div>`;
    }
  }
  area.innerHTML = html;
}

async function loadPack() {
  currentPack = await (await fetch('/api/pack')).json();
  if (currentPack.flags) { studyFlags = currentPack.flags; renderFlagsNavCount(); }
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
  } finally { if (btn) btn.disabled = false; }
}

// Chat, Student Progress & Flag Awareness
function renderChatFlagsBanner() {
  const pb = document.getElementById('chatProgressBar');
  if (pb) {
    const qStr = lastQuizSummary.attempts > 0 ? `Quiz avg ${lastQuizSummary.avg_pct}% (${lastQuizSummary.attempts})` : 'No quizzes yet';
    const fStr = `${lastFocusSummary.total_minutes || 0}m focus logged`;
    const dStr = `${lastDoneDays.size}/${lastPlanDays.length}d scheduled done`;
    pb.innerHTML = `<span class="stage-txt" style="color:var(--lime)"><span class="sdot"></span>Progress memory</span><span style="color:var(--muted)">&middot;</span><span class="num">${esc(qStr)}</span><span style="color:var(--muted)">&middot;</span><span class="num">${esc(fStr)}</span><span style="color:var(--muted)">&middot;</span><span class="num">${esc(dStr)}</span>`;
  }
  const bar = document.getElementById('chatFlagsBar');
  if (!bar) return;
  if (!studyFlags.length) { bar.style.display = 'none'; return; }
  bar.style.display = 'flex';
  bar.style.alignItems = 'center';
  bar.style.justifyContent = 'space-between';
  bar.style.gap = '8px';
  bar.style.flexWrap = 'wrap';
  bar.innerHTML = `<span><strong style="color:var(--amber)">Marked for Study (${studyFlags.length}):</strong> ${studyFlags.slice(0, 3).map(f => `[${esc(f.subject)}] ${esc(f.title.slice(0,42))}`).join(' · ')}</span><button class="btn-amber btn-xs" onclick="askAiAboutFlags(document.getElementById('chatScope').value)">Explain Marked Items</button>`;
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
function askPrompt(text) { document.getElementById('chatInput').value = text; sendChat(); }
async function loadChatHistory() {
  if (!activeSessionId) return;
  const r = await (await fetch(`/api/chat/messages?session_id=${encodeURIComponent(activeSessionId)}`)).json();
  const box = document.getElementById('chatBox');
  const msgs = r.messages || [];
  if (!msgs.length) {
    box.innerHTML = `<div class="bubble bot"><div style="font-weight:600;color:var(--teal);margin-bottom:4px">Grounded Study Assistant Ready</div><div>I track your quiz scores, focus sessions, deadlines &amp; marked items. Try a starter:</div><div class="starter-chips"><button class="btn-secondary btn-xs" onclick="askPrompt('Analyze my quiz scores, missed items, and weak topics to tell me what to study next')">Analyze my quiz progress</button><button class="btn-secondary btn-xs" onclick="askPrompt('Summarize key exam concepts and formulas from my notes')">Summarize key concepts</button><button class="btn-secondary btn-xs" onclick="askPrompt('Explain the questions I marked for study step by step')">Explain my marked items</button></div></div>`;
    return;
  }
  box.innerHTML = msgs.map(m => {
    const src = (m.sources && m.sources.length)
      ? `<details class="sources-toggle"><summary style="cursor:pointer;font-size:12px;color:var(--muted)">Retrieved context (${m.sources.length} chunks)</summary><div class="src-chips">${m.sources.map(c=>`<span class="src-chip">${esc(c.section)} <strong class="num" style="color:var(--teal)">BM25 ${esc(c.score)}</strong></span>`).join('')}</div></details>` : '';
    if (m.role === 'user') return `<div class="bubble user">${esc(m.content)}</div>`;
    return `<div class="bubble bot"><div class="md-rich">${renderSafeMd(m.content)}</div>${src}</div>`;
  }).join('');
  box.scrollTop = box.scrollHeight;
}
let pendingAttach = null;
function renderAttachChip() {
  const chip = document.getElementById('attachChip');
  if (!pendingAttach) { chip.style.display = 'none'; chip.innerHTML = ''; return; }
  const a = pendingAttach;
  const san = (a.lines_removed || a.zw_removed || a.comments_removed)
    ? ` · sanitised (${a.lines_removed} lines, ${a.zw_removed} invisible chars removed)` : ' · clean';
  chip.style.display = 'block';
  chip.innerHTML = `<strong>${esc(a.name)}</strong> attached (${a.chars} chars${san}) `
    + `<button class="btn-secondary btn-xs" onclick="saveAttach()">Save to inbox</button> `
    + `<button class="btn-secondary btn-xs" onclick="dropAttach()">Remove</button>`;
}
async function onChatFileChosen(input) {
  const f = input.files && input.files[0];
  input.value = '';
  if (!f) return;
  const dataUrl = await new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = rej; r.readAsDataURL(f); });
  const b64 = String(dataUrl).split(',')[1] || '';
  const resp = await fetch('/api/chat/attach', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({filename: f.name, content_b64: b64})});
  const r = await resp.json();
  if (!resp.ok) { alert(r.error || 'Attach failed'); return; }
  pendingAttach = r;
  renderAttachChip();
}
async function saveAttach() {
  if (!pendingAttach) return;
  const resp = await fetch('/api/chat/attach/save', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({attach_id: pendingAttach.attach_id})});
  const r = await resp.json();
  alert(r.answer || (resp.ok ? 'Saved.' : 'Save failed'));
  if (resp.ok) { pendingAttach = null; renderAttachChip(); }
}
async function dropAttach() {
  if (!pendingAttach) return;
  try { await fetch('/api/chat/attach/drop', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({attach_id: pendingAttach.attach_id})}); } catch (e) {}
  pendingAttach = null;
  renderAttachChip();
}
async function sendChat() {
  const inp = document.getElementById('chatInput'), btn = document.getElementById('btnChatSend');
  const q = inp.value.trim(); if (!q && !pendingAttach) return;
  inp.value = ''; btn.disabled = true;
  const box = document.getElementById('chatBox');
  box.innerHTML += `<div class="bubble user">${esc(q || ('📎 ' + pendingAttach.name))}</div>`;
  const thinking = document.createElement('div');
  thinking.className = 'bubble bot'; thinking.textContent = 'Retrieving context & generating reply...';
  box.appendChild(thinking); box.scrollTop = box.scrollHeight;
  try {
    await fetch('/api/chat', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        session_id: activeSessionId, question: q,
        attach_id: pendingAttach ? pendingAttach.attach_id : '',
        subject_filter: document.getElementById('chatScope').value,
        mode: document.getElementById('chatMode').value,
        budget: parseInt(document.getElementById('chatBudget').value || '6000', 10),
      })
    });
  } finally { btn.disabled = false; }
  await loadChatSessions();
}

async function loadCompliance() {
  const [c, v] = await Promise.all([
    fetch('/api/compliance').then(r => r.json()),
    fetch('/api/verify').then(r => r.json()),
  ]);
  const checks = c.checks || [];
  const passCount = checks.filter(x => x.ok).length;
  const sum = document.getElementById('complianceSummary');
  sum.className = 'tag ' + (passCount === checks.length && checks.length ? 'ok' : 'warn');
  sum.textContent = `${passCount} / ${checks.length} Passing`;
  document.getElementById('complianceBox').innerHTML = checks.map(x =>
    `<div class="feed-item"><div class="feed-left"><span class="tag ${x.ok?'ok':'kill'}">${x.ok?'PASS':'FAIL'}</span><div><div class="feed-title">${esc(x.name)}</div><div class="feed-sub">${esc(x.detail)}</div></div></div></div>`
  ).join('');

  const vd = document.getElementById('verifyVerdict');
  if (vd) {
    vd.className = 'tag ' + (v.ok ? 'ok' : 'kill');
    vd.textContent = v.verdict || (v.ok ? 'VERIFIED' : 'FAILED');
  }
  const vb = document.getElementById('verifyBox');
  if (vb) {
    vb.innerHTML = (v.checks || []).map(x =>
      `<div class="feed-item"><div class="feed-left"><span class="tag ${x.ok?'ok':'kill'}">${x.ok?'PASS':'FAIL'}</span><div><div class="feed-title">${esc(x.name)}</div><div class="feed-sub">${esc(x.detail)}</div></div></div></div>`
    ).join('');
  }
}

async function runTamperDemo() {
  const r = await (await fetch('/api/verify/tamper-demo', {method:'POST'})).json();
  const box = document.getElementById('tamperResult');
  box.style.display = 'block';
  if (r.ok) {
    box.innerHTML = `<span class="tag ok" style="margin-right:6px">TAMPER CAUGHT</span> Live trace verified (${esc(r.original_events)} events). Mutating 1 byte in a test copy triggered: <code style="color:var(--red)">${esc(r.tamper_detail)}</code>`;
  } else {
    box.innerHTML = `<span class="tag warn">Notice</span> ${esc(r.detail || 'Could not simulate tamper')}`;
  }
}

async function runReplayDemo() {
  toast('Running $0 offline replay fixtures...');
  await fetch('/api/workspace/replay', {method:'POST'});
  setTimeout(()=>{refresh(); loadFiles(); loadPack(); loadSettings();}, 1200);
}

function highlightPreset() {
  const p = document.getElementById('sProvider').value;
  const u = (document.getElementById('sBaseUrl').value || '').toLowerCase();
  document.getElementById('presetGemini').classList.toggle('active', p === 'gemini');
  document.getElementById('presetOllama').classList.toggle('active', p === 'openai' && u.includes('11434'));
  document.getElementById('presetOpenAI').classList.toggle('active', p === 'openai' && !u.includes('11434'));
}
function applyPreset(kind) {
  if (kind === 'gemini') { document.getElementById('sProvider').value = 'gemini'; document.getElementById('sModel').value = 'gemini-2.5-flash'; }
  else if (kind === 'openai') { document.getElementById('sProvider').value = 'openai'; document.getElementById('sBaseUrl').value = 'https://api.openai.com/v1'; document.getElementById('sModel').value = 'gpt-4o-mini'; }
  else if (kind === 'ollama') { document.getElementById('sProvider').value = 'openai'; document.getElementById('sBaseUrl').value = 'http://localhost:11434/v1'; document.getElementById('sModel').value = 'llama3.2'; }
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
  if (s.mode === 'replay') {
    st.className = 'tag run';
    st.textContent = '$0 Replay Mode';
  } else {
    st.className = 'tag ' + (s.has_key ? 'ok' : 'warn');
    st.textContent = s.has_key ? `Key configured (${s.key_hint})` : 'No API key set';
  }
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

refresh(); loadFiles(); loadPack(); loadSettings(); loadChatSessions(); setInterval(refresh, 3000);
</script>
</body>
</html>
"""
