"""Local EdsacLX stdio add-on; local graphical session, no shell tool."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BINARY=str((Path(os.environ.get("OXO_HOME",Path.home()/".local/share/oxo-1952"))/".EdsacLX").resolve())
XD="/usr/bin/xdotool"
CONTROLS={"start":(350,231),"dial0":(555,372),"dial1":(587,323),
          "dial2":(578,307),"dial3":(563,300),"dial4":(547,300),
          "dial5":(530,308),"dial6":(521,323),"dial7":(520,340),
          "dial8":(528,356),"dial9":(539,368)}
SCHEMA={"type":"object","properties":{"control":{"enum":list(CONTROLS)}},"required":["control"],"additionalProperties":False}
TOOLS=[{"name":"edsac_window_status","description":"Check the local EDSAC simulator window. No other windows are read.",
        "inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
       {"name":"edsac_press_control","description":"Physically click Start or a numbered dial control in the focused historical EDSAC simulator.",
        "inputSchema":SCHEMA}]

def x(*args):
    return subprocess.check_output([XD,*args],text=True,timeout=2,stderr=subprocess.DEVNULL).strip()

def target():
    w=x("getactivewindow")
    if not re.fullmatch(r"[0-9]+",w):raise ValueError("no active game")
    if x("getwindowname",w)!="Edsac":raise ValueError("the EDSAC window must be active")
    pid=x("getwindowpid",w)
    if not pid.isdecimal() or os.readlink(f"/proc/{pid}/exe")!=BINARY:
        raise ValueError("unexpected window owner")
    if Path(f"/proc/{pid}").stat().st_uid!=os.geteuid():
        raise ValueError("window is not owned by this desktop account")
    g=dict(v.split("=",1) for v in x("getwindowgeometry","--shell",w).splitlines())
    if (g.get("WIDTH"),g.get("HEIGHT"))!=("614","386"):
        raise ValueError("window must be the tested size")
    return w

def call(name,args):
    if name=="edsac_window_status" and args=={}:
        target()
        return {"ready":True,"controls":list(CONTROLS)}
    if name!="edsac_press_control" or not isinstance(args,dict) or set(args)!={"control"}:
        raise ValueError("unavailable tool or arguments")
    c=args["control"]
    if not isinstance(c,str) or c not in CONTROLS:raise ValueError("unknown control")
    w=target()
    px,py=CONTROLS[c]
    x("mousemove","--window",w,str(px),str(py))
    if target()!=w:raise ValueError("focus changed")
    x("click","1")
    return {"pressed":c,"input":"desktop mouse"}

def run():
    if os.geteuid()==0:
        raise SystemExit("Use the non-root owner desktop account.")
    for line in iter(lambda:sys.stdin.buffer.readline(8193),b""):
        if len(line)>8192:break
        try:q=json.loads(line)
        except (ValueError,RecursionError):continue
        if not isinstance(q,dict) or "id" not in q or q.get("jsonrpc")!="2.0":continue
        rid=q["id"]
        if type(rid) not in (str,int):continue
        method=q.get("method"); p=q.get("params",{})
        obj={"jsonrpc":"2.0","id":rid}
        if method=="initialize":
            obj["result"]={"protocolVersion":"2025-11-25","serverInfo":{"name":"oxo-edsac-local","version":"0.1.0"},"capabilities":{"tools":{}}}
        elif method=="ping":obj["result"]={}
        elif method=="tools/list":obj["result"]={"tools":TOOLS}
        elif method=="tools/call":
            try:
                if not isinstance(p,dict):raise ValueError("invalid request")
                data=call(p.get("name"),p.get("arguments",{}))
                obj["result"]={"structuredContent":data,"content":[{"type":"text","text":json.dumps(data)}],"isError":False}
            except (ValueError,OSError,subprocess.SubprocessError):
                obj["result"]={"content":[{"type":"text","text":"Control refused or game window unavailable."}],"isError":True}
        else:obj["error"]={"code":-32601,"message":"method not found"}
        print(json.dumps(obj),flush=True)

if __name__=="__main__":
    run()
