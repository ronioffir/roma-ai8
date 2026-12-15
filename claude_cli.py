"""Isolated one-shot calls to the Claude Code CLI (`claude -p`).

Each call is a separate process with no tools, no MCP servers, no settings or
CLAUDE.md, and no saved session. It runs from an empty folder, so a call sees
only its system prompt and the text on stdin: there is no context leak.
"""
import json
import re
import subprocess
import tempfile
import time

ISOLATION_FLAGS = [
    "--output-format", "json",
    "--tools", "",
    "--strict-mcp-config",
    "--no-session-persistence",
    "--setting-sources", "",
]
_EMPTY_CWD = tempfile.mkdtemp(prefix="l08_claude_")


def call_claude(system_prompt: str, text: str, model: str, retries: int = 2, timeout: int = 300) -> dict:
    """Run one `claude -p` call; return text, token usage, cost, seconds and any error."""
    cmd = ["claude", "-p", "--model", model, "--system-prompt", system_prompt, *ISOLATION_FLAGS]
    data, error, t0 = {}, None, time.time()
    for _ in range(retries + 1):
        t0 = time.time()
        try:
            p = subprocess.run(cmd, input=text, capture_output=True, text=True,
                               encoding="utf-8", cwd=_EMPTY_CWD, timeout=timeout)
            data = json.loads(p.stdout)
            error = data.get("result") if data.get("is_error") or p.returncode else None
        except (json.JSONDecodeError, subprocess.TimeoutExpired) as e:
            data, error = {}, f"{type(e).__name__}: {str(e)[:300]}"
        if error is None:
            break
    usage = data.get("usage", {})
    return {
        "text": (data.get("result") or "").strip(),
        # All input-side tokens: fresh input + cache writes + cache reads.
        "input_tokens": usage.get("input_tokens", 0)
        + usage.get("cache_creation_input_tokens", 0)
        + usage.get("cache_read_input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
        "cost_usd": float(data.get("total_cost_usd") or 0.0),
        "seconds": round(time.time() - t0, 2),
        "error": error,
    }


def parse_json(text: str):
    """Return the LAST valid JSON object in a model reply, or None.

    Models sometimes send a broken object followed by a "Correction:" with a
    valid one, so the last object that parses is taken as the answer.
    """
    decoder, found, end = json.JSONDecoder(), None, -1
    for m in re.finditer(r"\{", text):
        if m.start() < end:  # inside an object already parsed (e.g. nested "metrics")
            continue
        try:
            obj, stop = decoder.raw_decode(text, m.start())
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            found, end = obj, stop
    return found
