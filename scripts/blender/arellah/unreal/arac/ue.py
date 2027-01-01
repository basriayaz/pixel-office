#!/usr/bin/env python3
"""Talk to the open Unreal editor over its own MCP server (localhost only).
ue.py list | ue.py describe <toolset> | ue.py call <mcp tool> '<json args>'"""
import json, sys, urllib.request
URL = "http://127.0.0.1:8000/mcp"; sid = None; n = 0
def post(method, params=None, note=False):
    global sid, n
    m = {"jsonrpc": "2.0", "method": method, "params": params or {}}
    if not note: n += 1; m["id"] = n
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid: h["Mcp-Session-Id"] = sid; h["MCP-Protocol-Version"] = "2025-06-18"
    r = urllib.request.urlopen(urllib.request.Request(URL, json.dumps(m).encode(), h), timeout=100)
    sid = r.headers.get("Mcp-Session-Id") or sid
    if note: return
    if "event-stream" in (r.headers.get("Content-Type") or ""):
        for line in r:
            if line.startswith(b"data:"):
                d = json.loads(line[5:])
                if d.get("id") == n: return d
        return None
    return json.loads(r.read() or b"null")
def start():
    d = post("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "local", "version": "1"}})
    post("notifications/initialized", note=True); return d
def call(name, args): return post("tools/call", {"name": name, "arguments": args})
if __name__ == "__main__":
    i = start(); a = sys.argv[1:]
    if a[0] == "tools": print(json.dumps(i, indent=1)[:3000]); print(json.dumps(post("tools/list"), indent=1))
    elif a[0] == "call":
        d = call(a[1], json.loads(a[2]) if len(a) > 2 else {})
        for c in (d.get("result") or {}).get("content", []): print(c.get("text") or c.get("type"))
        if "error" in d: print(d["error"])
