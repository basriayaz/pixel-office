"""Short helpers over ue.py: run Python in the open editor, take pictures."""
import sys, os, json, base64; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ue
PY = "editor_toolset.toolsets.python_scripting.PythonScriptingTools"; CAP = "SceneCaptureToolset.SceneCaptureToolset"
def tool(ts, n, a):
    if not ue.sid: ue.start()
    return ue.call("call_tool", {"toolset_name": ts, "tool_name": n, "arguments": a})
def text(d): return "\n".join(str(c.get("text", "")) for c in (d.get("result") or {"content": [{"text": str(d)}]}).get("content", []) if c.get("type") != "image")
def py(src): return text(tool(PY, "execute_python", {"script": {"content": "import unreal\n" + src, "language": "Python"}}))
def pic(path, **a):
    d = tool(CAP, "CaptureEditorViewport", a)
    for c in d.get("result", {}).get("content", []):
        if c.get("type") == "image": open(path, "wb").write(base64.b64decode(c["data"])); return path
    return text(d)[:800]
def find(pat, match="NAME", n=40): return text(tool(PY, "search_symbols", {"pattern": pat, "match": match, "max_results": n}))
def doc(name): return text(tool(PY, "get_symbol", {"name": name}))
