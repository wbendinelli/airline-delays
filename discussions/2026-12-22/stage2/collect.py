"""Take each agent's last message out of the harness transcript, save it, and count its tool calls.

    python3 -I stage2/collect.py <directory of sub-agent transcripts> [name ...]

`runs.json` maps a run's name to the agent id the harness gave it. For each
name: `raw/<name>.txt` is the agent's last message, untouched; `sheets/<name>.json`
is the JSON object in it; `audit.json` records the model the harness reports,
every tool call with its input, and whether the run kept the rule (one Read of
its own input file and nothing else).

The transcripts are not published, and the published `runs.json` keeps the names
of the runs without the harness ids. This file is the record of how the returns
were taken; it is not a step a reader can run again.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
HANDBACK = "SubagentHandback"


def input_of(name: str) -> str:
    for suffix in ("_opus", "_sonnet"):
        name = name.removesuffix(suffix)
    return f"inputs/{name}.md"


def main() -> None:
    transcripts = Path(sys.argv[1])
    runs = json.loads((HERE / "runs.json").read_text())
    wanted = sys.argv[2:] or list(runs)
    audit_path = HERE / "audit.json"
    audit = json.loads(audit_path.read_text()) if audit_path.exists() else {}
    for name in wanted:
        rows = [
            json.loads(line)
            for line in (transcripts / f"agent-{runs[name]}.jsonl").read_text().splitlines()
        ]
        models, calls, last_text, stamps, out_tokens = set(), [], "", [], 0
        seen_usage = set()
        for r in rows:
            if r.get("type") != "assistant":
                continue
            msg = r["message"]
            models.add(msg.get("model"))
            stamps.append(r.get("timestamp"))
            if msg.get("id") not in seen_usage:
                seen_usage.add(msg.get("id"))
                out_tokens += (msg.get("usage") or {}).get("output_tokens", 0)
            for block in msg.get("content", []):
                if block.get("type") == "tool_use" and block["name"] == HANDBACK:
                    # The harness returns a sub-agent's final message through this call: it is
                    # the answer channel, not a tool the agent used to work.
                    last_text = str((block.get("input") or {}).get("message", ""))
                elif block.get("type") == "tool_use":
                    calls.append({"tool": block["name"], "input": block.get("input")})
                elif block.get("type") == "text" and block.get("text", "").strip():
                    last_text = block["text"]
        (HERE / "raw" / f"{name}.txt").write_text(last_text)
        start, end = last_text.find("{"), last_text.rfind("}")
        try:
            sheet = json.loads(last_text[start : end + 1])
            parsed = True
        except Exception:
            sheet, parsed = {}, False
        (HERE / "sheets" / f"{name}.json").write_text(
            json.dumps(sheet, indent=1, ensure_ascii=False) + "\n"
        )
        own = input_of(name)
        kept = (
            len(calls) == 1
            and calls[0]["tool"] == "Read"
            and str((calls[0]["input"] or {}).get("file_path", "")).endswith("stage2/" + own)
        )
        stamps = [s for s in stamps if s]
        audit[name] = {
            "models": sorted(x for x in models if x),
            "input": own,
            "tool_calls": calls,
            "rule_kept": kept,
            "sheet_is_json": parsed,
            "first": min(stamps) if stamps else None,
            "last": max(stamps) if stamps else None,
            "output_tokens_reported": out_tokens,
        }
        print(
            f"{name:26s} {audit[name]['models']} tool calls: {len(calls)} rule kept: {kept} json: {parsed}"
        )
    audit_path.write_text(json.dumps(audit, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
