"""The private process reads IDs only. It never accepts a shell command from the viewer."""
import os, re, sys, time, threading, subprocess as sp, queue
from pathlib import Path
from diagnostics import emit
#%special
from catalog import deployment, read_rows, digest, tree_hash, require, clean, box, REV, CORDIAL_REF, approved_revolution, approved
#%generic from catalog import deployment, read_rows, digest, tree_hash, require, clean, box
#%end
ROOT=Path("/catalog")
#%special
def cordial_storage():
    # Flatpak --sandbox omits both app storage and XDG paths. HOME here is
    # the session's profile bind. Grant only this verified client's four dirs.
    import stat
    require(os.environ.get("LAB_PRIVATE")=="1" and os.environ.get("DISPLAY")==":83"
            and os.readlink("/proc/self/ns/net")!=os.environ["OUTER_NETWORK"],"Private session unavailable")
    home=Path.home()
    base=home/".var"/"app"/CORDIAL_REF.split("/")[1]
    def ensure(path):
        path.mkdir(mode=0o700,exist_ok=True)
        s=path.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==os.getuid() and (s.st_mode & 0o022)==0,
                "Unsafe private client storage")
    for parent in (home/".var",base.parent,base):ensure(parent)
    flags=[]
    for name in ("data","config","cache","state"):
        path=base/name
        ensure(path)
        flags.extend(["--filesystem=~/"+str(path.relative_to(home)),f"--env=XDG_{name.upper()}_HOME={path}"])
    return flags

def empty_cordial_store(home):
    """Only bootstrap a demonstrably empty store. Cordial checks existing builds."""
    base=home/".var/app"/CORDIAL_REF.split("/")[1]
    for relative in ("data/cordial/builds","cache/cordial/builds","cache/cordial/build"):
        path=base
        for part in relative.split("/"):
            path=path/part
            if path.is_symlink():return False
        try:
            if any(path.iterdir()):return False
        except FileNotFoundError:pass
        except OSError:return False
    return True

def cordial_fps(prefs,normal=False):
    if normal:return 40
    try:
        with (prefs/"cordial-fps").open("rb") as src:raw=src.read(4)
    except OSError:return None
    if re.fullmatch(rb"[1-9][0-9]{1,2}",raw) and 10<=int(raw)<=240:return int(raw)
    return None

def cordial_override(home,runtime,cap):
    """Copy only the default Cordial profile's flags into the private runtime."""
    import json,stat,tempfile
    from diagnostics import directory
    profile=home/".var/app"/CORDIAL_REF.split("/")[1]/"data/cordial/profiles/default"
    flags={}
    try:
        with directory(profile) as fd:
            with os.fdopen(os.open("flags.json",os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd),"rb") as src:
                info=os.fstat(src.fileno())
                require(stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_nlink==1,"Unsafe flags file")
                raw=src.read(262145)
                require(len(raw)<=262144,"Flags file is too large")
                if raw.strip():flags=json.loads(raw)
    except FileNotFoundError:pass
    require(isinstance(flags,dict) and all(type(v) in (str,bool,int,float) for v in flags.values()),
            "Unsupported flags file")
    flags["DFIntTaskSchedulerTargetFps"]=str(cap)
    data=json.dumps(flags,allow_nan=False)
    with tempfile.NamedTemporaryFile(mode="w",dir=runtime,prefix="prism-cordial-",suffix=".json",delete=False) as dest:
        path=Path(dest.name)
        try:dest.write(data)
        except BaseException:
            path.unlink(missing_ok=True)
            raise
    return path

def place_args(place,key,prefs):
    from client_menu import autoplay
    from client_gate import launch,destination
    msg=launch([place])
    require(msg and destination(msg)==place,"Invalid client request")
    if msg.startswith("private "):
        require(autoplay(prefs,key,"cordial-private"),"Private links disabled")
        return ["--play","--fullscreen",place]
    # Cordial ADR-058. A bare URI only queues a link in the launcher.
    return ["--play","--fullscreen","--place-id",msg[6:]] if autoplay(prefs,key) else [place]
#%end

def private_command(key,row):
    item=deployment(ROOT,key,row)
    raw=item/"payload"
    kind=row["kind"]
    #%special
    if key=="sober":
        require(os.getenv("SOBER_SCOPE") in ("--system","--user") and not (ROOT/"sober-disabled").exists(),"Sober unavailable in this session")
        return ["bash","/lab/launch","game"],os.environ.copy()
    #%end
    if kind=="folder": require(tree_hash(item/"project")==row["hash"],"Folder changed since import")
    else: require(digest(raw)==row["hash"],"File changed since import")
    if kind=="flatpak":
        ref=row["ref"]
        env=dict(os.environ,FLATPAK_USER_DIR=str(item/"store"))
        out=sp.run(["flatpak","info","--user","--show-commit",ref],env=env,text=True,capture_output=True,timeout=10)
        require(out.returncode==0 and out.stdout.strip()==row["commit"],"Private Flatpak store or runtime unavailable")
        #%special
        from catalog import approved,pinned_cordial
        storage=cordial_storage() if pinned_cordial(row) else []
        if ref==CORDIAL_REF and row.get("private_network") is True:
            require(approved(row),"Reimport an approved Cordial bundle")
            return ["flatpak","run","--user","--sandbox","--no-documents-portal","--no-a11y-bus","--no-session-bus",
                "--nosocket=wayland","--nosocket=fallback-x11","--socket=x11","--share=ipc","--share=network",
                "--nodevice=all","--device=dri","--env=GDK_BACKEND=x11","--env=XDG_SESSION_TYPE=x11",
                "--unset-env=WAYLAND_DISPLAY",*storage,ref],env
        if approved_revolution(row):
            (Path(os.environ["XDG_RUNTIME_DIR"])/"wi-chooser-ready").touch()
            return ["bash","/lab/launch","macro"],env
        #%end
        return ["flatpak","run","--user","--sandbox","--no-documents-portal","--no-a11y-bus","--no-session-bus",
                "--socket=x11","--share=ipc","--unshare=network","--nosocket=wayland","--nodevice=all",
                #%special
                *storage,
                #%end
                "--env=GDK_BACKEND=x11","--env=QT_QPA_PLATFORM=xcb","--env=XDG_SESSION_TYPE=x11","--unset-env=WAYLAND_DISPLAY",ref],env
    require(kind in ("appimage","deb","py","folder"),"Unknown type")
    home=Path("/ri-data")/key
    home.mkdir(mode=0o700,exist_ok=True)
    require(not home.is_symlink() and home.is_dir(),"Invalid private app data")
    sock="/tmp/.X11-unix/X83"
    cmd=box()+["--bind",str(home),"/home/private","--ro-bind",sock,sock,"--ro-bind",os.environ["XAUTHORITY"],"/private-auth",
        "--setenv","XAUTHORITY","/private-auth","--setenv","DISPLAY",":83","--setenv","GDK_BACKEND","x11",
        "--setenv","QT_QPA_PLATFORM","xcb","--setenv","XDG_SESSION_TYPE","x11",
        "--setenv","DBUS_SESSION_BUS_ADDRESS","unix:path=/run/no-bus",
        "--setenv","DBUS_SYSTEM_BUS_ADDRESS","unix:path=/run/no-system",
        "--ro-bind","/lab/execute.py","/.private-runner"]
    if kind=="folder": cmd+=["--ro-bind",str(item/"project"),"/project"]
    else: cmd+=["--ro-bind",str(raw),"/payload"]
    return cmd+["python3","-I","-B","/.private-runner",kind,row["entry"],str(row.get("offset",0)),*row.get("args",[])],os.environ.copy()

def windows():
    s=sp.check_output(["xprop","-root","_NET_CLIENT_LIST"],text=True,timeout=3)
    return {int(w,16) for w in re.findall("0x[0-9a-fA-F]+",s) if int(w,16)}
class Tasks:
    def __init__(self):
        self.commands=queue.Queue(maxsize=32)
        self.running={};self.ids={};self.classes={};self.message="Private display ready"
        #%special
        # Only private dispatch helpers can open this endpoint. Neither Flatpak gets it.
        try:
            fifo=Path(os.environ["XDG_RUNTIME_DIR"])/"wi-dispatch-output"
            os.mkfifo(fifo,0o600)
            stream=os.fdopen(os.open(fifo,os.O_RDWR|os.O_NOFOLLOW),"rb")
            threading.Thread(target=self.dispatched,args=(stream,),daemon=True).start()
        except OSError:self.report("Private dispatch diagnostics unavailable")
        #%end
        #%special
        self.client_route_lock=threading.RLock()
        self.setup=""
        self.quick_login=False
        #%end
        for key,row in read_rows(ROOT).items():
            #%special
            if key=="sober" and os.getenv("SOBER_SCOPE")=="disabled":continue
            if row.get("ref")==CORDIAL_REF:
                if os.getenv("RI_CLIENT")!=key:continue
                if os.getenv("RI_NORMAL_AUTOMATION")=="1" and approved(row) and empty_cordial_store(Path.home()):
                    self.setup="Contacting the download source"
                    self.request("prepare-cordial",key)
                    continue
            #%end
            #%special
            if row["auto"] and approved_revolution(row):
                from startup import PREFS,read
                if read(PREFS) is not None:
                    self.request("startup-auto",key)
                    continue
            #%end
            if row["auto"]: self.request("open",key)
        threading.Thread(target=self.loop,daemon=True).start()
    def report(self,text):
        self.message=clean(text)[:100]
        print(self.message,file=sys.stderr,flush=True)
    def request(self,action,key):
        try: self.commands.put_nowait((action,key))
        except queue.Full: self.report("Pending requests full")
    def loop(self):
        while True:
            action,key=self.commands.get()
            try:
                rows=read_rows(ROOT)
                if key not in rows: continue
                row=rows[key]
                #%special
                if key==os.getenv("RI_CLIENT") and self.setup.startswith("Failed") and action!="prepare-cordial":continue
                #%end
                if action=="focus": self.focus(key)
                elif action=="open": self.open(key,row)
                #%special
                elif action in ("startup-open","startup-auto"):
                    from startup import PREFS,ABORT,read
                    number=read(PREFS)
                    if not approved_revolution(row):continue
                    if number is None or (PREFS/ABORT).exists():
                        if action=="startup-auto":self.open(key,row)
                        continue
                    prior=self.running.get(key)
                    if prior and prior.poll() is None:continue
                    self.open(key,row)
                    self.startup_child=self.running.get(key)
                elif action=="prepare-cordial":
                    self.prepare_cordial(key,row)
                elif isinstance(action,tuple) and action[0]=="client-rejoin-close":
                    from client_port import rejoin_close
                    dash=getattr(self,"client_dashboard",None)
                    if dash is not None:rejoin_close(dash,key,row,*action[1:])
                elif isinstance(action,tuple) and action[0]=="client":
                    from catalog import approved
                    from client_port import current_caller
                    if approved(row) and key==os.getenv("RI_CLIENT") and current_caller(self,rows,action[2]):
                        if self.running.get(key) is action[3]:
                            self.open(key,row,action[1],action[2])
                        else:emit(key,"Prism route declined - client changed before launch")
                    else:emit(key,"Prism route declined - approval or caller changed")
                #%end
            except Exception as e:
                #%special
                if isinstance(action,tuple):
                    emit(key,"Prism route failed - client launch")
                    self.report("Client launch failed. Check approval, Play settings and client readiness.")
                    continue
                #%end
                emit(key,"Launch request failed: "+str(e))
                self.report("Cannot complete app request. "+str(e))
            finally:
                # Do not retain a completed launch request while waiting for the next one.
                action=None
    def focus(self,key):
        current=self.ids.get(key,set()) & windows()
        if key in self.classes:
            out=sp.run(["xdotool","search","--class",self.classes[key]],capture_output=True,text=True,timeout=2)
            candidates={int(v) for v in out.stdout.split() if v.isdecimal()} & windows()
            if candidates: current=candidates
        if not current:
            self.report("No window tracked. Enable Control session and click the private window.")
            return
        wid=max(current)
        sp.run(["xdotool","windowactivate",str(wid)],timeout=3,check=True,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
        for _ in range(20):
            if sp.check_output(["xdotool","getactivewindow"],text=True,timeout=2).strip()==str(wid): break
            time.sleep(.05)
        else: raise RuntimeError("Private window did not gain focus")
        self.report("Focused private window "+str(wid))
    #%special
    def update_build(self,cmd,env):
        with sp.Popen([*cmd,"--update-roblox"],env=env,stdin=sp.DEVNULL,
                      stdout=sp.PIPE,stderr=sp.DEVNULL) as updater:
            def phases():
                for line in self.lines(updater.stdout):
                    if line.startswith("downloading "):self.setup="Downloading Roblox"
                    elif line.startswith("checking "):self.setup="Verifying Roblox"
            reader=threading.Thread(target=phases,daemon=True)
            reader.start()
            try:return updater.wait(timeout=300)
            finally:
                if updater.poll() is None:updater.kill()
                updater.wait()
                reader.join(timeout=2)

    def prepare_cordial(self,key,row):
        if not approved(row) or key!=os.getenv("RI_CLIENT") or os.getenv("RI_NORMAL_AUTOMATION")!="1":
            self.setup="Failed · Cordial approval required"
            return
        running=self.running.get(key)
        if running and running.poll() is None:
            self.setup=""
            return
        self.setup="Contacting the download source"
        downloaded=False
        try:
            if empty_cordial_store(Path.home()):
                cmd,env=private_command(key,row)
                emit(key,"Launch Cordial first-run Roblox setup")
                if self.update_build(cmd,env)!=0:
                    raise ValueError("Updater failed")
                downloaded=True
            current=read_rows(ROOT).get(key,{})
            require(approved(current),"Cordial approval changed")
            self.setup="Opening Cordial"
            self.open(key,current)
        except Exception:
            self.setup="Failed · Stop and start this session to retry"
            self.report("Cordial setup failed. Stop and start this session to retry.")
        else:
            child=self.running.get(key)
            if downloaded and child and child.poll() is None and self.ids.get(key):
                self.quick_login=True
            self.setup=""
    def dispatched(self,stream):
        for line in self.lines(stream):emit("sober",line)
    #%end
    @staticmethod
    def lines(stream):
        for chunk in iter(lambda:stream.readline(8192),b""):
            if len(chunk)==8192 and not chunk.endswith(b"\n"):
                while chunk and not chunk.endswith(b"\n"):chunk=stream.readline(8192)
                yield "[oversize line omitted]"
            else:yield chunk.decode(errors="replace")
    def watch(self,key,p,row):
        try:self.watch_output(key,p,row)
        finally:
            file=getattr(p,"launch_overlay",None)
            if file:file.unlink(missing_ok=True)
    def watch_output(self,key,p,row):
        name=row["name"]
        reason=""
        for line in self.lines(p.stdout):
            #%special
            if approved_revolution(row):
                from startup import observe
                observe(p,line)
                from client_port import observe_rejoin
                try:observe_rejoin(self,p,line)
                except (OSError,ValueError,RuntimeError,KeyError):
                    emit(key,"Prism retry close not available")
            #%end
            emit(key,line)
            m=re.search(r"ModuleNotFoundError: No module named '([a-zA-Z0-9_.-]+)'",line)
            lib=re.search(r"loading shared libraries: ([a-zA-Z0-9_.+-]+)",line)
            if m: reason="Missing Python module "+m[1]
            elif lib: reason="Missing library "+lib[1]
            elif "No such file or directory" in line and not reason: reason="Missing file, interpreter or runtime"
            elif "Backend check failed" in line: reason="Private input or capture diagnostic failed"
            elif "Gtk:ERROR" in line: reason="GTK needs unavailable services or resources"
            elif "error:" in line and not reason: reason="Check runtime and package dependencies"
        status=p.wait()
        #%special
        from catalog import pinned_cordial
        if status==3 and pinned_cordial(row):
            reason="Profile already in use. Close the other instance using that profile and retry."
            emit(key,reason)
        #%end
        emit(key,f"Process exit {status} · {name}")
        if status!=0 and self.running.get(key)==p:
            self.report(name+" exited. "+(reason or "Check dependencies or package layout."))
    def open(self,key,row,place="",caller=None):
        if self.running.get(key) and self.running[key].poll() is None:
            self.focus(key);return
        #%special
        if key=="sober": self.classes[key]="[Ss]ober"
        elif row.get("ref","").startswith("app/"+REV+"/"): self.classes[key]="[Rr]evolution"
        #%end
        before=windows()
        self.report("Starting "+row["name"]+" on :83")
        emit(key,"Launch "+row["name"]+" · "+row["kind"]+" · "+row["version"])
        cmd,env=private_command(key,row)
        #%special
        if place:
            from catalog import approved
            require(approved(row) and os.getenv("RI_CLIENT")==key,"Invalid client request")
            cmd.insert(-1,"--command=cordial-shell")
            cmd.extend(place_args(place,key,Path("/ri-prefs")))
        #%end
        overlay=None
        #%special
        from catalog import approved
        if approved(row) and key==os.getenv("RI_CLIENT"):
            cap=cordial_fps(Path("/ri-prefs"),os.getenv("RI_NORMAL")=="1")
            if cap is not None:
                try:
                    overlay=cordial_override(Path.home(),Path(os.environ["XDG_RUNTIME_DIR"]),cap)
                except (OSError,ValueError,RecursionError):
                    raise ValueError("Could not prepare Cordial FPS flags. Check Flags settings or choose Automatic in Dev.") from None
                cmd[cmd.index(row["ref"]):cmd.index(row["ref"])]=[
                    "--filesystem=xdg-run/"+overlay.name+":ro","--env=CORDIAL_FLAGS="+str(overlay)]
        #%end
        try:
            child=sp.Popen(cmd,env=env,stdin=sp.DEVNULL,stdout=sp.PIPE,stderr=sp.STDOUT)
        except BaseException:
            if overlay:overlay.unlink(missing_ok=True)
            raise
        if overlay:child.launch_overlay=overlay
        self.running[key]=child
        #%special
        if approved_revolution(row) or approved(row):child.prism_identity=(row["hash"],row["commit"])
        #%end
        threading.Thread(target=self.watch,args=(key,child,row),daemon=True).start()
        until=time.monotonic()+(40 if key in self.classes else 15)
        while time.monotonic()<until:
            new=windows()-before
            if new:
                time.sleep(.35)
                new=windows()-before
                if new:
                    self.ids[key]=new
                    self.report(row["name"]+" window "+str(max(new))+" mapped on :83")
                    return
            if child.poll() is not None:
                if not child.returncode: self.report(row["name"]+" exited without a tracked window")
                return
            time.sleep(.15)
        self.report("No visible window yet for "+row["name"])
    def route_key(self,key,number,previous,fn,dashboard):
        """Activate one tracked private window, send a real XTEST tap, restore focus."""
        rows=read_rows(ROOT)
        child=self.running.get(key)
        if key not in rows or child is None or child.poll() is not None:
            self.report("Open the selected shortcut app first")
            return
        allowed=self.ids.get(key,set()) & windows()
        if key in self.classes:
            result=sp.run(["xdotool","search","--onlyvisible","--class",self.classes[key]],
                          timeout=2,text=True,capture_output=True)
            matching=windows() & {int(v) for v in result.stdout.split() if v.isdecimal()}
            allowed &= matching
            #%special
            # Revolution opens a modal dialog alongside its main window.
            # Only consider visible windows on its original X11 connection.
            from private_clip import Bridge
            bridge=Bridge(fn)
            if key in self.classes and self.classes[key]=="[Rr]evolution" and allowed and bridge.enabled:
                clients={bridge.client(w) for w in allowed}
                if len(clients)==1 and None not in clients:
                    allowed={w for w in matching if bridge.client(w) in clients}
            #%end
            if len(allowed)>1 and previous not in allowed:
                modalities={}
                for w in allowed:
                    info=sp.check_output(["xprop","-id",str(w),"_NET_WM_STATE","_NET_WM_WINDOW_TYPE"],timeout=1)
                    modalities[w]="modal" if b"_NET_WM_STATE_MODAL" in info else ("main" if b"_NET_WM_WINDOW_TYPE_NORMAL" in info else "other")
                allowed={w for w,k in modalities.items() if k==("modal" if "modal" in modalities.values() else "main")}
        #%special
        revolution=approved_revolution(rows[key])
        if revolution:
            from client_port import current_caller, verified

            def verify_window(wid):
                try:
                    live=read_rows(ROOT)
                    return (self.running.get(key) is child and approved_revolution(live.get(key,{}))
                            and current_caller(self,live,child)
                            and bool(dashboard.b.client(wid))
                            and verified(dashboard.pid(wid),child,REV,live[key]["commit"]))
                except (OSError,KeyError,ValueError,RuntimeError,TypeError):
                    return False

            allowed={wid for wid in allowed if verify_window(wid)}
        #%end
        if not allowed or (len(allowed)>1 and previous not in allowed):
            self.report("No unique shortcut window. Focus the app manually.")
            return
        target=previous if previous in allowed else next(iter(allowed))
        if not previous or fn.target()!=previous or not 1<=number<=12 or fn.held: return
        def activate(w):
            sp.run(["xdotool","windowactivate",str(w)],capture_output=True,timeout=1,check=True)
            for _ in range(35):
                if fn.target()==w: return True
                time.sleep(.012)
            return False
        try:
            if previous!=target:
                if not activate(target): return
                time.sleep(.08)
            if fn.target()!=target: return
            #%special
            if revolution and not verify_window(target):
                self.report("Revolution ownership changed. Shortcut not sent.")
                return
            #%end
            delivered=fn.handle(number,"tap",target)
            #%special
            if revolution:
                if delivered:emit(key,f"Private Revolution F{number} press and release sent once.")
                else:self.report("Revolution focus or key state changed. Shortcut not sent.")
            #%end
            fn.x.XSync(fn.d,0)
            time.sleep(.05)
        finally:
            if previous!=target and fn.target()==target and previous in windows():
                if not activate(previous): self.report("Restore private focus manually")
