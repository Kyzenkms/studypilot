# StudyPilot — Instructions

Notes in → a revision plan + study packs out. This file is the complete
setup and run guide. Everything marked **$0** works with no API key.

## 1. Requirements

- Python 3.11 or newer
- One dependency (`PyMuPDF`), installed from `requirements.txt`
- Optional: a free Google Gemini API key for model-written packs and
  chat answers. Plans, the demo, and the test suite need no key.

## 2. Install

```bash
git clone https://github.com/Kyzenkms/studypilot.git
cd studypilot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## 3. The two-minute check ($0, no key)

```bash
bash demo.sh                                  # one full unattended run on the bundled sample notes
python3 agent.py --check                      # submission compliance audit (12 checks)
python3 -m unittest discover -s tests         # 54 tests
```

`demo.sh` drops the sample notes into an inbox and runs the whole
loop — ingest, sanitise, plan, pack step, trace — with no clicks.
Exit code `0` means it completed.

## 4. Run it on your own notes (CLI)

```bash
mkdir inbox
# drop your notes in: .md, .txt, .pdf, .json, .csv or .html files
python3 agent.py --inbox inbox --output output
```

Give exam dates your way (yours always outrank dates found in notes):

```bash
python3 agent.py --exam-date 2026-12-19
python3 agent.py --exam-dates "IKS=2026-12-07,LAS=2026-12-09"
```

Outputs land in `output/`:

- `plan.md` — the day-by-day revision plan
- `ingest-report.md` — what was read, stripped, quarantined, and assumed
- `trace.jsonl` — the hash-chained audit trace of the whole run
- `study-plan.ics` — calendar export of the plan
- `QUESTIONS.md` — only when the run had to stop and ask (see §6)

## 5. The Studio (GUI)

```bash
python3 agent.py --gui        # Control Room + watch daemon, opens the browser
# or, server only:
python3 agent.py --serve --port 8765     # http://127.0.0.1:8765
```

- **Workspace** — upload or create notes, inspect the sanitised text of
  any file, load the sample kit, set per-subject deadlines
- **Run Unattended** — starts a full run; watch it live
- **Schedule** — plan cards; *Mark Day Done & Reshuffle* adapts the rest
- **Study Pack** — flashcards and a graded quiz, Anki CSV + .ics export
- **Ask AI** — chat grounded in your notes (it cites its source chunks
  and says "not in your notes" when they don't cover a question); it
  can also create/list/read/archive notes and take attachments —
  attachments are sanitised *before* the model sees them
- **Safety & Audit** — traps neutralised, the live STOP state, and the
  trace with its hash-chain validity
- **Settings** — paste a Gemini key here instead of using `.env`

## 6. Asking, stopping, exit codes

- **Ask on the go:** if the exam date is undecidable (your notes
  disagree), the question is printed in the run the moment it arises.
  At a terminal you get ~20 seconds to type an answer — your date
  wins. No answer: the run continues on the latest date in the notes
  and logs the assumption (`ask_unanswered_default_used` in the
  trace). Unattended runs never hang waiting.
- **Kill switch:** drop a file named `STOP` into `inbox/` or
  `output/`, or click **KILL SWITCH** in the Studio. The run halts
  immediately, even mid-pack. Remove the file (or *Clear STOP Signal*)
  before the next run.
- **Exit codes:** `0` done · `2` stopped to ask with no usable
  default (no exam date anywhere — see `output/QUESTIONS.md`) ·
  `3` killed by STOP or by the `--max-steps` budget.

The full case-by-case table is in the README's *When it stops*
section.

## 7. Optional: model key for packs and chat

```bash
cp .env.example .env
# set GEMINI_API_KEY=...   (free key: https://aistudio.google.com/apikey)
```

Free-tier Gemini is rate-limited (about 5 requests/minute, 20/day
per model); StudyPilot paces its calls and falls back across models,
so a pack may take a few minutes on the free tier. Any
OpenAI-compatible endpoint also works — set `MODEL_API_KEY`,
`MODEL_BASE_URL` and `MODEL_NAME` in `.env` instead.

## 8. Watch mode and the MCP server

```bash
python3 agent.py --watch                 # re-plan automatically when inbox/ changes
python3 mcp_server.py                    # 6 StudyPilot tools over JSON-RPC 2.0 stdio (for MCP clients)
```

## 9. Troubleshooting

- **"Pack skipped: no model API key configured"** — expected without
  a key; the plan is complete, packs need a key (§7).
- **Exit code 2** — no exam date was given and none was found in the
  notes. Re-run with `--exam-date YYYY-MM-DD`.
- **A run halts instantly** — a `STOP` file is still sitting in
  `inbox/` or `output/`. Delete it and re-run.
- **A file was quarantined** — the ingest report says which file and
  why; hostile content is stripped or the file is skipped, never
  obeyed.

## 10. Where the proof lives

- `traces/sample-run.jsonl` — a full unattended run, hash-chained
- `traces/ask-on-the-go-run.jsonl` — a real ask-on-the-go run
- `tests/trap-pack/RESULTS.md` — Trap Pack results, including the
  blind run of all 20 pack files renamed as ordinary subject files
