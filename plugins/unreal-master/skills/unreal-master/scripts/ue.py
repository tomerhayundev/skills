"""Talk to a running Unreal editor's own MCP server, with nothing to install. This computer only.
  ue.py sets                       names of all toolsets
  ue.py describe TOOLSET           what one toolset can do, with its inputs
  ue.py call TOOLSET TOOL '{json}' one tool (or @file.json)
  ue.py py FILE.py                 run a Python file inside the editor; its last line comes back
UE_MCP sets another address. Pictures that come back are saved beside the current folder in ue_shots."""
import base64, json, os, sys, time, urllib.request
URL = os.environ.get("UE_MCP", "http://127.0.0.1:8000/mcp"); sid = None; n = 0
PY = "editor_toolset.toolsets.python_scripting.PythonScriptingTools"

def rpc(method, params=None, note=False, timeout=900):
    global sid, n
    b = {"jsonrpc": "2.0", "method": method}
    if params is not None: b["params"] = params
    if not note: n += 1; b["id"] = n
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid: h["Mcp-Session-Id"] = sid
    r = urllib.request.urlopen(urllib.request.Request(URL, json.dumps(b).encode(), h), timeout=timeout)
    sid = r.headers.get("Mcp-Session-Id") or sid
    if note: r.read(); return
    if "event-stream" in (r.headers.get("Content-Type") or ""):
        for line in r:
            line = line.decode("utf-8", "replace").strip()
            if line.startswith("data:"):
                try: d = json.loads(line[5:])
                except ValueError: continue
                if d.get("id") == n: return d
        raise SystemExit("The connection ended with no answer. Is the editor still open?")
    return json.loads(r.read())

def start():
    try:
        rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "local", "version": "1"}})
    except OSError as e:
        raise SystemExit("No editor answers at %s (%s). Was its server started? See references/setup.md" % (URL, e))
    rpc("notifications/initialized", {}, True)

def tool(name, args):
    d = rpc("tools/call", {"name": name, "arguments": args})
    if "error" in d: return "ERROR " + json.dumps(d["error"])
    out = []
    for c in d["result"].get("content", []):
        if c["type"] == "text": out.append(c["text"])
        else:
            os.makedirs("ue_shots", exist_ok=True)
            f = os.path.abspath("ue_shots/%d.%s" % (time.time() * 1000, {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(c.get("mimeType"), "bin")))
            open(f, "wb").write(base64.b64decode(c["data"])); out.append("FILE " + f)
    return ("TOOL-ERROR " if d["result"].get("isError") else "") + "\n".join(out)

def call(ts, tn, args): return tool("call_tool", {"toolset_name": ts, "tool_name": tn, "arguments": args})

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if not a or a[0] not in ("sets", "describe", "call", "py"): raise SystemExit(__doc__)
    start()
    if a[0] == "sets": o = tool("list_toolsets", {})
    elif a[0] == "describe": o = tool("describe_toolsets", {"toolset_names": a[1:]})
    elif a[0] == "py": o = call(PY, "execute_python", {"script": {"content": open(a[1], encoding="utf-8").read(), "language": "Python"}})
    else:
        v = a[3] if len(a) > 3 else "{}"
        o = call(a[1], a[2], json.loads(open(v[1:], encoding="utf-8").read() if v.startswith("@") else v))
    print(o); sys.exit(1 if "ERROR" in o[:12] else 0)
