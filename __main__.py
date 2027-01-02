#!/usr/bin/python3
import argparse, os, platform, sys, subprocess as sp, shutil, tempfile, zipfile
from pathlib import Path
def run(src):
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(src/"app"))
    import runtime as rt
    #%special
    from dependencies import CORDIAL_SETUP,REVOLUTION_SETUP,initialize_official_updates,setup_cordial
    #%end
    parser=argparse.ArgumentParser(allow_abbrev=False,description="Prism Isolator 2.2.23-experimental • Linux desktop installer")
    parser.add_argument("--program-only",action="store_true",help="update managed program files without dependency or client setup")
    parser.add_argument("--check",action="store_true",help="read-only prerequisite report")
    parser.add_argument("--backend",choices=["auto","weston","kwin","local-weston"],default=None)
    parser.add_argument("--local-weston",action="store_true",help="extract Weston from configured APT sources for this user")
    parser.add_argument("--install-system",action="store_true",help="preview missing native packages and require typed confirmation")
    #%special
    parser.add_argument("--without-sober",action="store_true",help=argparse.SUPPRESS)
    parser.add_argument("--with-apps",action="store_true",help="legacy flag, Cordial is included by default")
    offers=parser.add_mutually_exclusive_group()
    offers.add_argument("--offer-cordial",action="store_true",help="legacy flag, Cordial is included by default")
    offers.add_argument("--skip-cordial",action="store_true",help="skip Cordial for this invocation only")
    #%end
    actions=parser.add_mutually_exclusive_group()
    actions.add_argument("--fresh",dest="action",action="store_const",const="fresh",help="install or replace managed program files, keeping data")
    actions.add_argument("--upgrade","--update",dest="action",action="store_const",const="update",help="update an unchanged managed installation")
    actions.add_argument("--remove","--uninstall",dest="action",action="store_const",const="remove",help="remove the managed program, keeping data")
    parser.add_argument("--yes",action="store_true",help="confirm --fresh or --uninstall explicitly, never package-manager changes")
    parser.add_argument("--readme",action="store_true")
    parser.add_argument("--local-schemas",action="store_true",help="build private Marco schemas only, using APT for any missing XML")
    x11=parser.add_mutually_exclusive_group()
    x11.add_argument("--no-x11",action="store_true",help="skip automatic per-user Xvfb setup on this install or upgrade")
    x11.add_argument("--local-x11",action="store_true",help="extract Xvfb only from APT for the optional standalone X11 session")
    args=parser.parse_args()
    if args.readme: print((src/"README.md").read_text()); return
    if os.getuid()==0: raise SystemExit("Do not use sudo to launch this installer.")
    if platform.machine()!="x86_64" or sys.platform!="linux" or sys.version_info<(3,10):
        raise SystemExit("Requires Linux x86_64 and Python 3.10 or newer.")
    if not args.check:
        if args.yes and args.action not in ("fresh","remove"):parser.error("--yes needs --fresh or --uninstall")
        if (args.local_schemas or args.local_x11) and args.action:parser.error("Run runtime-only options separately.")
        if args.action=="remove" and (args.no_x11 or args.backend or args.local_weston or args.install_system or getattr(args,"with_apps",False)):
            parser.error("Run uninstall separately from installation options.")
    if (args.local_schemas or args.local_x11) and not args.check:
        from optional import provision,setup_x11
        if args.local_schemas: provision("schemas")
        if args.local_x11: setup_x11(explicit=True)
        return
    if args.check:
        from optional import report
        report()
    import upgrade
    if args.program_only:
        if sorted(sys.argv[1:])!=["--program-only","--upgrade"]:
            parser.error("--program-only requires --upgrade alone")
        _,backend=upgrade.inspect()
        env=dict(os.environ,RI_BACKEND=backend)
        env.pop("RI_SETUP_DISABLED",None)
        cmd=[sys.executable,"-B",str(src/"install.py")]
        upgrade.replace(src,cmd,env,program_only=True)
        return
    mode="local-weston" if args.local_weston else (args.backend or "auto")
    action=args.action
    replacing=False
    runtime_only=False
    open_after_setup=False
    if not args.check:
        from installer_ui import choose,open_manager
        # Retain the existing --local-weston runtime-only behaviour on a managed install.
        runtime_only=not action and args.local_weston and upgrade.present()
        if not runtime_only:
            def command(choice):
                extra=[a for a in sys.argv[1:] if a not in ("--remove","--uninstall","--fresh")]
                flags={"remove":["--uninstall","--yes"],"fresh":["--fresh","--yes"],"update":["--upgrade"]}
                return [sys.executable,"-IB",sys.argv[0],*flags[choice],*extra]
            if not action and sys.argv[1:]:
                # Legacy installation options cannot silently replace an existing installation.
                upgrade.vacant()
                action="fresh"
            if action!="update" and not args.yes:
                action=choose(action,command)
                if action is None:return
                open_after_setup=action in ("fresh","update")
            if action=="remove":
                upgrade.remove()
                return
            replacing=action=="update" or upgrade.present()
            if replacing:
                _,backend=upgrade.inspect()
                if action=="update" and not args.local_weston and not args.backend:mode=backend
            else:upgrade.vacant()
    #%special
    if not runtime_only:
        from discord_support import offer
        offer(src/"app",args.check,upgrade.base if replacing else None)
    #%end
    if args.local_weston and not args.check and not rt.LOCAL.exists(): rt.provision_local()
    if not runtime_only and args.backend in (None,"auto") and not args.local_weston:
        rt.offer_kwin(args.check)
    selected,missing=rt.check(mode)
    if missing and not args.check and (args.install_system or not runtime_only) and rt.manager() not in (None,"nixos"):
        if selected=="local-weston" and "weston" in missing: raise SystemExit("Use --local-weston for a local runtime.")
        rt.system(missing)
        selected,missing=rt.check(mode)
    if missing:
        if rt.manager()=="rpm-ostree":raise SystemExit("Review rpm-ostree status and the preview. Use --install-system for approved layering only if no deployment is pending.")
        if rt.manager()=="nixos":raise SystemExit("Review the installer’s --nixos-module and your NixOS configuration.")
        raise SystemExit("Review the preview. Use --install-system for assisted setup or --local-weston for APT extraction.")
    #%special
    if not Path("/usr/share/dbus-1/services/org.freedesktop.Flatpak.service").is_file():
        raise SystemExit("The native Flatpak session helper service is missing.")
    #%end
    if not os.access("/dev/net/tun",os.R_OK|os.W_OK) or not list(Path("/dev/dri").glob("renderD*")):
        raise SystemExit("A usable GPU render node and /dev/net/tun are required. No permissions were changed.")
    #%special
    project=Path.home()/"Projects/revolution-isolated"
    state=project if (project/"isolate").is_file() else Path.home()/".local/state/revolution-isolated"
    if upgrade.present():state=Path((upgrade.base/"state-path").read_text())
    disabled=args.without_sober or (state/"catalog/sober-disabled").exists()
    #%end
    if runtime_only:
        print("Local Weston is available for the next launch. Run --upgrade separately to upgrade the application.")
        return
    if args.check:
        rt.platforms.import_readiness(rt.library)
        print("Prerequisites found. Use the gears demo to check graphics.")
        return
    cmd=[sys.executable,"-B",str(src/"install.py")]
    env=dict(os.environ,RI_BACKEND=selected)
    env.pop("RI_RETAIN_STATE",None)
    env.pop("RI_RETAIN_PRIVATE_PYTHON",None)
    env.pop("RI_SETUP_DISABLED",None)
    #%special
    if disabled:env["RI_SETUP_DISABLED"]="1"
    #%end
    #%special
    if not args.skip_cordial:print(CORDIAL_SETUP,flush=True)
    print(REVOLUTION_SETUP,flush=True)
    #%end
    if replacing:
        upgrade.replace(src,cmd,env)
    else: sp.run(cmd,check=True,env=env)
    #%special
    sys.path.insert(0,str(src/"app/src"))
    from catalog import Registry
    initialize_official_updates(Registry(state/"catalog"))
    cordial_error=None
    if not args.skip_cordial:
        try:print(setup_cordial(state))
        except RuntimeError as e:cordial_error=str(e)
        except Exception:cordial_error="Check the official download, GNOME Platform 50 and Flatpak account policy, then rerun Update."
    #%end
    #%special
    print("Standalone X11 is optional in Dev. Use --local-x11 for explicit per-user setup.")
    #%generic if not args.no_x11:
    #%generic     from optional import setup_x11
    #%generic     setup_x11()
    #%end
    #%special
    if cordial_error:sys.exit("Launcher installed, but Cordial setup is incomplete. "+cordial_error)
    #%end
    if open_after_setup:
        note=open_manager()
        if note:print(note,file=sys.stderr)
if __name__=="__main__":
    os.umask(0o077)
    try:
        if zipfile.is_zipfile(sys.argv[0]):
            with tempfile.TemporaryDirectory(prefix="revolution-setup-") as d:
                with zipfile.ZipFile(sys.argv[0]) as z: z.extractall(d)
                run(Path(d))
        else: run(Path(__file__).resolve().parent)
    except (OSError,RuntimeError,sp.CalledProcessError) as e: sys.exit(str(e))
