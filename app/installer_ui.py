"""Interactive installer and installed launcher removal. Never read redirected input."""
import os,sys,subprocess as sp,threading
import upgrade

#%special
EDITION="Revolution edition"
#%generic EDITION="Standard edition"
#%end
TITLE="Prism Isolator 2.2.20-experimental"
LABELS={"fresh":"Install fresh","update":"Update","remove":"Uninstall"}
KEEP="Session profiles, settings, the app library, installed apps and dependencies will be kept."
HEADLESS=("No interactive terminal or usable GTK display. Nothing changed. "
          "Run in a terminal or use an explicit installer command such as --check, --fresh --yes, "
          "--upgrade or --uninstall --yes.")

def interactive():
    try:
        return (sys.stdin is not None and sys.stdout is not None and sys.stdin.isatty() and sys.stdout.isatty() and
                os.tcgetpgrp(sys.stdin.fileno())==os.getpgrp())
    except (OSError,ValueError,AttributeError):return False

def open_manager():
    """Start the same managed launcher as the application menu."""
    if os.getuid()==0 or not (os.getenv("DISPLAY") or os.getenv("WAYLAND_DISPLAY")):
        return "Open Prism Isolator from the application menu in your graphical session."
    if not upgrade.present():
        return "The managed launcher could not be found. Check the installation."
    try:
        child=sp.Popen([str(upgrade.link),"open"],stdin=sp.DEVNULL,stdout=sp.DEVNULL,
                       stderr=sp.DEVNULL,start_new_session=True)
        try:status=child.wait(timeout=.25)
        except sp.TimeoutExpired:return None
    except OSError as exc:
        return "Could not open Prism Isolator: "+str(exc)
    if status:return "Prism Isolator exited during startup. Try opening it from the application menu."
    return None

def included():
    #%special
    from dependencies import EDITION_SETUP
    return EDITION_SETUP
    #%generic return ""
    #%end

def explanation(action,present):
    if action=="remove":return "Remove the managed launcher, menu entry and icon for this edition? "+KEEP
    normal=" Normal syncs desktop clipboard text while controlling the private session."
    #%special
    normal+=" Approved Cordial automatically prepares empty stores, plays supported links and enables verified macro recognition in Normal."
    #%end
    normal+=" "+included()
    if present:return "Replace this edition’s managed program files and redetect the compositor? "+KEEP+normal
    return "Install this edition for your user account? "+KEEP+normal

def read(prompt):
    try:return input(prompt).strip().casefold()
    except (EOFError,KeyboardInterrupt):return ""

def terminal(action,present):
    print(TITLE+" · "+EDITION)
    print("Managed installation found." if present else "No managed installation found.")
    if not action:
        if included():print(included())
        print("\n1  Install fresh\n2  Update\n3  Uninstall\n0  Cancel")
        answer=read("Choose an action [0] ")
        action={"1":"fresh","2":"update","3":"remove","install fresh":"fresh","update":"update","uninstall":"remove"}.get(answer)
        if not action:
            if answer not in ("","0","cancel","q"):raise SystemExit("Unknown choice. Nothing changed.")
            print("Cancelled.")
            return
    if action!="fresh" and not present:raise SystemExit("No managed installation found. Choose Install fresh.")
    if action!="update":
        print(explanation(action,present))
        if read(LABELS[action]+"? [y/N] ") not in ("y","yes"):
            print("Cancelled.")
            return
    return action

def graphical(action,present,command):
    if not (os.getenv("DISPLAY") or os.getenv("WAYLAND_DISPLAY")):raise SystemExit(HEADLESS)
    try:
        import gi
        gi.require_version("Gtk","3.0")
        from gi.repository import Gtk,GLib
        if not Gtk.init_check([])[0]:raise RuntimeError()
    except (ImportError,ValueError,RuntimeError) as e:raise SystemExit(HEADLESS) from e
    GLib.set_application_name(TITLE)
    def dialog(title,body,buttons,default=Gtk.ResponseType.CANCEL,kind=Gtk.MessageType.QUESTION):
        d=Gtk.MessageDialog(message_type=kind,buttons=Gtk.ButtonsType.NONE,text=title)
        d.set_title(TITLE+" · "+EDITION)
        d.format_secondary_text(body)
        for label,code,enabled in buttons:
            button=d.add_button(label,code)
            button.set_sensitive(enabled)
            if code==default:button.grab_focus()
            if label=="Uninstall" and code==Gtk.ResponseType.OK:
                button.get_style_context().add_class("destructive-action")
        d.set_default_response(default)
        try:return d.run()
        finally:d.destroy()
    def result(ok,msg):
        dialog("Completed" if ok else "Could not complete setup",msg,
               [("Close",Gtk.ResponseType.CLOSE,True)],Gtk.ResponseType.CLOSE,
               Gtk.MessageType.INFO if ok else Gtk.MessageType.ERROR)
    cancel=("Cancel",Gtk.ResponseType.CANCEL,True)
    if not action:
        status=("Managed installation found. Update keeps the existing compositor choice."
                if present else "No managed installation found. Choose Install fresh to begin.")
        options=list(LABELS)
        value=dialog(TITLE,status+"\n\n"+KEEP+" "+included(),
                     [cancel]+[(LABELS[k],i,k=="fresh" or present) for i,k in enumerate(options,1)])
        if value not in (1,2,3):return
        action=options[value-1]
    if action!="fresh" and not present:
        result(False,"No managed installation found. Choose Install fresh.")
        raise SystemExit(1)
    if action!="update":
        if dialog(LABELS[action]+"?",EDITION+"\n"+explanation(action,present),
                  [cancel,(LABELS[action],Gtk.ResponseType.OK,True)])!=Gtk.ResponseType.OK:return
    wait=Gtk.MessageDialog(message_type=Gtk.MessageType.INFO,buttons=Gtk.ButtonsType.NONE,text=LABELS[action]+"…")
    wait.set_title(TITLE+" · Working")
    wait.format_secondary_text(EDITION+"\nPlease wait for setup to finish.")
    wait.set_deletable(False)
    wait.connect("delete-event",lambda *_:True)
    completed=[]
    def done(ok,detail):
        completed.append((ok,detail))
        wait.response(Gtk.ResponseType.CLOSE)
        return False
    def work():
        try:
            p=sp.run(command(action),stdin=sp.DEVNULL,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,errors="replace")
            ok=p.returncode==0
            if ok:
                detail={"fresh":"Installation complete. Open Prism Isolator from your application menu.",
                        "update":"Update complete. Open Prism Isolator from your application menu.",
                        "remove":"The launcher and its menu entry have been removed."}[action]+"\n"+KEEP
                #%special
                for line in p.stdout.splitlines():
                    if line.startswith(("Cordial ","Discord setup:")):detail+="\n"+line[:280]
                #%end
                if "Wayland installation retained" in p.stdout:
                    detail+="\nOptional X11 setup failed. Run --check in a terminal for details."
            else:detail=p.stdout.strip()[-850:] or "Setup failed. Run --check in a terminal for details."
        except Exception as e:ok,detail=False,str(e)[:600]
        GLib.idle_add(done,ok,detail)
    threading.Thread(target=work,daemon=True).start()
    while not completed:wait.run()
    wait.destroy()
    ok,msg=completed[0]
    if ok and action in ("fresh","update"):
        launch_note=open_manager()
        if launch_note is None:
            #%special
            if "Discord setup:" not in msg:return
            #%generic return
            #%end
        else:msg+="\n"+launch_note
    result(ok,msg)
    if not ok:raise SystemExit(1)

def choose(action,command):
    present=upgrade.present()
    if interactive():return terminal(action,present)
    graphical(action,present,command)
    return None

def installed_remove(script,yes=False):
    if yes or choose("remove",lambda _:[sys.executable,"-B",str(script),"remove","--yes"]):
        upgrade.remove()
