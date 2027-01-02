"""Generate an ephemeral NSS files entry for a private login, never a host account."""
from pathlib import Path
import hashlib, os, re, sys

PASSWD=Path("/etc/passwd")
GROUP=Path("/etc/group")

def username(key):
    if key=="default":
        return "prism-session"
    if not re.fullmatch("[a-f0-9]{32}",key):
        raise ValueError("Invalid additional session")
    return "ri-"+hashlib.sha256(("private-user-v1/"+key).encode()).hexdigest()[:10]

def prepare(key,dest,groups):
    alias=username(key)
    uid,gid=os.getuid(),os.getgid()
    home=os.environ["HOME"]
    if not uid or home not in ("/home/prism-session","/var/home/prism-session"):
        raise ValueError("Invalid private home or user")
    # Keep system account lookups intact. Only replace this numeric user.
    lines=[]
    host_names=set()
    for line in PASSWD.read_bytes().splitlines():
        if not line: continue
        fields=line.split(b":")
        if len(fields)>=3 and fields[2]==str(uid).encode():
            host_names.add(fields[0])
            continue
        if fields[0]==alias.encode(): raise ValueError("Private user name conflict")
        lines.append(line)
    group_lines=[]
    for line in GROUP.read_bytes().splitlines():
        fields=line.split(b":")
        if len(fields)==4:
            if fields[0] in host_names and fields[2]==str(gid).encode():
                fields[0]=alias.encode()
            fields[3]=b",".join(name for name in fields[3].split(b",") if name not in host_names)
            line=b":".join(fields)
        group_lines.append(line)
    with Path(groups).open("xb") as f:
        f.write(b"\n".join([*group_lines,b""]))
    entry=os.fsencode(f"{alias}:x:{uid}:{gid}:{alias}:{home}:/bin/sh")
    with Path(dest).open("xb") as f:
        f.write(b"\n".join([entry,*lines,b""]))
    return alias

if __name__=="__main__":
    print(prepare(*sys.argv[1:]))
