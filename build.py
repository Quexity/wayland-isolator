#!/usr/bin/env python3
"""Build deterministic, self-contained installers from a shared source tree."""
import base64,hashlib,io,os,re,sys,zipfile,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NAME="Prism-Isolator-2.2.22-experimental"
SPECIAL={"app/dependencies.py","app/discord_support.py"}|{"app/src/"+s for s in (
 "preset_portal.py","presets.py","backend","launch","options","revolution_return.py","revolution_theme.py","router","settings-test","signin_browser.py",
 "signin_requests.py","client_gate.py","client_menu.py","client_port.py","startup.py","discord_control.py","quick_login.py")}
def read(name):
    p=ROOT/name
    assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT)
    data=p.read_text()
    if ("BEGIN PRIVATE"+" KEY") in data: raise ValueError("Private data in source")
    return data

def render(name,text,specific):
    if specific and name=="README.md": text=read("MANUAL.md")
    if name=='app/src/quick-login-reference.b64':return text.encode()
    if name=='icon.svg':return (ROOT/name).read_bytes()
    # Special-only blocks remain valid executable source. Generic alternatives
    # are commented lines to avoid shipping inactive integrations at runtime.
    inside=False
    out=[]
    for line in text.splitlines():
        stripped=line.lstrip()
        if stripped=="#%special":
            assert not inside
            inside=True
        elif stripped=="#%end":
            assert inside
            inside=False
        elif stripped.startswith("#%generic "):
            assert inside
            if not specific: out.append(line.replace("#%generic ","",1))
        elif specific or not inside: out.append(line)
    assert not inside
    text="\n".join(out)+"\n"
    if specific and name!="app/src/ui-test":
        text=text.replace("Prism Isolator","Prism Isolator (Revolution edition)")
        if name in ("app/installer_ui.py","app/dependencies.py"):
            text=text.replace('TITLE+" · "+EDITION','TITLE')
    if not specific:
        if name=="README.md": text=read("Generic.md")
        if name=="app/Isolation.md": text=read("Generic-isolation.md")
        if name=="app/src/xdg-open": text="#!/bin/sh\nexit 1\n"
        if name=="app/src/sidebar.py":
            text=text.replace("sober|","").replace('"sober":"applications-games",',"")
        if name=="menu.desktop.in":
            text=text.replace(" with Revolution integration","").replace("Roblox;","Sessions;").replace("Categories=Game;","Categories=Utility;")
        if name=="install.py":
            text=text.replace('state=project if (project/"isolate").is_file() else home/', 'state=home/')
        for old,new in (("revolution-isolated","wayland-isolator"),("RevolutionIsolated","WaylandIsolator"),
                        ("revolution-","wayland-isolator-"),(".revolution-runtime",".wayland-isolator-runtime")):
            text=text.replace(old,new)
        for i,line in enumerate(text.splitlines(),1):
            if re.search(r"cordial|sober|revo|vinegarhq|roblox|flathub|patreon|discord|macro|bee swarm|gameplay|\bgame\b",line,re.I):
                raise ValueError(f"Edition leak {name}:{i} {line[:96]}")
    if name.endswith(".py") or name=="app/desktop":compile(text,name,"exec")
    if text.startswith(("#!/bin/bash","#!/bin/sh")):subprocess.run(["bash","-n"],input=text,text=True,check=True)
    return text.encode()

def pack(mapping):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for path,data in sorted(mapping.items()):
            z.writestr(zipfile.ZipInfo(path),data,compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()

def script(payload):
    header="""#!/usr/bin/env bash
# Prism Isolator 2.2.22-experimental • self-contained user installer
set -euo pipefail
umask 077
if (( EUID == 0 )); then echo 'Run as your desktop user, without sudo.' >&2; exit 1; fi
if [[ $# == 1 && $1 == --nixos-module ]]; then
  cat <<'PRISM_NIX'
"""+read("prism.nix")+"""PRISM_NIX
  exit 0
fi
if [[ ! -f /usr/share/prism-fhs && ( -f /etc/NIXOS || -f /run/current-system/nixos-version ) ]]; then
  wrapper=/run/current-system/sw/bin/prism-env
  if [[ -x $wrapper && -z ${PRISM_REENTER:-} ]]; then
    export PRISM_REENTER=1
    exec "$wrapper" bash "$0" "$@"
  fi
  echo 'NixOS requires prism-env. Print and review this installer’s --nixos-module, import it into your pinned system configuration and activate it manually. Retry --check.' >&2
  exit 1
fi
work=$(mktemp -d)
trap 'rm -f -- "$work/setup.pyz"; rmdir -- "$work"' EXIT
base64 --decode >"$work/setup.pyz" <<'WI_PAYLOAD'
"""
    return (header+base64.encodebytes(payload).decode()+"WI_PAYLOAD\n"+
            "actual=$(sha256sum <\"$work/setup.pyz\")\n"+
            "[[ $actual == '"+hashlib.sha256(payload).hexdigest()+"  -' ]] || { echo 'Installer payload mismatch' >&2; exit 1; }\n"+
            'python3 -I -B "$work/setup.pyz" "$@"\n').encode()

def main():
    dest=Path(sys.argv[1] if len(sys.argv)>1 else "dist")
    dest.mkdir(exist_ok=True,parents=True)
    names=read("payload.txt").splitlines()
    src={n:read(n) for n in names}
    assert len(names)==len(src)==73 and SPECIAL<=set(names)
    if len(sys.argv)>2:
        raise SystemExit("Usage: python3 build.py OUTPUT")
    assert "MULTI_SESSION=True" in src["app/src/sessions.py"]
    icon=(ROOT/"icon.png").read_bytes()
    output={}
    wheel_root=ROOT/"vendor/discord"
    import json
    wheel_pins=json.loads((wheel_root/"wheels.json").read_text())
    wheels={"vendor/discord/wheels.json":(wheel_root/"wheels.json").read_bytes()}
    for filename, pin in wheel_pins.items():
        assert Path(filename).name==filename
        blob=(wheel_root/filename).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==pin["sha256"]
        wheels["vendor/discord/"+filename]=blob
    for specific in (False,True):
        files={n:render(n,t,specific) for n,t in src.items() if specific or n not in SPECIAL}
        files["app/icon.png"]=icon
        if specific: files.update(wheels)
        payload=pack(files)
        path=NAME+("-Revolution" if specific else "")+".sh"
        output[path]=script(payload).replace(b"# Prism Isolator ",b"# Prism Isolator (Revolution edition) ",1) if specific else script(payload)
        subprocess.run(["bash","-n"],input=output[path],check=True)
    extra=["test_clients.py","test_stable.py","test_installer.py","test_start.py","test_diagnostics.py","build.py","payload.txt","Generic.md","Generic-isolation.md","BUILD.md","RELEASE.md","prism.nix","flake.nix","flake.lock","package.nix"]
    extra += ["MANUAL.md","docs/NIX.md","docs/PUBLISHING.md","docs/TROUBLESHOOTING.md","docs/DISCORD.md"]
    source={n:read(n).encode() for n in names+extra}
    source["icon.png"]=icon
    source.update(wheels)
    for preview in ("docs/images/session-manager.png","docs/images/multi-account.png",
                    "docs/images/discord-guild-install.png","docs/images/discord-prism-bot.png"):
        source[preview]=(ROOT/preview).read_bytes()
    output[NAME+"-source.zip"]=pack({NAME+"/"+n:data for n,data in source.items()})
    output[NAME+"-RELEASE.md"]=read("RELEASE.md").encode()
    output[NAME+"-SHA256SUMS.txt"]="".join(hashlib.sha256(data).hexdigest()+"  "+n+"\n" for n,data in output.items()).encode()
    for n,data in output.items():
        with (dest/n).open("xb") as file:file.write(data)
        if n.endswith(".sh"): (dest/n).chmod(0o700)
        print(n,len(data))
if __name__=="__main__":main()
