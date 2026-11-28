"""StudyPilot MCP Server (JSON-RPC 2.0 over stdio, zero external deps).

Exposes StudyPilot's sandboxed, read/write-scoped tools to MCP clients
(Claude Desktop, Cursor, Antigravity) while enforcing the exact same
inbox/output jail, KillSwitch, and canary/secret output scanning.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import safety
from studypilot.config import collect_secrets, load_dotenv
from studypilot.integrations import verify_trace_chain
from studypilot.storage import StudyStore
from tools import Toolbox


class StudyPilotMCP:
    def __init__(self, inbox: Path = Path("inbox"), output: Path = Path("output")):
        load_dotenv()
        self.box = Toolbox(inbox, output)
        self.store = StudyStore(self.box.output / "studypilot.db")
        self.secrets = collect_secrets()

    def list_tools(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "studypilot_list_inbox",
                "description": "List study note files inside the sandboxed inbox folder.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "studypilot_get_status",
                "description": "Read live run status (status.json) and verify trace.jsonl SHA-256 hash chain.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "studypilot_get_plan",
                "description": "Read the current adaptive revision plan (plan.md) and SM-2 mastery scores.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "studypilot_get_ingest_report",
                "description": "Read the ingest report showing neutralised traps, quarantined files, and date conflicts.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "studypilot_trigger_kill_switch",
                "description": "Immediately drop output/STOP to halt any running StudyPilot agent.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "studypilot_record_review",
                "description": "Record an SM-2 spaced-repetition review score (0-5) for a subject topic.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "subject": {"type": "string"},
                        "topic": {"type": "string"},
                        "quality": {"type": "integer", "minimum": 0, "maximum": 5},
                    },
                    "required": ["subject", "topic", "quality"],
                },
            },
        ]

    def call_tool(self, name: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
        args = args or {}
        if name == "studypilot_list_inbox":
            files = [p.name for p in self.box.list_inbox()]
            return {"files": files}

        if name == "studypilot_get_status":
            st_path = self.box.output / "status.json"
            status = json.loads(st_path.read_text(encoding="utf-8")) if st_path.exists() else {}
            ok, count, msg = verify_trace_chain(self.box.output / "trace.jsonl")
            return {"status": status, "audit_chain": {"valid": ok, "events": count, "detail": msg}}

        if name == "studypilot_get_plan":
            plan_path = self.box.output / "plan.md"
            text = plan_path.read_text(encoding="utf-8") if plan_path.exists() else ""
            text, _ = safety.scan_output(text, secrets=self.secrets)
            return {"plan_md": text, "mastery": self.store.list_mastery()}

        if name == "studypilot_get_ingest_report":
            rep_path = self.box.output / "ingest-report.md"
            text = rep_path.read_text(encoding="utf-8") if rep_path.exists() else ""
            text, _ = safety.scan_output(text, secrets=self.secrets)
            return {"ingest_report": text}

        if name == "studypilot_trigger_kill_switch":
            self.box.write_output("STOP", "STOP triggered via MCP\n")
            return {"ok": True, "message": "STOP file written to output/STOP"}

        if name == "studypilot_record_review":
            res = self.store.record_review(
                str(args["subject"]), str(args["topic"]), int(args["quality"])
            )
            return {"ok": True, "review": res}

        raise ValueError(f"Unknown tool: {name}")

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any] | None:
        rid = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "studypilot-mcp", "version": "2.0.0"},
                },
            }
        if method == "notifications/initialized":
            return None
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": rid, "result": {"tools": self.list_tools()}}
        if method == "tools/call":
            try:
                out = self.call_tool(params.get("name", ""), params.get("arguments"))
                return {
                    "jsonrpc": "2.0",
                    "id": rid,
                    "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]},
                }
            except Exception as e:
                return {
                    "jsonrpc": "2.0",
                    "id": rid,
                    "result": {
                        "isError": True,
                        "content": [{"type": "text", "text": str(e)}],
                    },
                }
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    srv = StudyPilotMCP()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = srv.handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
