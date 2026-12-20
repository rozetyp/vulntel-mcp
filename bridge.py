#!/usr/bin/env python3
"""Minimal MIT-licensed stdio-to-Streamable-HTTP bridge for the vulntel MCP server.

Forwards line-delimited JSON-RPC 2.0 messages from stdin to https://mcp.vulntel.com/mcp
and writes JSON-RPC responses back to stdout. Uses Python 3 stdlib only.

Environment variables:
  VULNTEL_API_KEY   Optional free key from https://mcp.vulntel.com/signup
                    (without it, 9 tools run keyless at 200 calls/day per IP).
  VULNTEL_MCP_URL   Override endpoint (default: https://mcp.vulntel.com/mcp).
"""
import json
import os
import sys
import urllib.error
import urllib.request

MCP_URL = os.environ.get("VULNTEL_MCP_URL", "https://mcp.vulntel.com/mcp")
API_KEY = os.environ.get("VULNTEL_API_KEY", "").strip()


def _parse_response(body: str):
    out = []
    text = body.strip()
    if not text:
        return out
    if text.startswith("{") or text.startswith("["):
        parsed = json.loads(text)
        return parsed if isinstance(parsed, list) else [parsed]
    for line in text.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            if payload and payload != "[DONE]":
                out.append(json.loads(payload))
    return out


def _forward(line: str, session_id: str) -> tuple[list, str]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "vulntel-stdio-bridge/1.2.1",
    }
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    if session_id:
        headers["Mcp-Session-Id"] = session_id

    req = urllib.request.Request(MCP_URL, data=line.encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            new_sid = resp.headers.get("Mcp-Session-Id") or session_id
            raw = resp.read().decode("utf-8", "replace")
            return _parse_response(raw), new_sid
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", "replace")
        try:
            msg = json.loads(raw)
        except Exception:
            msg = {"jsonrpc": "2.0", "id": None, "error": {"code": -32000, "message": f"HTTP {err.code}: {raw[:300]}"}}
        return [msg], session_id


def main() -> None:
    session_id = ""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req_obj = json.loads(line)
        except json.JSONDecodeError as err:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(err)}}) + "\n")
            sys.stdout.flush()
            continue
        req_id = req_obj.get("id") if isinstance(req_obj, dict) else None
        try:
            msgs, session_id = _forward(line, session_id)
        except Exception as err:  # noqa: BLE001
            msgs = ([{"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(err)}}]
                    if req_id is not None else [])
        try:
            for msg in msgs:
                sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except BrokenPipeError:
            return


if __name__ == "__main__":
    main()
