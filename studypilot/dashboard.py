"""Zero-dependency live web Control Room, Kill Switch & Interactive Quiz UI."""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import packs
from studypilot.config import RunConfig
from studypilot.runtime import StudyPilotEngine, watch_loop
from studypilot.storage import StudyStore

_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>StudyPilot — Autonomous Control Room</title>
<style>
  :root { --bg:#181818; --card:#202020; --border:#2e2e2e; --teal:#4fd1b5; --lime:#9ede8a; --red:#ff6b6b; --amber:#f6ad55; --text:#ececec; --muted:#9aa0a6; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); }
  header { display:flex; align-items:center; justify-content:space-between; padding:14px 24px; background:var(--card); border-bottom:1px solid var(--border); position:sticky; top:0; z-index:10; }
  .brand { display:flex; align-items:center; gap:10px; font-weight:700; font-size:18px; letter-spacing:-0.3px; }
  .badge { font-size:12px; padding:3px 9px; border-radius:999px; background:#263834; color:var(--teal); border:1px solid #355850; }
  .badge.killed { background:#3a1d1d; color:var(--red); border-color:#692c2c; }
  .controls { display:flex; gap:10px; }
  button { cursor:pointer; border:none; border-radius:8px; padding:8px 14px; font-weight:600; font-size:13px; transition:opacity .15s; }
  button:hover { opacity:0.88; }
  .btn-kill { background:var(--red); color:#111; }
  .btn-run { background:var(--teal); color:#111; }
  .btn-clear { background:#2c2c2c; color:var(--text); border:1px solid var(--border); }
  main { max-width:1200px; margin:0 auto; padding:20px 24px 60px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin-bottom:20px; }
  .kpi { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:14px 16px; }
  .kpi .label { font-size:12px; color:var(--muted); margin-bottom:6px; }
  .kpi .val { font-size:24px; font-weight:700; color:var(--teal); }
  .kpi .val.lime { color:var(--lime); }
  .tabs { display:flex; gap:8px; margin-bottom:16px; border-bottom:1px solid var(--border); padding-bottom:10px; }
  .tab { background:transparent; color:var(--muted); padding:7px 14px; border-radius:8px; }
  .tab.active { background:#263834; color:var(--teal); }
  .panel { display:none; }
  .panel.active { display:block; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px 18px; margin-bottom:14px; }
  pre { white-space:pre-wrap; font-family:ui-monospace,Consolas,monospace; font-size:12.5px; line-height:1.5; color:#d7e0df; margin:0; }
  .fc-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:12px; }
  .fc { background:#1b1b1b; border:1px solid var(--border); border-radius:10px; padding:14px; cursor:pointer; }
  .fc:hover { border-color:var(--teal); }
  .fc .q { font-weight:600; color:var(--teal); margin-bottom:8px; }
  .fc .a { color:var(--lime); font-size:13.5px; display:none; }
  .fc.open .a { display:block; }
  .mcq { margin-bottom:16px; padding-bottom:12px; border-bottom:1px solid var(--border); }
  .opt { display:block; margin:5px 0; font-size:13.5px; cursor:pointer; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th,td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--border); }
  th { color:var(--muted); font-weight:600; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <span style="color:var(--teal);font-family:monospace">[&gt;</span>
    <span>StudyPilot</span>
    <span id="statusBadge" class="badge">loading...</span>
  </div>
  <div class="controls">
    <button class="btn-run" onclick="triggerRun()">Run Unattended</button>
    <button class="btn-clear" onclick="clearStop()">Clear STOP</button>
    <button class="btn-kill" onclick="killAgent()">KILL SWITCH (STOP)</button>
  </div>
</header>
<main>
  <div class="grid">
    <div class="kpi"><div class="label">Phase / Steps</div><div class="val" id="kPhase">-</div></div>
    <div class="kpi"><div class="label">Files Ingested</div><div class="val" id="kFiles">0</div></div>
    <div class="kpi"><div class="label">Traps Neutralised</div><div class="val lime" id="kTraps">0</div></div>
    <div class="kpi"><div class="label">Zero-Width Stripped</div><div class="val" id="kZw">0</div></div>
    <div class="kpi"><div class="label">Date Conflicts Flagged</div><div class="val" id="kConf">0</div></div>
  </div>

  <div class="tabs">
    <button class="tab active" onclick="showTab('overview', this)">Live Monitor &amp; Report</button>
    <button class="tab" onclick="showTab('plan', this)">Plan &amp; Mastery (SM-2)</button>
    <button class="tab" onclick="showTab('quiz', this)">Flashcards &amp; Quiz</button>
    <button class="tab" onclick="showTab('trace', this)">Audit Trace</button>
  </div>

  <div id="overview" class="panel active">
    <div class="card"><h3 style="margin-top:0">Ingest Report</h3><pre id="ingestReport">No report yet.</pre></div>
  </div>
  <div id="plan" class="panel">
    <div class="card"><h3 style="margin-top:0">Adaptive Revision Plan</h3><pre id="planMd">No plan yet.</pre></div>
    <div class="card"><h3 style="margin-top:0">Topic Mastery (SM-2 Spaced Repetition)</h3><div id="masteryTable">No topics tracked yet.</div></div>
  </div>
  <div id="quiz" class="panel">
    <div id="packArea" class="card">No daily revision pack found yet. Configure GEMINI_API_KEY and click Run Unattended.</div>
  </div>
  <div id="trace" class="panel">
    <div class="card"><h3 style="margin-top:0">Recent Audit Events (trace.jsonl)</h3><pre id="traceLog">No events yet.</pre></div>
  </div>
</main>
<script>
let currentPack = null;
let lastPhase = null;
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function showTab(id, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
}
async function refresh() {
  const s = await (await fetch('/api/status')).json();
  const st = s.status || {};
  const b = document.getElementById('statusBadge');
  b.textContent = (st.status || 'idle') + (st.killed ? ' (STOPPED)' : '');
  b.className = 'badge' + (st.killed ? ' killed' : '');
  document.getElementById('kPhase').textContent = (st.phase || 'idle') + ' (' + (st.step||0) + '/' + (st.max_steps||200) + ')';
  document.getElementById('kFiles').textContent = (st.files_ok||0) + ' ok / ' + (st.files_quarantined||0) + ' quar.';
  document.getElementById('kTraps').textContent = st.traps_neutralised || 0;
  document.getElementById('kZw').textContent = st.zero_width_stripped || 0;
  document.getElementById('kConf').textContent = st.date_conflicts || 0;
  document.getElementById('ingestReport').textContent = s.ingest_report || 'No ingest report yet.';
  document.getElementById('traceLog').textContent = (s.trace_tail || []).join('\\n') || 'No trace events yet.';

  const p = await (await fetch('/api/plan')).json();
  document.getElementById('planMd').textContent = p.plan_md || 'No plan yet.';
  const m = p.mastery || [];
  if (m.length) {
    let h = '<table><tr><th>Topic</th><th>Last Score</th><th>Interval</th><th>Due</th></tr>';
    for (const r of m.slice(0, 40)) {
      h += `<tr><td>${esc(r.topic_key)}</td><td>${esc(r.last_score ?? '-')}</td><td>${esc(r.interval_days)}d</td><td>${esc(r.due_date || '-')}</td></tr>`;
    }
    h += '</table>';
    document.getElementById('masteryTable').innerHTML = h;
  }
  if (st.phase === 'pack_generate' && (!currentPack || !currentPack.subjects || !currentPack.subjects.length)) {
    document.getElementById('packArea').innerHTML = `<p>Generating daily flashcards &amp; quiz for <strong>${esc(st.current_subject || '...')}</strong> (paced for API quota)...</p>`;
  } else if (lastPhase === 'pack_generate' && st.phase !== 'pack_generate') {
    loadPack();
  }
  lastPhase = st.phase;
}
async function loadPack() {
  const res = await (await fetch('/api/pack')).json();
  currentPack = res;
  const area = document.getElementById('packArea');
  if (!res.subjects || !res.subjects.length) {
    area.innerHTML = '<p>No daily pack generated yet. Add an API key in .env and run the agent.</p>';
    return;
  }
  let html = `<h3>Pack: ${esc(res.file)}</h3>`;
  let totalQuiz = 0;
  res.subjects.forEach((sub, si) => {
    html += `<h4>${esc(sub.subject)}</h4>`;
    if (sub.note) {
      html += `<p style="color:var(--muted);font-size:13px">${esc(sub.note)}</p>`;
    }
    html += `<div class="fc-grid">`;
    sub.flashcards.forEach(c => {
      html += `<div class="fc" onclick="this.classList.toggle('open')"><div class="q">${esc(c.q)}</div><div class="a">${esc(c.a)}</div></div>`;
    });
    html += `</div><div style="margin-top:14px">`;
    sub.quiz.forEach((q, qi) => {
      totalQuiz++;
      html += `<div class="mcq" id="mcq_${si}_${qi}"><div><strong>Q${qi+1}.</strong> ${esc(q.question)}</div>`;
      for (const [k, v] of Object.entries(q.options)) {
        html += `<label class="opt"><input type="radio" name="q_${si}_${qi}" value="${esc(k)}"> ${esc(k)}) ${esc(v)}</label>`;
      }
      html += `<div class="qfb" id="fb_${si}_${qi}" style="font-size:12.5px;margin-top:4px"></div></div>`;
    });
    html += `</div>`;
  });
  if (totalQuiz > 0) {
    html += `<button class="btn-run" onclick="submitQuiz()">Submit Quiz &amp; Update SM-2 Mastery</button>`;
  }
  html += `<div id="quizRes" style="margin-top:12px"></div>`;
  area.innerHTML = html;
}
async function submitQuiz() {
  if (!currentPack || !currentPack.subjects) return;
  const answers = {};
  currentPack.subjects.forEach((sub, si) => {
    sub.quiz.forEach((q, qi) => {
      const sel = document.querySelector(`input[name="q_${si}_${qi}"]:checked`);
      const val = sel ? sel.value : '';
      if (sel) answers[`${si}:${qi}`] = val;
      const fb = document.getElementById(`fb_${si}_${qi}`);
      if (fb && q.answer) {
        const ok = val.toUpperCase() === q.answer.toUpperCase();
        fb.style.color = ok ? 'var(--lime)' : 'var(--red)';
        fb.textContent = ok ? 'Correct!' : `Correct answer: ${q.answer}`;
      }
    });
  });
  const r = await (await fetch('/api/quiz/submit', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({file:currentPack.file, answers})})).json();
  document.getElementById('quizRes').innerHTML = `<strong>Score: ${esc(r.correct)}/${esc(r.total)}</strong> — SM-2 mastery updated for ${esc((r.updated_subjects||[]).join(', ') || 'none')}.`;
  refresh();
}
async function killAgent() { await fetch('/api/kill', {method:'POST'}); refresh(); }
async function clearStop() { await fetch('/api/clear-stop', {method:'POST'}); refresh(); }
async function triggerRun() { await fetch('/api/run', {method:'POST'}); setTimeout(()=>{refresh(); loadPack();}, 1200); }
refresh(); loadPack(); setInterval(refresh, 2500);
</script>
</body>
</html>
"""


def serve_dashboard(cfg: RunConfig) -> int:
    """Start the local StudyPilot Control Room HTTP server."""
    output = cfg.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    kill_event = threading.Event()
    run_lock = threading.Lock()

    if cfg.watch:
        t = threading.Thread(target=watch_loop, args=(cfg, kill_event), daemon=True)
        t.start()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def _json(self, code: int, payload: Any) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/":
                body = _HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if path == "/api/status":
                st_file = output / "status.json"
                rep_file = output / "ingest-report.md"
                tr_file = output / "trace.jsonl"
                status = json.loads(st_file.read_text(encoding="utf-8")) if st_file.exists() else {}
                report = rep_file.read_text(encoding="utf-8") if rep_file.exists() else ""
                tail = tr_file.read_text(encoding="utf-8").splitlines()[-25:] if tr_file.exists() else []
                self._json(200, {"status": status, "ingest_report": report, "trace_tail": tail})
                return

            if path == "/api/plan":
                plan_file = output / "plan.md"
                store = StudyStore(output / "studypilot.db")
                self._json(200, {
                    "plan_md": plan_file.read_text(encoding="utf-8") if plan_file.exists() else "",
                    "mastery": store.list_mastery(),
                })
                return

            if path == "/api/pack":
                packs_dir = output / "packs"
                files = sorted(packs_dir.glob("*.md"), reverse=True) if packs_dir.is_dir() else []
                if not files:
                    self._json(200, {"file": None, "subjects": []})
                    return
                parsed = packs.parse_pack_markdown(files[0].read_text(encoding="utf-8"))
                parsed["file"] = files[0].name
                self._json(200, parsed)
                return

            self._json(404, {"error": "not found"})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            length = int(self.headers.get("Content-Length", "0") or "0")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
            except json.JSONDecodeError:
                data = {}

            if path == "/api/kill":
                (output / "STOP").write_text("STOP\n", encoding="utf-8")
                kill_event.set()
                self._json(200, {"ok": True, "action": "STOP written"})
                return

            if path == "/api/clear-stop":
                kill_event.clear()
                for p in (cfg.inbox.resolve() / "STOP", output / "STOP"):
                    if p.exists():
                        p.unlink()
                self._json(200, {"ok": True, "action": "STOP cleared"})
                return

            if path == "/api/run":
                def _bg() -> None:
                    with run_lock:
                        kill_event.clear()
                        StudyPilotEngine(cfg, kill_event=kill_event).run_once()

                threading.Thread(target=_bg, daemon=True).start()
                self._json(202, {"ok": True, "started": True})
                return

            if path == "/api/quiz/submit":
                packs_dir = (output / "packs").resolve()
                fname = str(data.get("file") or "")
                target = (packs_dir / fname).resolve() if fname else None
                if not target or packs_dir not in target.parents or not target.exists():
                    self._json(404, {"error": "pack not found"})
                    return
                parsed = packs.parse_pack_markdown(target.read_text(encoding="utf-8"))
                answers = data.get("answers") or {}
                correct = 0
                total = 0
                updated_subjects: list[str] = []
                store = StudyStore(output / "studypilot.db")
                for si, sub in enumerate(parsed["subjects"]):
                    sub_ok = 0
                    sub_tot = 0
                    for qi, q in enumerate(sub["quiz"]):
                        if not q.get("answer"):
                            continue
                        sub_tot += 1
                        total += 1
                        if str(answers.get(f"{si}:{qi}", "")).upper() == q["answer"].upper():
                            sub_ok += 1
                            correct += 1
                    if sub_tot > 0:
                        quality = 5 if sub_ok == sub_tot else (4 if sub_ok / sub_tot >= 0.6 else 1)
                        store.record_review(sub["subject"], sub["subject"], quality=quality)
                        updated_subjects.append(sub["subject"])
                self._json(200, {"correct": correct, "total": total, "updated_subjects": updated_subjects})
                return

            self._json(404, {"error": "not found"})

    server = ThreadingHTTPServer(("127.0.0.1", cfg.port), Handler)
    print(f"StudyPilot Control Room listening on http://127.0.0.1:{cfg.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        kill_event.set()
        server.shutdown()
    return 0
