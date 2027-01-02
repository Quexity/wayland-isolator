"""Bounded, per-session diagnostics. Never follow app paths or read clipboard data."""
from contextlib import contextmanager
from pathlib import Path
import datetime, hashlib, os, re, stat, threading, time
from host_paths import open_directory, system_path

VERSION="2.2.22-experimental"
APP=re.compile(r"app-[a-f0-9]{16}\.log")
LIMIT=65536
ERROR=re.compile(r"(?i)error|fatal|panic|exception|traceback|assert|crash(?! recovery)|abort|denied|refused|failed|failure|unavailable|not found|no such|missing|not ready|not installed|session ended|close your normal|cannot|couldn.t|invalid|timed? out|segfault|segmentation fault|core dumped|killed|signal |sigsegv|sigabrt|sigbus|sigill|sigkill|segmentation violation|incompatible|no default|exit(?:ed)? (?:status |code )?-?[1-9]|sl_result|incomplete_attachment|warning\b")
INFO=re.compile(r"(?i)session start|normal backend|private (?:display|compositor|server|network)|retrying wayland|direct rendering|renderer string|^(?:.{21})?(?:launch |last launch |app |process |session exit)|window .* mapped|starting .* on :83")
SECRET=re.compile(r"(?i)pass(?:word|wd|phrase)|\bpwd\b|cookie|bearer|authorization|credential|secret|token|webhook|session[-_ ]?(?:id|key)|client[-_ ]?secret|(?:mfa|otp|pin|code)\s*[:=]|x-auth|bearer|auth[-_ ]?header|\b(?:access|secret)[-_ ]?key|api[-_ ]?key|private[-_ ]?(?:key|server)|invite|clipboard|paste(?:d)? text|auth(?:entication)?[ _-]?(?:code|key|ticket|data)|callback|ticket|(?:access|join|link)[-_ ]?code|sign[-_ ]?in|login|e-?mail|username|account[-_ ]?id|(?:https?|ftp|file|data):|[a-z][a-z0-9+.-]*://|www\.|\b[a-z0-9.-]+\.(?:com|gg|net|org|io)/|[?&]\w+=|\w+%3a%2f|[\w.+-]+@[\w.-]+|-----BEGIN |^ *[\[{].*?\".*?:")
#%special
PRIVATE=re.compile(r"(?i)roblox(?:-player)?:|roblosecurity|roblox\.com/|placeid|jobid|--join-url|gameinfo|\bprivate [0-9]+ ")
#%generic PRIVATE=re.compile(r"(?!)")
#%end
ANSI=re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\].*?(?:\x07|\x1b\\|$))")
MASK=re.compile(r"""(?ix)
    (?:^|(?<=[\s="'(]))(?:/|~/|[a-z]:\\)\S*
    |(?:\d{1,3}\.){3}\d{1,3}|(?:[\da-f]{0,4}:){4,}[\da-f:]+
    |[a-z\d_.+-]{1,80}\s*=\s*(?:"[^"]*"|'[^']*'|\S+)
    |[a-z0-9+_=-]{25,}|\d{8,}|[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}
""")
def utc(t=None):
    return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if t is not None else datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def scrub(line):
    if len(line)>2048 or "\0" in line:return "[oversize or binary line omitted]"
    line="".join(c for c in ANSI.sub("",line) if c.isprintable()).strip()
    if SECRET.search(line) or PRIVATE.search(line):
        return ("Error " if ERROR.search(line) else "")+"[sensitive line removed]"
    return MASK.sub(lambda m:m[0] if m[0] in {"GL_FRAMEBUFFER_INCOMPLETE_ATTACHMENT","GL_INVALID_FRAMEBUFFER_OPERATION"} else "[hidden]",line)[:360]

def emit(key,line):
    """Send one bounded record down the existing private stderr pipe. Never send argv."""
    ident=hashlib.sha256(key.encode()).hexdigest()[:16]
    value=scrub(line)
    if value:
        try:os.write(2,f"WIAPP {ident} {value}\n".encode())
        except OSError:pass

@contextmanager
def directory(path,private=True):
    with open_directory(system_path(path)) as fd:
        st=os.fstat(fd)
        if private and (st.st_uid!=os.getuid() or st.st_mode&0o022):raise ValueError("Unsafe log directory")
        yield fd

def regular(st):
    return stat.S_ISREG(st.st_mode) and st.st_uid==os.getuid() and st.st_nlink==1

def rotate(fd,name):
    try:
        if regular(os.stat(name,dir_fd=fd,follow_symlinks=False)):
            os.replace(name,name+".1",src_dir_fd=fd,dst_dir_fd=fd)
    except FileNotFoundError:pass

def fresh(fd,name):
    rotate(fd,name)
    return os.fdopen(os.open(name,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600,dir_fd=fd),"wb",buffering=0)

def desktop(path):
    with directory(path) as fd:return fresh(fd,"desktop.log")

class Recorder:
    """Drain the sandbox pipe even on a logging failure. Only the host writes files."""
    def __init__(self,path,backend,size):
        self.path=path
        self.name=str(path/"start-session.log")
        self.mode=f"Session start {VERSION} {backend} {size}"
        self.thread=None
    #%special
    fps_tag=None
    fps_sample=None
    fps_health=re.compile(
        r"^\S{20,40} \[game ([1-9][0-9]{0,7})\] +INFO health: \[cordial\] health: "
        r"[0-9]{1,7} presents in (?:29|30|31|32|33|34|35)s "
        r"\(([0-9]{1,4}\.[0-9])/s\), (?:[0-9]{1,7}|\[hidden\]) total(?:;|$)"
    )
    def track_fps(self,key):
        self.fps_tag=hashlib.sha256(key.encode()).hexdigest()[:16]

    def read_fps(self,tag,line):
        if not self.fps_tag or tag!=self.fps_tag:return
        if line.startswith(("Launch ","Process exit ")) or re.search(
            r"\[game [0-9]+\].{0,80}\b(?:runtime|client|game) (?:started|exited|crashed)\b",line,re.I):
            self.fps_sample=None
            return
        match=self.fps_health.match(line)
        if not match:return
        now=time.monotonic()
        previous=self.fps_sample
        game,rate=match.groups()
        if previous and now-previous[0]<45 and previous[1]!=game:
            rate=None
            game=None
        self.fps_sample=(now,game,rate)

    def fps_text(self):
        if not self.fps_tag:return "Session FPS: unavailable"
        sample=self.fps_sample
        if sample is None:return "Cordial FPS: waiting"
        if time.monotonic()-sample[0]>=45 or sample[2] is None:return "Cordial FPS: unavailable"
        return f"Cordial FPS: {sample[2]} (30s avg)"
    #%end
    def start(self,proc):
        self.thread=threading.Thread(target=self.drain,args=(proc,),daemon=True)
        self.thread.start()
    def close(self):
        if self.thread:self.thread.join(timeout=2)
    def drain(self,proc):
        streams={}
        labels={}
        def save(fd,name,line):
            if line.startswith("Launch "):labels[name]=line
            if name not in streams:
                if len(streams)>=33:return
                streams[name]=fresh(fd,name)
                if name!="start-session.log":
                    streams[name].write((utc()+" "+self.mode+"\n").encode())
            f=streams[name]
            if f.tell()>= (LIMIT if name!="start-session.log" else 4*LIMIT):
                f.close()
                streams[name]=f=fresh(fd,name)
                if name in labels:f.write((utc()+" Last launch · "+labels[name]+"\n").encode())
            f.write((utc()+" "+line+"\n").encode())
        try:
            with directory(self.path) as fd:
                save(fd,"start-session.log",self.mode)
                # Keep only the most recently active application files.
                names=[n for n in os.listdir(fd) if APP.fullmatch(n.removesuffix(".1"))]
                for n in sorted(names,key=lambda n:os.stat(n,dir_fd=fd,follow_symlinks=False).st_mtime,reverse=True)[64:]:
                    if regular(os.stat(n,dir_fd=fd,follow_symlinks=False)):os.unlink(n,dir_fd=fd)
                for data in iter(lambda:proc.stderr.readline(8192),b""):
                    line=data.decode("utf8","replace").rstrip("\r\n")
                    if len(data)==8192 and not data.endswith(b"\n"):
                        while data and not data.endswith(b"\n"):data=proc.stderr.readline(8192)
                        continue
                    tag=re.fullmatch(r"WIAPP ([a-f0-9]{16}) (.*)",line)
                    name="app-"+tag[1]+".log" if tag else "start-session.log"
                    value=scrub(tag[2] if tag else line)
                    #%special
                    if tag:self.read_fps(tag[1],value)
                    #%end
                    if value:
                        try:save(fd,name,value)
                        except OSError:continue
                save(fd,"start-session.log",f"Session exit {proc.wait()}")
        except (OSError,ValueError):
            while proc.stderr.read(8192):pass
        finally:
            #%special
            self.fps_sample=None
            #%end
            for f in streams.values():f.close()
            proc.stderr.close()

def read_tail(fd,name):
    try:
        st=os.stat(name,dir_fd=fd,follow_symlinks=False)
        if not regular(st) or not st.st_size:return None
        with os.fdopen(os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd),"rb") as f:
            check=os.fstat(f.fileno())
            if not regular(check) or not os.path.samestat(st,check):return None
            offset=max(0,check.st_size-LIMIT)
            f.seek(offset)
            buf=f.read(LIMIT)
        if offset:buf=buf.partition(b"\n")[2]
        if b"\0" in buf:return None
        rows=buf.decode("utf8","replace").splitlines()[-850:]
        return check.st_mtime,rows
    except OSError:return None

def excerpt(rows):
    hits=[i for i,s in enumerate(rows) if len(s)<=2048 and ERROR.search(s)]
    severe=[i for i in hits if not re.search("(?i)warning",rows[i])]
    selected={j for i in hits[-2:]+severe[-3:] for j in range(max(0,i-3),min(i+4,len(rows)))}
    critical=[i for i in hits if re.search(r"(?i)fatal|sigsegv|sigabrt|segmentation|panic|gtk:error|sl_result|core dumped",rows[i])]
    for i in critical[-2:]:selected.update(range(max(0,i-3),min(i+4,len(rows))))
    info=[i for i,s in enumerate(rows) if len(s)<=2048 and INFO.search(s)]
    selected.update(info[:3]+info[-5:])
    #%special
    route=[i for i,s in enumerate(rows) if re.match(r"^.{20} Prism (?:route |X11 )",s)]
    selected.update(route[-8:])
    info.extend(route)
    #%end
    if not hits and not info:return False,[]
    result=[]
    for i in sorted(selected):
        line=scrub(rows[i])
        if line:result.append(line)
    return bool(hits),result

def report(path,backend,size,running):
    header=f"Prism Isolator {VERSION} · {utc()}\nSelected {backend} {size} · "+("running" if running else "stopped")+"\nFiltered local excerpts · Review before sharing. Times in UTC."
    blocks=[]
    try:
        with directory(path) as fd:
            apps={n.removesuffix(".1") for n in os.listdir(fd) if APP.fullmatch(n.removesuffix(".1"))}
            names=["start-session.log","desktop.log"]+sorted(apps)
            for name in names[:66]:
                for suffix in ("",".1"):
                    data=read_tail(fd,name+suffix)
                    if not data:continue
                    stamp,rows=data
                    hit,lines=excerpt(rows)
                    if not lines:continue
                    label={"start-session.log":"Session","desktop.log":"Launcher"}.get(name,"App "+name[4:10])
                    if suffix:label+=" · previous log"
                    text="\n".join(lines)
                    if len(text)>4700:text=text[:2500]+"\n…\n"+text[-2100:]
                    blocks.append((hit,stamp,f"{label} · {utc(stamp)}\n{text}"))
    except (ValueError,OSError):pass
    if not any(hit for hit,_,_ in blocks):header+="\nNo recent error found in readable logs."
    result=header
    for _,_,section in sorted(blocks,reverse=True):
        if len((result+section).encode())>24000:
            result+="\n[additional excerpts omitted]"
            break
        result+="\n\n"+section
    return result
