# Prism Isolator 2.2.23-experimental manual

A local Linux desktop viewer for Cordial and other trusted X11 apps. Both Normal and Dev use approved Cordial. App library buttons open local file pickers. They do not transmit any files.

The viewer’s **Open app** tab shows registered apps as icons. Hover to see an app’s name. In Normal, Ctrl+C and Ctrl+V sync desktop text while Control is on and a private app has focus. Dev retains the clipboard preference and manual buttons.

## Install

Normal is the default when no mode has been chosen. Stop all sessions to switch using **Settings → Mode**.

Run the matching installer as your regular user.

    bash Prism-Isolator-2.2.23-experimental-Revolution.sh --check
    bash Prism-Isolator-2.2.23-experimental-Revolution.sh

## Cordial setup


**Cordial** is included with the Revolution edition. Install fresh and Update download and register the verified [Cordial 0.37.8](https://github.com/luohoa97/cordial/releases/tag/v0.37.8) Flatpak when missing. Setup requires GNOME Platform 50 and checks the pinned x86_64 asset digest, deployment commit and account policy. The registration allows outbound networking only through the private session and GPU rendering. The installer does not download Roblox. Existing approved registrations are reused. Resolve archived, unapproved or ambiguous entries in App library. Use `--skip-cordial` to skip Cordial for one installer run.

The native Nix Revolution package completes the same setup when you open the graphical manager and confirm setup. The Nix build performs no downloads for Cordial.

**Cordial storage** stays in each session’s `profile/.var/app/io.github.luohoa97.Cordial/`. The pinned client can use only its data, config, cache and state directories there, including in offline mode. The app installation is shared, but each session needs its own game build. Changing clients, removing a library entry or revoking network access keeps those files. The previous sandbox’s temporary files disappear when the client exits. You may need one more download and sign-in per session after upgrading.

**Sign-in privacy.** Prism keeps the host keyring and Secret portal inaccessible. Cordial 0.37.8’s Automatic setting can store sign-ins in a plain file readable by your Linux user. Protect the session directory and any backups. Choose keyring-only storage in Cordial if you prefer to sign in each time. Prism does not choose a storage mode or transfer account data.

Prism routes supported Revolution requests to approved Cordial through the private launcher. An existing legacy client preference stays on disk while Prism selects approved Cordial at startup. Normal enables supported public and private joins through approved Cordial. Dev has separate controls for each kind of link. Unsupported arguments, share links, login tickets and other callers are rejected.

For private **standalone X11** or **Xwayland**, prepare Cordial with an ordinary launch first. In Dev, enable **Auto-play public links**, then check **X11 macro recognition** before F1. The recognition checkbox defaults off and is saved per session and client registration. It temporarily changes the X11 window class on one verified game runtime while an approved Revolution window is present. This includes a game already open in the selected Cordial launcher. Other X11 apps on this private display can also see that class. Uncheck it to restore the original class. The launcher, title, Flatpak identity and host remain unchanged. Stop with F3 if the macro retries. Signed-in gameplay and reconnect require separate testing.

In Dev, **Auto-play public links** defaults to off. Open Cordial normally first to install the Roblox build and prepare your profile. In Dev, enable this checkbox in the viewer sidebar. The next verified Revolution request for a public numeric place uses Cordial’s [documented Play command](https://github.com/luohoa97/cordial/blob/v0.37.8/docs/adr/ADR-058-partydeck-and-gamescope.md) with that place ID and the [fullscreen flag](https://github.com/luohoa97/cordial/blob/v0.37.8/docs/partydeck.md#start-a-game-from-the-command-line). It fills the private display and leaves the desktop viewer at its existing size. The checkbox applies immediately to this session and registration. Turn it off to return to the link waiting banner. Ordinary **Open app** still opens the launcher. This does not enable private links, log you in or guarantee that Revolution recognizes Cordial’s game window.

## First-run Cordial setup

When Normal starts with approved Cordial and an empty Roblox store, Prism runs Cordial's verified updater automatically. The viewer greys out and shows **Running setup** with the reported phase. Cordial 0.37.8 emits phase names without byte totals, so the progress bar pulses. Cordial opens automatically after success. Existing build data is kept. Stop the session to cancel, or stop and start to retry a failure. Dev can still open Cordial and use Cordial's own download workflow. Use **Quick Sign-in** from another device already signed into Roblox. Prism shows a first-run guide in the viewer and makes it available from the session card if the viewer is closed.

## Private server links in the Revolution edition

Start a session with approved Cordial 0.37.8 and a prepared Roblox build. In Dev, enable **Auto-play private links** and, for a compatible private X11 or Xwayland display, **X11 macro recognition**. Normal handles these settings automatically. Enter a direct game-page private link in Revolution under **Settings → Game → Join**. Turn off **Fallback To Public Server** in Revolution for private-only play. Public auto-play is independent. Use English in Roblox if Revolution attaches but cannot recognize the screen.

In Dev, private auto-play defaults to off. Prism accepts an approved Revolution request with a positive numeric place ID and a single `linkCode` of 1–128 ASCII letters, digits, underscores or hyphens. It sends Cordial the [documented private join](https://github.com/luohoa97/cordial/blob/v0.37.8/docs/join-box.md) with both fields. It never retries a private request as public. Revolution may independently issue a public request if its fallback is enabled. Share URLs, access codes, login tickets and extra parameters are unsupported.

**Keep invites private.** Cordial takes the link as a process argument, which may be readable by local processes with sufficient access. Prism logs fixed routing and recognition results without the link or code. Avoid sharing command lines or raw client logs. Use **Copy diagnostics** for filtered status. A route accepted message means Prism accepted the request. It cannot confirm access to the server.

**Browser sign-in is unavailable through Prism for Cordial.** The upstream browser Play ticket cannot be bound to a validated origin or request state. Do not paste tickets into input fields or diagnostics. No browser protocol handler is installed. Only the existing Revolution callback integration is provided.

## Installer choices

Run the matching Bash script without arguments. In a foreground terminal, choose a number and press Enter. If a file manager runs the script without a terminal, GTK 3 shows the same choices. The desktop must allow executable scripts to run. Enter or closing a confirmation cancels by default.

- **Install fresh** asks before installing. On an existing managed installation it replaces the launcher and redetects the compositor. It preserves profiles, the app library, settings, installed apps and dependencies.
- **Update** replaces the managed program from this installer and keeps the current compositor selection. It requires a managed installation. No release is downloaded.
- **Uninstall** asks before removing only the managed launcher, menu entry, command and icon. Saved data, apps, dependencies and logs remain. The installed command’s `uninstall` action also asks for confirmation.

Close this edition’s manager and stop its sessions before changing an installation. The installer refuses modified or unrecognized files. It never stops running sessions. On a replacement failure it attempts to put the old installation back.

### Scripts and unattended use

With neither a foreground terminal nor a usable graphical display, a menu request exits without making a selection. Use `--check` or `--readme` to inspect this installer. Use `--upgrade` (alias `--update`) for a managed update. Explicit `--fresh --yes` or `--uninstall --yes` (alias `--remove --yes`) confirms that operation without prompting. Existing scripts that run the installer with no action, installation options alone, or bare `--remove` should supply the explicit action and confirmation for unattended use. The installed command also accepts `uninstall --yes`.

The confirmation flag never approves system package changes or other separate consent prompts. Use a terminal for assisted dependency installation. Runtime-only options such as `--local-x11` and `--local-schemas` remain separate. Add `--no-x11` to an install or update to skip optional X11 provisioning.

The original standalone project can stay on disk. Existing private data and the project folder are retained.

The app menu entry is **Prism Isolator**. The Revolution edition retains the existing `~/.local/bin/revolution-isolated` command for compatibility. Its data and menu ID are separate from the standard edition. Open it to manage your sessions. It launches no apps until you press Start. **Default** uses your existing private profile and original registration list in place. No copies or resets are required. The optional spinning gears demo uses the Default slot. You may have to sign in inside this separate profile. Never enter credentials into an untrusted guest.

## Copy diagnostics

Click **Copy diagnostics** on the affected session, even after stopping it. Keep the manager active while it collects the report. Paste into a local editor and review before sharing. The desktop clipboard and clipboard history may retain it. Nothing is uploaded. A copy replaces the current clipboard.

Each session records local filtered output from the apps it launches, including available process exit codes. Reports include UTC time, version, selected display, recent failures, up to three surrounding lines on either side, and relevant launch and display information. Look at timestamps for previous runs. The selected settings may differ from a previous run. The session log records the actual compositor when available. Reports are capped at 24 KB. App output rotates at about 64 KiB and session output at about 256 KiB, with one previous file each. At most 32 distinct app streams are recorded per run. Older files are pruned at startup. Readable log tails are limited to 64 KiB and 850 lines per file.

The filter removes recognizable credentials, private links, addresses, paths and long identifiers. Some useful details may be omitted. Arbitrary text, names and values printed by apps may still be sensitive or misleading. Review the report before sending. Apps that suppress output or write exclusively to their own files may provide no details. Forced shutdown can prevent final exit messages. The collector never searches profiles or system journals.

## Revolution preset files

Enable **Control** in the active viewer and choose **Settings → Presets → Import Preset**. In the desktop picker, choose one trusted UTF-8 .yaml or .yml file up to 1 MiB. Linked files and linked directories are refused. Choose **Send this preset**, then enable Control again if needed, enter a preset name and confirm in Revolution. The file contents go through that viewer’s private pipe. A randomly named temporary copy inside the private runtime expires after 90 seconds or when the session ends. The imported preset remains in that session. The file chooser does not validate the contents on Revolution’s behalf.

**Export to File** creates a new timestamped Preset-*.yaml in that session’s private profile under .local/share/RevolutionMacro. Find the profile beside the logs directory shown by the session status tooltip. Keep exported files private. The private file service only responds to the supported Revolution builds. It needs the Flatpak sandbox helper service from the system Flatpak installation for GTK icon loading. No desktop bus or home directory is mounted.


## Sessions

This build enables all saved sessions, New session and Restore. Use the ID from list to address a specific session. Close every manager and stop all sessions of this edition before changing builds. An upgrade replaces that edition’s launcher in place. Back up your data before testing. Do not run stable and experimental against the same profiles concurrently.

- **Start** runs one session in the background. The first preview appears once it is ready. The manager requests a thumbnail every 20 seconds while open. Click the thumbnail or **Open viewer** for the live display. Close the viewer or manager without stopping apps. No thumbnail history is saved.
- **Stop** closes only that session and its private apps. Session workers still depend on the host graphical login. Logging out, powering off or terminating a worker ends its session.
- Each viewer has its own controls and F-key target. Only one active viewer can exchange text with the desktop at a time. Browser sign-in is tied to the requesting Revolution process. Watch which viewer you are controlling. Do not give untrusted apps access to a shared private display.
- Use the status tooltip for the log path. Additional sessions live in sessions-v1 under the existing state directory. Do not move the directory while sessions are running.

### Startup and memory settings

Use **Startup configuration** on a session card to choose whether to open Revolution and whether to send a startup key. Prism waits for current Revolution readiness before sending one tap to the verified private window. It then waits for a verified Cordial game window. A sent key does not confirm that the macro started.

Use **Settings → Session memory trial…** to opt in to per-session memory pressure and choose a swap limit. The setting applies on subsequent session starts when the host supports a verified session-specific scope and has active swap. A soft target allows Linux reclaim and may throttle the session. Expect results to vary by workload, available RAM and storage speed. Swap is disk-backed memory and the target does not limit GPU VRAM.

Expand **Session data** on a manager card for CPU, GPU, VRAM, RAM and swap. CPU is reported as a share of all logical CPUs. RAM is an estimate from the private cgroup, excluding inactive file cache, or proportional memory of verified session processes. Swap is measured even with the trial off when the kernel provides proportional swap. GPU engine totals can exceed 100%. Missing or partial counters are labelled.

## Choose and open apps

1. In the manager, open **App library**. Choose **Flatpak**, **AppImage**, **.deb**, **.py** or **Folder**. Choose only trusted software. For folders, select the project directory, then choose the Python entry script from its tree. All files including hidden files become part of the snapshot. Keep secrets and virtual environments out of it.
2. Check the preview, launch target, scope, architecture, version or branch, and SHA-256. The digest identifies the copy. Compare it to the publisher's release. File structure alone cannot authenticate a publisher. Cancel discards staging files. Confirming registers a private copy. No selected program is run at import.
3. Open the viewer. Under **Open app**, click the app icon. Hover to read its name. The left panel lists running apps. **Focus** raises a private window. **×** asks a verified window to close normally, allowing prompts or refusal. For multiple windows, focus the one to close first. Window actions need the private X server to associate a window with the app process. Splash screens, daemonized apps, other client processes and windows without a close handler may need manual interaction inside the display. Window icons have a generic fallback.
4. In **App library**, choose the session and app. Use **Edit app** to rename, change a folder entry or a supported Debian executable, set arguments for native formats, and choose autostart. A dot marks autostart. Quote arguments with spaces. There is no shell expansion. Changes apply on the next launch. Close the guest normally before relaunching. Imported apps start only after Open or explicit autostart opt-in.
5. **Remove from library** hides the entry from launch lists and startup across all sessions. **Restore…** brings back the saved entry and each session’s settings. Running windows, private app installations, files and data stay in place. For a new version, remove the registration and import the new bundle. To return to the old version, remove the replacement before restoring the old entry. A new import has a new registration ID.

The library and viewer look for local desktop metadata, theme icons, installed Flatpak exports and bounded PNGs in private bundles. Window icons take priority for running apps. Missing or unsupported artwork falls back to a type icon.

Select **Control off · Enable** to forward the keyboard and pointer into the private display. The green button shows **Control on · Release**. Click again to release control. Leaving or closing the viewer releases held inputs and pauses the clipboard. The top bar keeps F1–F12 and the destination picker. Closing the viewer keeps the apps running. Return to the manager to reopen, change display, restart or stop the session.

Hold the right mouse button inside the picture and drag to turn a camera. Movement scales with the displayed picture and continues across its margins. The desktop cursor stays free. At a screen edge, release, reposition and drag again. If the viewer loses focus or capture, turn **Control** back on before continuing.

The private core keyboard tracks Shift, Control, Alt and Caps Lock. A UK primary layout is detected by Shift+3 at startup. Standalone X11 and supported Xwayland servers apply the private GB keymap. This needs setxkbmap and for Xwayland the -nokeymap option. Start with the intended layout active. Multiple groups, compose sequences, input methods and other national layouts have not been fully tested.

## Revolution account sign-in

Open the imported official Revolution app, turn on **control**, and click its account gear and **Sign In**. Approve **Open browser** only if you initiated this request. The normal browser opens the Revolution dashboard using your desktop OpenURI portal. Return to the private viewer to check the account status. Re-enable control as needed. After approval, you can hide the viewer while signing in. Reopen it to check progress or choose **Cancel sign-in**. Begin again if you decline, stop the session or take longer than two minutes. Do not share callback URLs. No additional browser or server installation is needed.

The viewer accepts a request only from the private trusted app process tree. The browser gets a fresh loopback callback with the required exact /callback path and an unpredictable one-use query parameter. One valid response goes to the original Revolution listener. The desktop browser, portal and provider may retain navigation history. The launcher does not persist the callback, forward browser cookies or open arbitrary addresses. This does not handle Roblox login, account credentials, or diagnostic reports.

Verified with an offline hotfix5 client and mock browser. Actual Discord and Patreon authentication is untested. Version 1.3.0 used a path suffix the dashboard rejects. This release preserves the dashboard path and validates the one-use state before forwarding only the sessionId to the private app. A missing desktop portal, a blocked local redirect or changed provider parameters can prevent sign-in. Check the private session logs for the fixed sign-in status messages. Never share the browser URL or paste it into the viewer. There is no less restrictive fallback.

## Reset a session

Open **Edit session → Reset session data** after stopping the session. Reset permanently clears private app files, including Revolution and Cordial settings, sign-ins, downloads, caches and session logs. The session name, manager preferences and shared app library stay in place. Default can be reset. **Remove from manager** archives a named session and keeps its files for Restore.

## Private login name

A started session uses a private Unix login name and home path. Its existing profile stays on disk in the same place. The device identity and network setup remain the same, so services can still apply their device and seat limits.

## Session timezone

In **Settings → Session timezone**, Auto uses the system timezone. You can also choose an IANA name such as `America/New_York`. The selection applies when a session next starts. Prism’s diagnostic timestamps stay in UTC. A report’s plain text can reflect the app’s local timezone when the app uses it. Discord displays native timestamps using the reader’s Discord client settings.

## Function keys

To change a binding, focus Revolution, open Settings → Macro → Hotkeys and start recording. Press and release the function key or click its toolbar button. The focused verified app now gets normal key-down and key-up events. Check that the recording indicator clears and the button shows the new binding. When a different app has focus, physical shortcuts retain their protected route. Toolbar taps prefer a verified Revolution window.

The toolbar uses **Session hotkeys**. Open your imported Revolution app, then leave the private game focused. Click F1–F12 in the toolbar to briefly focus a single verified Revolution window and send one press and release. If multiple Revolution windows are eligible, focus the intended Revolution window. For physical keys with Control enabled, a temporary root key grab suppresses normal typing into the foreground game while private XInput2 global listeners receive the event. A pre-existing root shortcut takes precedence. Other apps using global raw input can also observe it. An app without a global listener may do nothing. The UI does not start or configure macros automatically.

Revolution uses its private X11 XTEST hotkey option with evdev off. On the tested official hotfix5 build the defaults are F1 Start, F2 Pause and F3 Stop. Start and Stop have been exercised with the private viewer. Check your own configured bindings. F1–F12 require active private focus. Modified chords other than Num Lock and Caps Lock are suppressed in Session hotkeys. Desktop shortcuts and Fn-lock may prevent physical key delivery.

## Clipboard

**Sync desktop text** defaults to on. With control enabled in the active viewer, Ctrl+C sends a fresh text selection from the focused private app to the desktop. Use Ctrl+V to paste desktop text into the private app. Only one viewer can use the bridge at a time. Focus loss cancels outstanding copies. Switching viewers alone never shares the previous clipboard. Desktop clipboard contents remain available if you explicitly paste them into another viewer.

The bridge responds to shortcuts and buttons. It does not poll the desktop or export background changes. For menu-based private copies use **Copy out** afterward. **Paste in** sends the current desktop text once. Clear the checkbox to keep keyboard shortcuts private and use just these manual actions. The choice persists per session. Clipboard contents are never saved or logged by the bridge. The desktop clipboard manager can retain exported text. Turn sync off before copying credentials or sensitive data.

Transfers support UTF-8 text up to 16 KiB with tabs and line breaks. Binary, oversized, stale and cross-client transfers can be refused. The X server must support X-Resource and XFixes. Paste replaces the private clipboard with a short-lived selection. Version 1.4.2 allows the same focused client up to 200 ms after the first text reply to finish its clipboard requests. This addresses a crash when pasting into Revolution’s Private Server Link field. Other apps inside the same X11 session are mutually trusted.

## Sound and microphone access

The private session runs without an audio server, microphone or sound output. The launcher does not share the host’s audio sockets or sound devices. An application may report that no audio device is available.

## Private display and startup repair

Choose **Resolution** on the session row in the manager. Normal uses **1366 × 768**, the stated minimum for AI Gather. In Dev, **1280 × 720** is the initial profile default and **1366 × 768** is also available. **1920 × 1080** provides more space and needs more processing per frame. These settings change the actual private desktop. Resizing the viewer only scales the image. The size of a game window inside the desktop may differ. Live AI Gather compatibility has not been tested.

Use **Apply** before starting a stopped session. To change a running session, use **Restart…** and confirm the display type and resolution. Save work first. Cancel keeps the running apps and previous settings. Every profile keeps its own choice. The manager previews stay at 192 × 108.

Normal tries GPU-backed private KWin/Xwayland first, then an available private Weston and stops with diagnostics if neither passes. Actual DRI3, direct rendering and a captured changing frame must pass before Prism starts apps on KWin or Weston. Standalone X11 lacks accelerated DRI3 and may not run clients that require it. Dev lets you choose the backend. A private KWin or Weston instance runs rootful Xwayland, which provides the apps' X11 input and capture. **X11 (Xvfb)** uses a standalone virtual X server with no Wayland compositor. Select the display on that session’s manager row. Use **Apply** when stopped or **Restart…** while running. Confirmation closes all private apps before restart. Cancel leaves the current session alone. The same registry, profiles and autostart settings are reused. Switch back by selecting Wayland and confirming Restart. A failed startup keeps your selected Dev backend. The switch leaves your host login session unchanged.

Xvfb used software rendering in tests. It has no hardware DRI3 guarantee. Live gameplay is unverified.

Standalone **X11** is optional. Dev can use a native Xvfb or a validated private copy. On Debian-family systems without either, run the installer with --local-x11 to ask APT to download xvfb from configured sources and extracts only the Xvfb executable. No sudo or package installation is involved. This step can use a few MB of network and disk. Normal does not require Xvfb. Existing copies are kept. Select X11 explicitly in Dev to use it. See `--check` for dependencies. Native package names include xvfb on Debian and openSUSE, xorg-x11-server-Xvfb on Fedora and xorg-server-xvfb on Arch. For NixOS see the module instructions below. The private copy lives at ~/.local/share/revolution-isolated-x11. The CLI and storage paths retain their previous names for upgrades.

If Marco aborts with a missing **org.mate.peripherals-mouse** schema, use `--local-schemas` on Debian-family systems and run `--check` again. This compiles only the required XML data under ~/.local/share/revolution-isolated-schemas and obtains missing XML through configured APT repositories. No MATE desktop or settings daemon is started. The alternative is to review the distro package preview. The installer and private session validate the available GLib schemas before starting Marco.

The private network uses the configured system DNS servers. A loopback stub is forwarded only on DNS ports by pasta. No public fallback resolver is added. Host DNS must be working. The launcher checks for repeated KWin framebuffer errors during a short rendering test before opening apps. It retries using installed Weston when available. Otherwise install the optional Weston runtime with `--local-weston` on Debian or use native Weston. A positive direct-rendering report alone cannot establish a usable compositor. Cursor, X11 directory ownership and XKB warnings alone did not prevent the successful test runs.

## Supported imports

- **Flatpak** accepts x86_64 single-file application bundles with valid application metadata and an already installed matching runtime. On confirmation, Flatpak installs offline into a dedicated per-user store. The installed commit must match the bundle. No normal desktop entry, overrides or remotes are added to the usual store. Generic apps get a restricted X11 launch without network, desktop portals, host bus or direct GPU access. Apps that require them, including some GTK image loaders, can fail. System runtime lookup was tested. User-only runtime lookup is experimental. No flatpakref, runtime bundles or automatic dependency downloads.
- **Revolution** is available through the official-update policy. When enabled, the manager checks for the official GitHub Flatpak on startup and installs a verified supported release only when sessions are stopped. If preferred, import a local bundle using **App library → Flatpak**. Known official bundles retain the private integrations. Other versions require a separate approval tied to the exact imported bundle and deployment before they receive Revolution integration permissions. Review the app’s settings before configuring automatic startup.
- **AppImage** requires an x86_64 type 2 ELF image with SquashFS and AppRun, plus unsquashfs from squashfs-tools. Opening extracts in memory and runs AppRun. There is no FUSE mount or execution of the outer runtime. Packages needing FUSE, GPU devices, writable installation paths or desktop services may fail.
- **Debian** requires dpkg-deb. Only amd64 or all packages containing regular files and directories with a supported executable under usr/bin are accepted. No links, special files or maintainer scripts are used. Data is unpacked in a disposable directory on launch. No system installation, dependency resolution or root access. Programs with hardcoded install paths may fail.
- **Python** uses system Python 3 in isolated mode. Standalone scripts and selected entries must parse and compile and be at most 4 MiB. For multiple files use **Folder**. It preserves relative paths, assets and empty directories, sets the working directory to /project and adds the entry directory and project root to the import path. Use absolute package imports or a small entry script. There is no pip, venv activation or dependency installation. Missing modules and common missing shared libraries appear in the status line.
- Folder limits are 512 MiB, 20,000 entries, depth 48. Links including hardlinks, special files and traversal are refused. Single packages are limited to 2 GiB, Debian data to under 1 GiB. Large packages may exhaust RAM. Native apps have a read-only payload, a persistent per-session home for that app and temporary storage, without network, session bus or host input devices. Project files stay read-only. Write settings under the app home so they persist. See the isolation guide in app/Isolation.md for trust boundaries.

## Local Flatpak import policy

Install the matching runtime first. Use **App library → Flatpak** and review the file, target and hash. Only confirmed bundle installs get a short-lived filtered connection to the host AccountsService. The importer checks its real user ID, permission to install user apps and the requested reference. It also requires Flatpak to confirm its content policy. No authorization override is requested. The private store is accepted only when the installed commit matches. Guest apps receive no policy connection.

Missing policy services, unreadable account filters, a denied request or an unrecognized policy result stop the import. Check system D-Bus, AccountsService, xdg-dbus-proxy and the malcontent library. A Flatpak build without parental-control support cannot confirm content policy here. Ask your administrator to check these services. Do not disable policy or start the installer as root. The installer’s `--check` reports optional prerequisites. Only a confirmed import tests the account decision.

## Fedora Atomic and NixOS

**Kinoite and Silverblue** use the booted deployment. Run `--check` from the host terminal outside Toolbox. If dependencies are missing, run the matching installer with `--fresh --install-system` or `--upgrade --install-system`. Review the list, then type LAYER or use the Layer packages button. If GTK or Python bindings are missing, use the terminal. Dependencies can also be added by rpm-ostree. Normal system authorization still applies. Check `rpm-ostree status`, choose when to boot the new deployment, rerun `--check` and repeat setup. A pending deployment blocks new layering. Setup never reboots, removes an RPM, applies live changes or runs DNF on the Atomic host. X11 is optional and uses xorg-x11-server-Xvfb. The package planner and dialogs have simulated deployment tests. Native boot and layering need validation.

### NixOS

The separate Nix guide in docs/NIX.md covers the native flake, the NixOS module and the Bash installer’s FHS wrapper. Thanks to @rbn0000 for the native flake and packaging contribution. The Bash installer can also print the wrapper module with `--nixos-module`.

## Dependencies and desktops

Linux x86_64, Python 3.10+, a hardware-accelerated GPU, working unprivileged Bubblewrap namespaces, /dev/net/tun, pasta, Flatpak, GTK 3, Xwayland, Marco and a suitable private compositor are required. Check the installer report for additional command and library dependencies. A GTK-capable host desktop is enough. Fresh setup and updates offer the native KWin Wayland compositor on supported package managers. The transaction requests the compositor package with its dependencies, and does not request a Plasma desktop metapackage or change your login desktop. Package download size depends on which Qt and KDE dependencies are already installed. Review the package manager’s transaction summary before confirming. On mutable distributions use a terminal to approve this step. Otherwise it looks for the local Weston runtime or native Weston with headless GL and kiosk support. It never changes the login session. Force a backend with `--backend kwin` or `--backend weston`.

- `--with-apps` is accepted for compatibility.
- `--local-weston` on supported Debian-family systems downloads and extracts Weston, matched libweston and if necessary passt into the user runtime directory using configured APT sources. Other libraries and tools must already be present.
- On mutable distributions, `--install-system` previews missing native packages and requires explicit typed approval before using sudo. Review your package manager's transaction. APT, DNF, pacman and zypper names are suggestions and can vary by distro. You can install them separately. The interactive installer offers missing native prerequisites where supported. Privileged changes require explicit approval.

The self-contained Bash installer packages Python launcher source and the icon. It includes no third-party applications. A conventional single Flatpak cannot orchestrate a private compositor, sibling Flatpak installations and host-side controls here without additional access. No blanket access to the user's real session is requested. Tested on Siduction x86_64 with NVIDIA using private KWin and a disposable Weston desktop. Other distributions, GPUs, system policies and combinations of installed runtimes need independent testing.

## Inspect, stop and uninstall

    ~/.local/bin/revolution-isolated doctor
    ~/.local/bin/revolution-isolated list
    ~/.local/bin/revolution-isolated status
    ~/.local/bin/revolution-isolated start
    ~/.local/bin/revolution-isolated hide
    ~/.local/bin/revolution-isolated show
    ~/.local/bin/revolution-isolated stop
    ~/.local/bin/revolution-isolated uninstall

Use the ID from list or omit it for Default. CLI stop does not prompt. Stop all sessions and close the manager before uninstalling or upgrading. Uninstall removes managed launcher files, icon and menu entry, leaving data and dependencies. To roll back, uninstall and run the earlier installer. State lives under ~/.local/state/revolution-isolated or the existing ~/Projects/revolution-isolated. Read ~/.local/share/revolution-isolated/state-path for the exact location. Profile, catalog/apps.json, per-ID import snapshots and logs are separate. Keep them private. The logs are logs/desktop.log and logs/start-session.log. The optional Weston runtime is ~/.local/share/revolution-isolated-runtime. Before manually clearing any unregistered snapshot, stop the session and verify its ID is absent from apps.json.

## Window discovery in 1.4.1

The sidebar reads top-level windows on the private display, including clients launched by Revolution. Registered Flatpak classes and tracked processes share one row per app. Other windows use a short class label and an icon fallback. Class labels are hints, never proof of identity. Focus a particular window before closing a multi-window app. Only windows supporting normal close requests can be closed from the sidebar. Background processes without windows are omitted.

## Optional Discord bot

Follow the [illustrated Discord bot setup guide](https://github.com/Quexity/prism-isolator/blob/stable/docs/DISCORD.md) to create, invite and connect your bot.

Create a dedicated bot in the Discord Developer Portal. Keep privileged intents off. Install it in servers you trust using the server-install OAuth scopes **bot** and **applications.commands**. Enable Developer Mode in Discord and copy each authorized person's user ID. The bot accepts commands only from the listed users in servers it joins. Direct messages are disabled.

In Prism Manager, open **Bot** tab. Add each user ID under **Authorised users** with ✓ or Enter. Use × to remove an ID. Enter the bot token in the masked local field and leave the tab to apply. Normal enables public replies, screenshots and reconnect using the local desktop keyring. Dev provides separate switches and supports memory-only connections. Anyone with channel access can see public results, including session names, stats and any sensitive information visible in an enabled screenshot. Older single-server credentials are retained in the keyring and require opening and leaving the Bot tab with the masked token present before the bot can act in any server. Changing mode also requires reviewing and closing settings again.

Authorized users can use **/start**, **/stop**, **/restart**, **/config**, and **/screenshot** with session autocomplete. **/status** shows session state and CPU, GPU, VRAM, RAM and swap estimates, and small previews when screenshot sharing is enabled. Use a trusted channel. Only the person who opened a configuration panel can interact with it. Clear the token and leave the tab to disconnect and clear saved setup. Closing the manager disconnects the bot, while sessions keep running. Keyring reconnect needs Secret Service and `secret-tool`, commonly available through the `libsecret-tools` or `libsecret` package. Never paste the bot token into chat.

The Revolution Bash installer prefers a compatible system discord.py. Debian and Ubuntu can install `python3-discord` when APT offers 2.x. On Fedora, Arch and other supported mutable Linux systems, the installer can set up a verified Python bundle from the installer itself. It requests permission first and keeps the files within Prism’s managed installation. This private option needs standard CPython 3.10–3.14 on x86-64 glibc Linux. If you decline or setup fails, the bot stays optional and sessions still work.

Keyring reconnect needs `secret-tool` and a working desktop Secret Service. The installer offers the native command where supported. Review native package transactions in a terminal on mutable systems. The native Revolution Nix package retains its own Discord and keyring dependencies.
