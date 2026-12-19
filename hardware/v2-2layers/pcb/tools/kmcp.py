"""Tiny MCP stdio client for `kelvin mcp PROJECT` (lets long jobs and accept flags run headless).
usage: kmcp.py PROJECT CALLS_JSON_FILE  -- file holds a list of {"tool":..., "args":{...}}; args may use "code_file"
"""
import json, subprocess, sys, os
K = "/Users/boyd/kelvin-build/target/debug/kelvin"
proj, callf = sys.argv[1], sys.argv[2]
calls = json.load(open(callf))
import re
rule_id = None  # "$RULE_ID" in args is replaced by the rule_id of the last reply (for save with expected_rules)
p = subprocess.Popen([K, "mcp", proj], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
def send(obj): p.stdin.write(json.dumps(obj) + "\n"); p.stdin.flush()
def recv(want):
    while True:
        line = p.stdout.readline()
        if not line: raise SystemExit("server closed")
        try: m = json.loads(line)
        except Exception: continue
        if m.get("id") == want: return m
send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "kmcp", "version": "0"}}})
recv(1)
send({"jsonrpc": "2.0", "method": "notifications/initialized"})
for i, c in enumerate(calls):
    args = dict(c["args"])
    if "code_file" in args: args["code"] = open(args.pop("code_file")).read()
    args = {k: (rule_id if v == "$RULE_ID" else v) for k, v in args.items()}
    send({"jsonrpc": "2.0", "id": 10+i, "method": "tools/call", "params": {"name": c["tool"], "arguments": args}})
    m = recv(10+i)
    print(f"===== call {i}: {c['tool']}")
    res = m.get("result", m)
    for ct in res.get("content", []):
        if ct.get("type") == "text":
            print(ct["text"])
            mm = re.search(r"^rule_id: (\S+)", ct["text"], re.M)
            if mm: rule_id = mm.group(1)
        else: print("[%s content]" % ct.get("type"))
    if "error" in m: print(json.dumps(m["error"]))
    sys.stdout.flush()
p.stdin.close(); p.terminate()
