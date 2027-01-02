"""Session-local receiver for the selected alternative. Only typed operations from approved private peers."""
import configparser,os,re,signal,socket,struct,threading,time
from pathlib import Path
from catalog import REV,approved_revolution,approved,read_rows,CORDIAL_REF
from ownership import belongs
from tasks import ROOT
from client_gate import destination
from diagnostics import emit

def current_caller(tasks,rows,process):
    return process.poll() is None and any(tasks.running.get(k) is process
        and approved_revolution(r) and getattr(process,"prism_identity",None)==(r["hash"],r["commit"])
        for k,r in rows.items())

def packet(conn):
    # One challenge and one bounded record per authenticated connection. A
    # previously captured record is not valid on a retry or a different socket.
    challenge=os.urandom(16)
    conn.sendall(challenge)
    data,_,flags,_=conn.recvmsg(192)
    if flags & (socket.MSG_TRUNC|socket.MSG_CTRUNC) or data[:16]!=challenge:
        raise ValueError("Invalid client packet")
    return data[16:].decode("ascii")


def owner(pid):
    cfg=configparser.ConfigParser(interpolation=None,strict=False)
    with open(f"/proc/{pid}/root/.flatpak-info","rb") as f:
        cfg.read_string(f.read(65536).decode("utf-8"))
    return cfg["Application"]["name"],cfg["Instance"]["app-commit"]

def verified(pid,process,app,commit):
    return process is not None and belongs(pid,process) and owner(pid)==(app,commit) and process.poll() is None

def serve(dash):
    key=os.environ.get("RI_CLIENT","")
    if not re.fullmatch("[a-f0-9]{32}",key):return
    addr=Path(os.environ["XDG_RUNTIME_DIR"])/"revo-open"/"client.sock"
    listener=socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET)
    listener.bind(str(addr))
    listener.listen(3)
    dash.tasks.client_dashboard=dash
    def run():
        while True:
            conn,_=listener.accept()
            with conn:
                try:
                    conn.settimeout(2)
                    ok=handle(dash,key,conn)
                    conn.sendall(b"ok" if ok else b"no")
                except Exception:
                    emit(key,"Prism route declined - peer or connection unavailable")
    threading.Thread(target=run,daemon=True).start()

def handle(dash,key,conn):
    def decline(reason):
        emit(key,"Prism route declined - "+reason)
        return False
    pid,uid,_=struct.unpack("3i",conn.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
    if uid!=os.getuid() or pid<=1:return decline("peer identity")
    rows=read_rows(ROOT)
    callers=[dash.tasks.running.get(k) for k,r in rows.items()
             if approved_revolution(r) and verified(pid,dash.tasks.running.get(k),REV,r["commit"])]
    if len(callers)!=1 or not current_caller(dash.tasks,rows,callers[0]):
        return decline("caller not approved")
    if os.getenv("RI_CLIENT")!=key or not approved(rows.get(key,{})):
        return decline("client not selected or approved")
    try:
        msg=packet(conn)
        url=destination(msg)
    except ValueError:return decline("unsupported or malformed request")
    kind=msg.split(" ",1)[0]
    if kind=="private":
        from client_menu import autoplay
        if not autoplay(Path("/ri-prefs"),key,"cordial-private"):
            return decline("enable Auto-play private links")
    callers[0].startup_activity=True
    if not route(dash,key,rows[key],kind,url,callers[0]):
        return decline("window ownership, close or approval changed")
    emit(key,"Prism route accepted - "+kind)
    return True

REBIND="Rebinding Sober (not sending WM_DELETE; a second instance cannot start)"
CLOCK=re.compile(r"^(?:\[?(?:[0-9]{4}-[0-9]{2}-[0-9]{2}[T ])?[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z)?\]?\s+)")
RUNTIME_LOG=re.compile(
    r"\[[0-9]{2}:[0-9]{2}:[0-9]{2}\] (?:\[[^\[\]\r\n]{1,48}\] )?(INFO|DEBUG): ([^\r\n]+)"
)
REJOIN_WINDOW=6
FAILURE_WINDOW=90
CORDIAL_APP=CORDIAL_REF.split("/")[1]
EXECUTABLES={"/app/bin/cordial-shell","/app/bin/cordial-run"}


def matched_client(tasks,caller):
    dash=getattr(tasks,"client_dashboard",None)
    saved=getattr(dash,"match_saved",None)
    key=os.getenv("RI_CLIENT","")
    old=tasks.running.get(key)
    if (not saved or old is None or saved[0] is not old or old.poll() is not None
            or getattr(old,"prism_rejoin_handled",False)):
        return None
    rows=read_rows(ROOT)
    row=rows.get(key,{})
    if (approved(row) and getattr(old,"prism_identity",None)==(row["hash"],row["commit"])
            and current_caller(tasks,rows,caller)):
        return key,old
    return None


def queue_retry_close(tasks,caller,matched,now):
    if matched is None:
        return
    key,old=matched
    pending=getattr(caller,"rejoin_ticket",None)
    if pending and pending[1] is old and now-pending[0]<=REJOIN_WINDOW:
        return
    ticket=(now,old)
    caller.rejoin_ticket=ticket
    tasks.request(("client-rejoin-close",caller,ticket),key)


def observe_rejoin(tasks,caller,line):
    """Follow explicit reconnect intent on the tracked macro's live stdout."""
    text=line.rstrip("\r\n")
    event=RUNTIME_LOG.fullmatch(text)
    level,text=event.groups() if event else ("",CLOCK.sub("",text,count=1))
    now=time.monotonic()
    if text==REBIND and level in ("","INFO","DEBUG"):
        caller.rebind_at=now
    elif text=="Closing Roblox" and level in ("","INFO"):
        started=getattr(caller,"rebind_at",None)
        caller.rebind_at=None
        if started is not None and 0<=now-started<=REJOIN_WINDOW:
            queue_retry_close(tasks,caller,matched_client(tasks,caller),now)
    elif level=="DEBUG" and text=="Rejoining: disconnect":
        caller.rejoin_failure=None
        queue_retry_close(tasks,caller,matched_client(tasks,caller),now)
    elif level=="INFO" and text in ("Disconnected During Reconnect","Disconnected During Game Load"):
        matched=matched_client(tasks,caller)
        caller.rejoin_failure=(now,*matched) if matched else None
    elif text=="Opening Roblox" and level in ("","INFO"):
        caller.rebind_at=None
        caller.rejoin_ticket=None
        failed=getattr(caller,"rejoin_failure",None)
        caller.rejoin_failure=None
        if level=="INFO" and failed and 0<=now-failed[0]<=FAILURE_WINDOW:
            matched=matched_client(tasks,caller)
            if matched and matched[0]==failed[1] and matched[1] is failed[2]:
                queue_retry_close(tasks,caller,matched,now)
    elif level=="INFO" and text=="Game Loaded":
        caller.rebind_at=None
        caller.rejoin_failure=None
        caller.rejoin_ticket=None


def authorized(dash,key,row,old,caller):
    live=read_rows(ROOT)
    current=live.get(key,{})
    return (os.getenv("RI_CLIENT")==key and approved(current)
            and (current["hash"],current["commit"])==(row["hash"],row["commit"])
            and dash.tasks.running.get(key) is old and current_caller(dash.tasks,live,caller))


def running_cordial(pid,old,commit):
    try:
        path=os.readlink(f"/proc/{pid}/exe")
        if path in EXECUTABLES and verified(pid,old,CORDIAL_APP,commit):
            return path
    except (OSError,ValueError,KeyError,RuntimeError,TypeError):
        pass
    return None


def terminate_client(dash,key,row,old,caller,allowed):
    """Send TERM only to pinned Cordial executables under this launch, via pidfds."""
    if not hasattr(os,"pidfd_open") or not hasattr(signal,"pidfd_send_signal"):
        return False
    if getattr(old,"prism_identity",None)!=(row["hash"],row["commit"]):
        return False
    fds={}
    try:
        with os.scandir("/proc") as entries:
            for count,entry in enumerate(entries):
                if count>=4096:
                    return False
                if not entry.name.isascii() or not entry.name.isdecimal():
                    continue
                pid=int(entry.name)
                name=running_cordial(pid,old,row["commit"])
                if name is None:
                    continue
                if name in fds:
                    return False
                try:
                    fd=os.pidfd_open(pid)
                except ProcessLookupError:
                    continue
                fds[name]=(fd,pid)
        if not fds or not allowed() or not authorized(dash,key,row,old,caller):
            return False
        if any(running_cordial(pid,old,row["commit"])!=name for name,(_,pid) in fds.items()):
            return False
        # The shell alone may own the app lifecycle. Signal the runtime too
        # when independently verified, never a process group or Flatpak globally.
        for fd,_ in fds.values():
            try:signal.pidfd_send_signal(fd,signal.SIGTERM)
            except ProcessLookupError:pass
        return True
    finally:
        for fd,_ in fds.values():os.close(fd)


def wait_until_stopped(old,seconds):
    deadline=time.monotonic()+seconds
    while old.poll() is None and time.monotonic()<deadline:
        time.sleep(.1)
    return old.poll() is not None


def stop_client(dash,key,row,old,caller,allowed,allow_signal):
    if old is None or old.poll() is not None:
        return True
    if not allowed() or not authorized(dash,key,row,old,caller):
        return False
    with dash.b.locked():
        groups,owners=dash.discover(dash.catalogue())
        target=dash.verified(key,groups,owners,CORDIAL_APP)
        sent=(target and verified(target[1],old,CORDIAL_APP,row["commit"])
              and dash.request_window("close",key,groups,owners))
    if sent and wait_until_stopped(old,2 if allow_signal else 8):
        return True
    if not allow_signal:
        return False
    if old.poll() is not None:
        return True
    return (terminate_client(dash,key,row,old,caller,allowed)
            and wait_until_stopped(old,6))


def rejoin_close(dash,key,row,caller,ticket):
    with dash.tasks.client_route_lock:
        time_received,old=ticket
        def valid_ticket():
            return (getattr(caller,"rejoin_ticket",None) is ticket
                    and time.monotonic()-time_received<=REJOIN_WINDOW)
        if (not valid_ticket() or getattr(old,"prism_rejoin_handled",False)
                or getattr(old,"prism_identity",None)!=(row["hash"],row["commit"])
                or not authorized(dash,key,row,old,caller)):
            return
        old.prism_rejoin_handled=True
        if not stop_client(dash,key,row,old,caller,valid_ticket,True):
            emit(key,"Prism retry close declined - client or approval changed")
        else:
            emit(key,"Prism retry closed Cordial; waiting for a fresh game request")


def route(dash,key,row,msg,url,caller):
    tasks=dash.tasks
    with tasks.client_route_lock:
        old=tasks.running.get(key)
        allowed=lambda:current_caller(tasks,read_rows(ROOT),caller)
        if not authorized(dash,key,row,old,caller):
            return False
        if msg=="open" and old and old.poll() is None:
            with dash.b.locked():
                groups,owners=dash.discover(dash.catalogue())
                target=dash.verified(key,groups,owners,CORDIAL_APP)
                return bool(target and verified(target[1],old,CORDIAL_APP,row["commit"])
                            and dash.request_window("focus",key,groups,owners))
        if not stop_client(dash,key,row,old,caller,allowed,msg in ("place","private","close")):
            return False
        if msg=="close":
            return True
        if not authorized(dash,key,row,old,caller):
            return False
        tasks.commands.put_nowait((("client",url,caller,old),key))
        return True


def status(dash,key,child,reason):
    # State transitions only. Cap changing failure reasons per runtime.
    last,previous,count=getattr(dash.tasks,"match_log",(None,None,0))
    if last is not child:previous,count=None,0
    if previous==reason:return
    dash.tasks.match_log=(child,reason,count+1)
    if count<12 or reason in ("class applied","class restored"):
        emit(key,"Prism X11 "+reason)

def visible_macro(dash,rows,windows):
    """Require a real approved Revolution window in this private X server."""
    for key,row in rows.items():
        process=dash.tasks.running.get(key)
        if not approved_revolution(row) or process is None or not current_caller(dash.tasks,rows,process):
            continue
        for wid in windows:
            pid=dash.pid(wid)
            try:
                if pid and dash.b.client(wid) and verified(pid,process,REV,row["commit"]):
                    return True
            except (OSError,ValueError,KeyError,RuntimeError):continue
    return False

def game_identity(dash,wid,child,commit):
    pid=dash.pid(wid)
    if not pid or not verified(pid,child,CORDIAL_REF.split("/")[1],commit):return None
    if os.readlink(f"/proc/{pid}/exe")!="/app/bin/cordial-run":return None
    client=dash.b.client(wid)
    if client:return child,wid,pid,client

def match_window(dash):
    """Main display thread only. WM_CLASS is never proof of ownership."""
    import ctypes as c
    from client_menu import autoplay
    from catalog import CORDIAL_COMMIT
    if os.getenv("PRIVATE_BACKEND") not in ("xvfb","kwin","weston","local-weston") or os.getenv("DISPLAY")!=":83":return
    key=os.getenv("RI_CLIENT","")
    child=dash.tasks.running.get(key)
    saved=getattr(dash,"match_saved",None)
    if child is None or child.poll() is not None:
        if saved:dash.match_saved=None
        return
    rows=read_rows(ROOT)
    consent=autoplay(Path("/ri-prefs"),key,"cordial-class") and approved(rows.get(key,{}))
    if not consent and not saved:return
    alias=b"sober\0org.vinegarhq.Sober\0"
    def change(wid,data):
        dash.x.XChangeProperty(dash.d,wid,dash.atom("WM_CLASS"),31,8,0,c.c_char_p(data),len(data))
    with dash.b.locked():
        windows=dash.prop(dash.root,"_NET_CLIENT_LIST")
        eligible=[]
        for wid in windows:
            raw=dash.classes(wid,raw=True) or b""
            if raw!=alias and not (raw.endswith(b"\0") and len(raw.split(b"\0"))==3 and
                    raw.split(b"\0")[1].lower() in (b"cordial",b"io.github.luohoa97.cordial")):
                continue
            try:identity=game_identity(dash,wid,child,CORDIAL_COMMIT)
            except (OSError,ValueError,KeyError,RuntimeError):continue
            if identity and (raw!=alias or saved and identity==saved[:4]):
                eligible.append((identity,raw))
        enabled=consent and len(eligible)==1 and visible_macro(dash,rows,windows)
        if saved:
            retained=next((identity for identity,raw in eligible if identity==saved[:4] and raw==alias),None)
            if retained and enabled:return
            if retained:
                change(saved[1],saved[4])
                status(dash,key,child,"class restored")
            dash.match_saved=None
        if enabled:
            identity,raw=eligible[0]
            if raw!=alias:
                change(identity[1],alias)
                dash.match_saved=(*identity,raw)
                status(dash,key,child,"class applied")
        elif consent:
            status(dash,key,child,"waiting for one verified game and approved Revolution window")
