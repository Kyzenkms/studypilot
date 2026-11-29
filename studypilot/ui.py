"""Studio Web UI for StudyPilot (Operate-mode dark craft, zero external frontend deps)."""

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>StudyPilot — Autonomous Study Studio</title>
<style>
  :root {
    --bg: #111316;
    --rail: #16191e;
    --surface: #1b1f25;
    --surface-2: #22272f;
    --border: rgba(255, 255, 255, 0.085);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #edf0f3;
    --muted: #8f98a3;
    --teal: #4fd1b5;
    --teal-dim: rgba(79, 209, 181, 0.14);
    --lime: #9ede8a;
    --lime-dim: rgba(158, 222, 138, 0.14);
    --amber: #f5b963;
    --amber-dim: rgba(245, 185, 99, 0.14);
    --red: #f26d6d;
    --red-dim: rgba(242, 109, 109, 0.14);
    --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    --font: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    --mono: ui-monospace, "Cascadia Code", Consolas, monospace;
  }

  * { box-sizing: border-box; }
  ::selection { background: rgba(79, 209, 181, 0.28); color: #fff; }
  :focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }

  html, body { height: 100%; margin: 0; background: var(--bg); color: var(--text); font-family: var(--font); font-size: 14px; line-height: 1.5; -webkit-font-smoothing: antialiased; }
  .num, td, th, .budget-val { font-variant-numeric: tabular-nums; }

  /* Layout Shell */
  .shell { display: grid; grid-template-columns: 248px 1fr; min-height: 100vh; }
  @media (max-width: 880px) { .shell { grid-template-columns: 1fr; } .rail { border-right: none; border-bottom: 1px solid var(--border); } }

  .rail {
    background: var(--rail);
    border-right: 1px solid var(--border);
    padding: 18px 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
  }

  .brand { display: flex; align-items: center; gap: 10px; padding: 4px 6px 12px; border-bottom: 1px solid var(--border); }
  .brand-name { font-weight: 700; font-size: 15.5px; letter-spacing: -0.02em; }
  .brand-sub { font-size: 11.5px; color: var(--muted); }

  .nav { display: flex; flex-direction: column; gap: 3px; margin-top: 10px; }
  .nav-btn {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    width: 100%; background: transparent; border: 1px solid transparent; border-radius: 8px;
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
  .pill { display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 999px; border: 1px solid var(--border); background: var(--surface-2); color: var(--text); }
  .pill.ok { color: var(--lime); background: var(--lime-dim); border-color: rgba(158, 222, 138, 0.3); }
  .pill.run { color: var(--teal); background: var(--teal-dim); border-color: rgba(79, 209, 181, 0.3); }
  .pill.warn { color: var(--amber); background: var(--amber-dim); border-color: rgba(245, 185, 99, 0.3); }
  .pill.kill { color: var(--red); background: var(--red-dim); border-color: rgba(242, 109, 109, 0.35); }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
  .bar-track { height: 5px; background: var(--bg); border-radius: 99px; overflow: hidden; margin-top: 6px; }
  .bar-fill { height: 100%; background: var(--teal); width: 0%; transition: width 220ms var(--ease-out); }

  .rail-actions { display: flex; flex-direction: column; gap: 7px; }
  button, .btn-link {
    display: inline-flex; align-items: center; justify-content: center; gap: 7px;
    border-radius: 8px; padding: 8px 13px; font-size: 13px; font-weight: 600;
    cursor: pointer; border: 1px solid transparent; text-decoration: none; font-family: inherit;
    transition: transform 140ms var(--ease-out), background-color 140ms ease, border-color 140ms ease, opacity 140ms ease;
  }
  button:active:not(:disabled), .btn-link:active { transform: scale(0.97); }
  button:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-primary { background: var(--teal); color: #0b1614; }
  .btn-primary:hover:not(:disabled) { background: #5ee0c4; }
  .btn-secondary { background: var(--surface-2); color: var(--text); border-color: var(--border); }
  .btn-secondary:hover:not(:disabled) { border-color: var(--border-strong); background: #292f39; }
  .btn-danger { background: var(--red); color: #190707; }
  .btn-danger:hover:not(:disabled) { background: #ff7f7f; }
  .btn-sm { padding: 5px 10px; font-size: 12px; }

  /* Main Content Area */
  .main { display: flex; flex-direction: column; min-width: 0; }
  .topbar {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding: 13px 24px; border-bottom: 1px solid var(--border); background: rgba(17, 19, 22, 0.85);
    backdrop-filter: blur(8px); position: sticky; top: 0; z-index: 10;
  }
  .page-title { font-size: 16px; font-weight: 700; letter-spacing: -0.015em; margin: 0; }
  .metrics-strip { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; font-size: 12.5px; color: var(--muted); }
  .metric-item strong { color: var(--text); font-weight: 600; }
  .metric-item strong.lime { color: var(--lime); }

  .content { padding: 20px 24px 48px; max-width: 1160px; width: 100%; }
  .panel { display: none; }
  .panel.active { display: block; }

  .cols-2 { display: grid; grid-template-columns: 1.35fr 0.9fr; gap: 16px; align-items: start; }
  @media (max-width: 980px) { .cols-2 { grid-template-columns: 1fr; } }

  .box { background: var(--surface); border: 1px solid var(--border); border-radius: 11px; padding: 16px 18px; margin-bottom: 14px; }
  .box-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 12px; }
  .box-head h2 { font-size: 14.5px; font-weight: 600; margin: 0; letter-spacing: -0.01em; }

  .alert { background: var(--amber-dim); border: 1px solid rgba(245, 185, 99, 0.35); border-radius: 10px; padding: 12px 15px; margin-bottom: 16px; }
  .alert-title { font-weight: 600; color: var(--amber); margin-bottom: 4px; font-size: 13.5px; }

  .dropzone {
    border: 1.5px dashed var(--border-strong); border-radius: 10px; padding: 20px; text-align: center;
    background: var(--bg); cursor: pointer; transition: border-color 150ms ease, background-color 150ms ease;
  }
  .dropzone:hover, .dropzone.drag { border-color: var(--teal); background: rgba(79, 209, 181, 0.06); }

  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }
  th { font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); font-weight: 600; }
  tr:last-child td { border-bottom: none; }

  .inline-preview { background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 12px; margin-top: 12px; display: none; }
  .inline-preview.open { display: block; }

  pre { white-space: pre-wrap; font-family: var(--mono); font-size: 12px; line-height: 1.55; color: #cbd4de; margin: 0; max-height: 360px; overflow-y: auto; }
  label { display: block; font-size: 12.5px; color: var(--muted); margin-bottom: 10px; }
  input, select, textarea {
    width: 100%; margin-top: 5px; padding: 8px 11px; border-radius: 8px;
    border: 1px solid var(--border); background: var(--bg); color: var(--text);
    font-size: 13.5px; font-family: inherit; transition: border-color 140ms ease;
  }
  input:focus, select:focus, textarea:focus { border-color: var(--teal); outline: none; }

  /* Schedule Day Cards */
  .day-row { border: 1px solid var(--border); background: var(--bg); border-radius: 9px; padding: 11px 14px; margin-bottom: 9px; transition: border-color 140ms ease; }
  .day-row:hover { border-color: var(--border-strong); }
  .day-row.done { opacity: 0.55; }
  .day-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 6px; }
  .topic-list { margin: 0; padding-left: 16px; color: var(--muted); font-size: 13px; }

  /* Flashcards Deck + Grid */
  .deck-stage { background: var(--bg); border: 1px solid var(--border); border-radius: 12px; padding: 26px 24px; text-align: center; cursor: pointer; min-height: 170px; display: flex; flex-direction: column; justify-content: center; transition: border-color 150ms ease, transform 140ms var(--ease-out); }
  .deck-stage:hover { border-color: var(--teal); }
  .deck-stage:active { transform: scale(0.99); }
  .fc-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 10px; }
  .fc { background: var(--bg); border: 1px solid var(--border); border-radius: 9px; padding: 13px; cursor: pointer; transition: border-color 140ms ease; }
  .fc:hover { border-color: var(--teal); }
  .fc .q { font-weight: 600; color: var(--teal); margin-bottom: 6px; font-size: 13.5px; }
  .fc .a { color: var(--lime); font-size: 13px; display: none; border-top: 1px solid var(--border); padding-top: 7px; margin-top: 6px; }
  .fc.open .a { display: block; }
  .mcq { padding: 12px 0; border-bottom: 1px solid var(--border); }
  .opt { display: flex; align-items: center; gap: 8px; margin: 5px 0; cursor: pointer; font-size: 13.5px; }
  .opt input { width: auto; margin: 0; }

  /* Chat Shell */
  .chat-grid { display: grid; grid-template-columns: 220px 1fr; gap: 14px; }
  @media (max-width: 820px) { .chat-grid { grid-template-columns: 1fr; } }
  .sess-list { display: flex; flex-direction: column; gap: 4px; max-height: 460px; overflow-y: auto; margin-top: 8px; }
  .sess-btn {
    width: 100%; justify-content: flex-start; text-align: left; font-weight: 500; font-size: 12.5px;
    padding: 7px 10px; background: transparent; color: var(--muted); border: 1px solid transparent;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
  .sess-btn:hover { background: var(--surface-2); color: var(--text); }
  .sess-btn.active { background: var(--teal-dim); color: var(--teal); border-color: rgba(79, 209, 181, 0.25); }
  .ctx-bar { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding-bottom: 12px; margin-bottom: 12px; border-bottom: 1px solid var(--border); }
  @media (max-width: 640px) { .ctx-bar { grid-template-columns: 1fr; } }
  .chat-log { height: 390px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; padding: 12px; background: var(--bg); border: 1px solid var(--border); border-radius: 9px; margin-bottom: 10px; }
  .bubble { max-width: 85%; padding: 10px 14px; border-radius: 10px; font-size: 13.5px; line-height: 1.55; white-space: pre-wrap; }
  .bubble.user { align-self: flex-end; background: #1e332f; border: 1px solid rgba(79, 209, 181, 0.25); }
  .bubble.bot { align-self: flex-start; background: var(--surface); border: 1px solid var(--border); }
  .sources-toggle { margin-top: 8px; padding-top: 6px; border-top: 1px solid var(--border); font-size: 12px; color: var(--muted); }

  /* Toast */
  .toast-wrap { position: fixed; right: 20px; bottom: 20px; z-index: 60; display: flex; flex-direction: column; gap: 8px; }
  .toast {
    background: var(--surface-2); color: var(--text); border: 1px solid var(--border-strong);
    padding: 10px 14px; border-radius: 9px; font-size: 13px; box-shadow: 0 10px 28px rgba(0,0,0,0.45);
    animation: toastIn 220ms var(--ease-out) forwards;
  }
  @keyframes toastIn {
    from { opacity: 0; transform: translateY(8px) scale(0.96); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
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
          <span class="nav-left"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>Workspace</span>
          <span class="nav-count num" id="cntFiles">0</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('plan','Schedule &amp; Mastery',this)">
          <span class="nav-left"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>Schedule</span>
          <span class="nav-count num" id="cntDays">0d</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('quiz','Flashcards &amp; Quiz',this)">
          <span class="nav-left"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9h6M9 13h4"/></svg>Study Pack</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('chat','Ask AI (Context RAG)',this)">
          <span class="nav-left"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>Ask AI</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('safety','Safety &amp; Audit Trace',this)">
          <span class="nav-left"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>Safety &amp; Audit</span>
          <span class="nav-count num" id="cntTraps">0</span>
        </button>
        <button class="nav-btn" role="tab" aria-selected="false" onclick="showTab('settings','API &amp; Model Settings',this)">
          <span class="nav-left"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>Settings</span>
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
        <button class="btn-primary" id="btnRun" onclick="triggerRun()">Run Unattended</button>
        <button class="btn-danger" id="btnKill" onclick="killAgent()">Kill Switch (STOP)</button>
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
        <a class="btn-link btn-secondary btn-sm" href="/api/export/ics" download="study-plan.ics">Export .ICS</a>
        <a class="btn-link btn-secondary btn-sm" href="/api/export/anki" download="anki-deck.csv">Anki CSV</a>
      </div>
    </header>

    <div class="content">
      <!-- PANEL 1: WORKSPACE -->
      <section id="workspace" class="panel active">
        <div id="questionsCard" class="alert" style="display:none">
          <div class="alert-title">Input Needed (QUESTIONS.md)</div>
          <pre id="questionsText"></pre>
        </div>

        <div class="cols-2">
          <div>
            <div class="box">
              <div class="box-head">
                <h2>Add Files to Sandboxed Inbox</h2>
                <button class="btn-secondary btn-sm" onclick="loadSample()">Load Sample Kit</button>
              </div>
              <div id="dropzone" class="dropzone" tabindex="0" role="button" aria-label="Upload study files" onclick="document.getElementById('filePicker').click()" onkeydown="if(event.key==='Enter'||event.key===' ')document.getElementById('filePicker').click()">
                <div style="font-weight:600;color:var(--teal);margin-bottom:3px">Drop files here or click to browse</div>
                <div style="font-size:12px;color:var(--muted)">Accepted: .md, .txt, .pdf, .json, .csv, .html — automatically sanitised</div>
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
              <div class="box-head"><h2>Ingested Files &amp; Sanitisation Inspector</h2></div>
              <div id="filesTable">Loading workspace files...</div>
              <div id="inlinePreview" class="inline-preview">
                <div class="box-head" style="margin-bottom:8px">
                  <strong id="previewTitle" style="font-size:13px">Sanitised text</strong>
                  <button class="btn-secondary btn-sm" onclick="document.getElementById('inlinePreview').classList.remove('open')">Close</button>
                </div>
                <pre id="previewBody"></pre>
              </div>
            </div>
          </div>

          <div>
            <div class="box">
              <div class="box-head"><h2>Exam &amp; Target Deadlines</h2></div>
              <p style="font-size:12.5px;color:var(--muted);margin:0 0 12px">Your dates take precedence over any date found inside notes.</p>
              <div id="subjectDatesList"><p style="color:var(--muted);font-size:13px">Subjects appear automatically after ingest.</p></div>
              <button class="btn-primary btn-sm" style="margin-top:6px" onclick="saveWorkspaceDates()">Save Dates &amp; Re-Plan</button>
            </div>

            <div class="box">
              <div class="box-head"><h2>Ingest Audit Report</h2></div>
              <pre id="ingestReport">Waiting for run...</pre>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 2: SCHEDULE -->
      <section id="plan" class="panel">
        <div class="cols-2">
          <div class="box">
            <div class="box-head">
              <h2>Revision Schedule</h2>
              <button class="btn-secondary btn-sm" onclick="toggleRawPlan()">Raw Markdown</button>
            </div>
            <div id="planCards">No schedule yet.</div>
            <pre id="planMd" style="display:none;margin-top:12px"></pre>
          </div>
          <div>
            <div class="box"><div class="box-head"><h2>Quiz Performance Monitor</h2></div><div id="quizStats">No quiz attempts yet.</div></div>
            <div class="box"><div class="box-head"><h2>SM-2 Spaced Repetition Queue</h2></div><div id="masteryTable">No topics indexed yet.</div></div>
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
              <button class="btn-primary" id="btnChatSend" onclick="sendChat()">Send</button>
            </div>
          </div>
        </div>
      </section>

      <!-- PANEL 5: SAFETY & AUDIT -->
      <section id="safety" class="panel">
        <div class="cols-2">
          <div class="box"><div class="box-head"><h2>Agentware Readiness Scorecard</h2></div><div id="complianceBox">Checking...</div></div>
          <div class="box"><div class="box-head"><h2>SHA-256 Hash-Chained Audit Log</h2><span id="chainBadge"></span></div><pre id="traceLog">No events yet.</pre></div>
        </div>
      </section>

      <!-- PANEL 6: SETTINGS -->
      <section id="settings" class="panel">
        <div class="box" style="max-width:600px">
          <div class="box-head"><h2>Model Provider &amp; Runtime Config</h2></div>
          <p id="cfgStatus" style="font-size:13px;color:var(--teal);margin-top:0"></p>
          <label>Provider
            <select id="sProvider">
              <option value="gemini">Google Gemini (GEMINI_API_KEY)</option>
              <option value="openai">OpenAI-Compatible / Local Ollama (MODEL_API_KEY)</option>
            </select>
          </label>
          <label>API Key (saved locally to gitignored .env; leave blank to keep current)
            <input id="sApiKey" type="password" placeholder="Paste API key...">
          </label>
          <label>Base URL (OpenAI-compatible / Ollama, e.g. http://localhost:11434/v1)
            <input id="sBaseUrl" placeholder="https://agentrouter.org/v1">
          </label>
          <label>Model Name
            <input id="sModel" placeholder="gemini-2.5-flash">
          </label>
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

<script>
let currentPack = null;
let lastPhase = null;
let activeSessionId = null;
let lastFiles = [];
let activeSubjFilter = 'ALL';
let deckIndex = 0;
let deckFlipped = false;

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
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

async function loadFiles() {
  const d = await (await fetch('/api/files')).json();
  lastFiles = d.files || [];
  document.getElementById('cntFiles').textContent = lastFiles.length;
  const tb = document.getElementById('filesTable');
  if (!lastFiles.length) {
    tb.innerHTML = '<p style="color:var(--muted);font-size:13px;margin:0">No files in inbox yet. Upload notes above or load the sample kit.</p>';
  } else {
    let h = '<table><tr><th>File</th><th>Subject</th><th>Topics</th><th>Guardrail</th><th>Actions</th></tr>';
    lastFiles.forEach((f, idx) => {
      const sec = f.status === 'quarantined'
        ? `<span class="pill kill">quarantined</span>`
        : (f.traps_removed > 0 || f.zw_removed > 0
           ? `<span class="pill warn">sanitised (${f.traps_removed}L, ${f.zw_removed}zw)</span>`
           : `<span class="pill ok">clean</span>`);
      h += `<tr><td><strong>${esc(f.filename)}</strong><div style="font-size:11px;color:var(--muted)">${esc(f.clean_chars)} chars</div></td><td>${esc(f.subject)}</td><td class="num">${esc((f.topics||[]).length)}</td><td>${sec}</td><td><button class="btn-secondary btn-sm" onclick="previewFile(${idx})">Inspect</button> <button class="btn-secondary btn-sm" data-fn="${esc(f.filename)}" onclick="archiveFile(this.dataset.fn)">Archive</button></td></tr>`;
    });
    tb.innerHTML = h + '</table>';
  }

  const subjects = [...new Set(lastFiles.filter(f=>f.status==='ok').map(f=>f.subject))].sort();
  const scope = document.getElementById('chatScope');
  const prevScope = scope.value;
  scope.innerHTML = '<option value="">All Subjects (' + subjects.length + ')</option>' + subjects.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('');
  scope.value = prevScope;

  const parsedMap = d.exam_dates_map || {};
  const sd = document.getElementById('subjectDatesList');
  if (!subjects.length) {
    sd.innerHTML = '<p style="color:var(--muted);font-size:13px;margin:0">Upload files first to configure per-subject deadlines.</p>';
  } else {
    sd.innerHTML = subjects.map(s => `<label style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:7px"><span style="color:var(--text);font-weight:600;min-width:85px">${esc(s)}</span><input class="subj-date" data-subj="${esc(s)}" type="date" value="${esc(parsedMap[s.toUpperCase()] || '')}" style="margin:0;flex:1"></label>`).join('');
  }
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

  const qc = document.getElementById('questionsCard');
  if (s.questions_md) { qc.style.display='block'; document.getElementById('questionsText').textContent=s.questions_md; }
  else { qc.style.display='none'; }

  document.getElementById('traceLog').textContent = (s.trace_tail || []).join('\n') || 'No trace events yet.';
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
      return `<div class="day-row ${isDone?'done':''}"><div class="day-head"><div><strong>${esc(d.date)}</strong> <span class="pill">${esc(d.kind)}</span></div>${isDone?'<span class="pill ok">Completed</span>':`<button class="btn-secondary btn-sm" onclick="markDone('${esc(d.date)}')">Mark Done &amp; Reshuffle</button>`}</div><ul class="topic-list">${d.items.map(it=>`<li>${esc(it)}</li>`).join('')}</ul></div>`;
    }).join('');
  }

  const qs = p.quiz_summary || {};
  document.getElementById('topQuiz').textContent = qs.attempts > 0 ? `${qs.avg_pct}% (${qs.attempts})` : '-';
  if (qs.attempts > 0) {
    let qh = `<p style="margin:0 0 10px">Attempts: <strong class="num">${esc(qs.attempts)}</strong> &middot; Avg accuracy: <strong class="lime num">${esc(qs.avg_pct)}%</strong></p><table><tr><th>Subject</th><th>Score</th><th>Accuracy</th></tr>`;
    for (const a of (qs.recent || []).slice(0, 12)) qh += `<tr><td>${esc(a.subject)}</td><td class="num">${esc(a.correct)}/${esc(a.total)}</td><td class="num">${esc(a.score_pct)}%</td></tr>`;
    document.getElementById('quizStats').innerHTML = qh + '</table>';
  }
  const m = p.mastery || [];
  if (m.length) {
    let h = '<table><tr><th>Topic</th><th>Score</th><th>Interval</th><th>Due</th></tr>';
    for (const r of m.slice(0, 35)) h += `<tr><td>${esc(r.topic_key)}</td><td class="num">${esc(r.last_score ?? '-')}</td><td class="num">${esc(r.interval_days)}d</td><td class="num">${esc(r.due_date || '-')}</td></tr>`;
    document.getElementById('masteryTable').innerHTML = h + '</table>';
  }

  if (st.phase === 'pack_generate' && (!currentPack || !currentPack.subjects || !currentPack.subjects.length)) {
    document.getElementById('packArea').innerHTML = `<p style="color:var(--teal);margin:0">Generating grounded flashcards &amp; quiz for <strong>${esc(st.current_subject || '...')}</strong>...</p>`;
  } else if (lastPhase === 'pack_generate' && st.phase !== 'pack_generate') {
    loadPack(); loadFiles();
  }
  lastPhase = st.phase;
}

let currentCatchup = null;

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

  let html = `<div class="box-head"><div><h2 style="margin:0">Daily Study Pack (${esc(currentPack.file)})</h2><div style="font-size:12px;color:var(--muted);margin-top:3px">Submitted: <strong class="num" style="color:var(--lime)">${submittedNames.length}/${subs.length}</strong> &middot; Pending: <strong class="num" style="color:var(--amber)">${pendingNames.length}</strong></div></div><button class="btn-primary btn-sm" id="btnCatchup" onclick="runCatchup()">AI Catch-Up Briefing</button></div>`;

  // Submitted vs Pending + AI Catchup container
  html += `<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;padding:10px 12px;background:var(--bg);border:1px solid var(--border);border-radius:9px;font-size:12.5px">`;
  html += `<div><span style="color:var(--muted)">Submitted:</span> ${submittedNames.length ? submittedNames.map(n=>`<span class="pill ok" style="margin-right:4px">${esc(n)} ${esc(stMap[n].correct)}/${esc(stMap[n].total)}</span>`).join('') : '<span style="color:var(--muted)">none yet</span>'}</div>`;
  html += `<div><span style="color:var(--muted)">Pending:</span> ${pendingNames.length ? pendingNames.map(n=>`<span class="pill warn" style="margin-right:4px">${esc(n)}</span>`).join('') : '<span class="pill ok">all complete</span>'}</div>`;
  html += `</div>`;

  if (currentCatchup) {
    html += `<div style="background:var(--teal-dim);border:1px solid rgba(79,209,181,0.3);border-radius:10px;padding:12px 14px;margin-bottom:16px"><div class="box-head" style="margin-bottom:6px"><strong style="color:var(--teal);font-size:13px">AI Catch-Up Coaching (${esc((currentCatchup.pending||[]).length)} pending, ${esc((currentCatchup.weak||[]).length)} to strengthen)</strong><button class="btn-secondary btn-sm" onclick="currentCatchup=null;renderPack()">Hide</button></div><pre style="max-height:280px">${esc(currentCatchup.catchup_md)}</pre></div>`;
  }

  // Subject filter pills with live submitted/pending badge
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
    html += `<div style="font-size:11.5px;color:var(--muted);margin-bottom:8px">${esc(card.subj)} &middot; Card <span class="num">${deckIndex+1}/${allCards.length}</span> (click to flip)</div>`;
    html += `<div style="font-size:16px;font-weight:600;color:${deckFlipped?'var(--lime)':'var(--text)'}">${esc(deckFlipped?card.a:card.q)}</div>`;
    html += `</div><div style="display:flex;justify-content:center;gap:8px;margin-top:10px">`;
    html += `<button class="btn-secondary btn-sm" onclick="deckIndex=(deckIndex-1+allCardsCount)%allCardsCount;deckFlipped=false;renderPack()">Previous</button>`;
    html += `<button class="btn-secondary btn-sm" onclick="deckFlipped=!deckFlipped;renderPack()">${deckFlipped?'Show Question':'Reveal Answer'}</button>`;
    html += `<button class="btn-secondary btn-sm" onclick="deckIndex=(deckIndex+1)%allCardsCount;deckFlipped=false;renderPack()">Next</button>`;
    html += `</div></div>`;
  }
  window.allCardsCount = Math.max(1, allCards.length);

  // Per-subject isolated workspace panel + per-subject quiz submission
  shown.forEach((sub) => {
    const si = subs.indexOf(sub);
    const sst = stMap[sub.subject];
    const savedAns = (sst && sst.answers) || {};
    const statusPill = sst && sst.submitted
      ? `<span class="pill ok">Submitted &middot; ${esc(sst.correct)}/${esc(sst.total)} (${esc(sst.score_pct)}%)</span>`
      : `<span class="pill warn">Not Submitted</span>`;

    html += `<div style="border:1px solid var(--border);background:var(--bg);border-radius:10px;padding:14px 16px;margin-bottom:14px">`;
    html += `<div class="box-head" style="margin-bottom:10px"><h3 style="font-size:15px;margin:0">${esc(sub.subject)}</h3>${statusPill}</div>`;
    if (sub.note) html += `<p style="color:var(--muted);font-size:12.5px;margin:0 0 10px">${esc(sub.note)}</p>`;
    if ((sub.flashcards||[]).length) {
      html += `<details style="margin-bottom:12px"><summary style="cursor:pointer;font-size:12.5px;color:var(--teal);font-weight:600">Flashcards (${sub.flashcards.length})</summary><div class="fc-grid" style="margin-top:8px">`;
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
    method:'POST',
    headers:{'Content-Type':'application/json'},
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
      method:'POST',
      headers:{'Content-Type':'application/json'},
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
async function loadChatHistory() {
  if (!activeSessionId) return;
  const r = await (await fetch(`/api/chat/messages?session_id=${encodeURIComponent(activeSessionId)}`)).json();
  const box = document.getElementById('chatBox');
  const msgs = r.messages || [];
  if (!msgs.length) {
    box.innerHTML = '<div class="bubble bot">Session ready. Select Scope, Grounding Mode &amp; Budget above, then ask any question.</div>';
    return;
  }
  box.innerHTML = msgs.map(m => {
    const src = (m.sources && m.sources.length)
      ? `<details class="sources-toggle"><summary style="cursor:pointer">Retrieved context (${m.sources.length} chunks)</summary><div style="margin-top:4px">${m.sources.map(c=>`<div>&bull; ${esc(c.section)} (BM25 ${esc(c.score)})</div>`).join('')}</div></details>`
      : '';
    return `<div class="bubble ${m.role==='user'?'user':'bot'}">${esc(m.content)}${src}</div>`;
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
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        session_id: activeSessionId,
        question: q,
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
  document.getElementById('complianceBox').innerHTML = (c.checks || []).map(x =>
    `<div style="padding:8px 0;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center"><span>${esc(x.name)}</span><span class="pill ${x.ok?'ok':'kill'}">${x.ok?'PASS':'FAIL'} &middot; ${esc(x.detail)}</span></div>`
  ).join('');
}

async function loadSettings() {
  const s = await (await fetch('/api/settings')).json();
  document.getElementById('sProvider').value = s.provider || 'gemini';
  document.getElementById('sBaseUrl').value = s.base_url || '';
  document.getElementById('sModel').value = s.model || 'gemini-2.5-flash';
  document.getElementById('sBudget').value = s.budget || 6000;
  document.getElementById('cfgStatus').textContent = s.has_key ? `Active key configured (${s.key_hint})` : 'No API key configured yet.';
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
