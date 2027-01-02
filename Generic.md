# Prism Isolator 2.2.20-experimental

A Linux session manager for trusted local applications. Starts with an empty App library. This installer bundles the launcher, icon and menu entry only.

## Install

Normal is the default when no mode has been chosen. Stop all sessions to switch using **Settings → Mode**.

Use a terminal in the folder containing this file. Run as your normal desktop user.

    bash Prism-Isolator-2.2.20-experimental.sh --check
    bash Prism-Isolator-2.2.20-experimental.sh

Expand **Session data** on a manager card for CPU, GPU, VRAM, RAM and swap. CPU is a share of all logical CPUs, and RAM is an estimate based on the private session. Missing or partial counters are labelled.

## Installer choices

Run the matching Bash script without arguments. In a foreground terminal, choose a number and press Enter. If a file manager runs the script without a terminal, GTK 3 shows the same choices. The desktop must allow executable scripts to run. Enter or closing a confirmation cancels by default.

- **Install fresh** asks before installing. On an existing managed installation it replaces the launcher and redetects the compositor. It preserves profiles, the app library, settings, installed apps and dependencies.
- **Update** replaces the managed program from this installer and keeps the current compositor selection. It requires a managed installation. No release is downloaded.
- **Uninstall** asks before removing only the managed launcher, menu entry, command and icon. Saved data, apps, dependencies and logs remain. The installed command’s `uninstall` action also asks for confirmation.

Close this edition’s manager and stop its sessions before changing an installation. The installer refuses modified or unrecognized files. It never stops running sessions. On a replacement failure it attempts to put the old installation back.

### Scripts and unattended use

With neither a foreground terminal nor a usable graphical display, a menu request exits without making a selection. Use `--check` or `--readme` to inspect this installer. Use `--upgrade` (alias `--update`) for a managed update. Explicit `--fresh --yes` or `--uninstall --yes` (alias `--remove --yes`) confirms that operation without prompting. Existing scripts that run the installer with no action, installation options alone, or bare `--remove` should supply the explicit action and confirmation for unattended use. The installed command also accepts `uninstall --yes`.

The confirmation flag never approves system package changes or other separate consent prompts. Use a terminal for assisted dependency installation. Runtime-only options such as `--local-x11` and `--local-schemas` remain separate. Add `--no-x11` to an install or update to skip optional X11 provisioning.

This edition provides no host audio or virtual microphone. Its installation and profiles stay separate from other editions.

Open **Prism Isolator** from the application menu. Use **App library** to choose a local file or project folder. Review the scope, name, version and launch command. Confirm to register the application. Use **Edit app** to enable automatic startup for the chosen session or leave it off for manual launch. Open the viewer and use **Open** in the sidebar. Running windows have Focus and Close controls.

**Remove from library** hides the entry from startup and launch lists across all sessions. **Restore…** brings it back with its ID and session settings. Running windows, stored files and installations stay intact. Importing a replacement creates a separate registration. Remove a replacement Flatpak entry before restoring a previous version of the same application.

The library and viewer use local desktop metadata, theme icons, Flatpak exports and bounded PNG icons in private bundles. Window icons take priority on running apps. Missing icons use a local fallback.

## Copy diagnostics

Click **Copy diagnostics** on the affected session, even after stopping it. Keep the manager active while it collects the report. Paste into a local editor and review before sharing. The desktop clipboard and clipboard history may retain it. Nothing is uploaded. A copy replaces the current clipboard.

Each session records local filtered output from the apps it launches, including available process exit codes. Reports include UTC time, version, selected display, recent failures, up to three surrounding lines on either side, and relevant launch and display information. Look at timestamps for previous runs. The selected settings may differ from a previous run. The session log records the actual compositor when available. Reports are capped at 24 KB. App output rotates at about 64 KiB and session output at about 256 KiB, with one previous file each. At most 32 distinct app streams are recorded per run. Older files are pruned at startup. Readable log tails are limited to 64 KiB and 850 lines per file.

The filter removes recognizable credentials, private links, addresses, paths and long identifiers. Some useful details may be omitted. Arbitrary text, names and values printed by apps may still be sensitive or misleading. Review the report before sending. Apps that suppress output or write exclusively to their own files may provide no details. Forced shutdown can prevent final exit messages. The collector never searches profiles or system journals.

## Sessions

This build enables all saved sessions, New session and Restore. Use the ID from list to address a specific session. Close every manager and stop all sessions of this edition before changing builds. An upgrade replaces that edition’s launcher in place. Back up your data before testing. Do not run stable and experimental against the same profiles concurrently.

- **Start** runs one session in the background. The first preview appears once it is ready. The manager requests a thumbnail every 20 seconds while open. Click the thumbnail or **Open viewer** for the live display. Close the viewer or manager without stopping apps. No thumbnail history is saved.
- **Stop** closes only that session and its private apps. Session workers still depend on the host graphical login. Logging out, powering off or terminating a worker ends its session.
- Each viewer has its own controls and F-key target. Only one active viewer can exchange text with the desktop at a time. Watch which viewer you are controlling. Do not give untrusted apps access to a shared private display.
- Use the status tooltip for the log path. Additional sessions live in sessions-v1 under the existing state directory. Do not move the directory while sessions are running.

## Display and input

Choose Wayland or standalone X11 and the actual session resolution in the manager. The default is Wayland at 1280 × 720. Other presets are 1366 × 768 and 1920 × 1080. Apply while stopped or confirm Restart for a running session. This closes that session's applications. Cancel preserves the previous settings. X11 uses software rendering.

Standalone **X11** is optional. The installer and upgrade reuse a native Xvfb or a validated private copy. On Debian-family systems without either, the installer asks APT to download xvfb from configured sources and extracts only the Xvfb executable. No sudo or package installation is involved. This step can use a few MB of network and disk. Use `--no-x11` to skip automatic setup for this run. Existing copies are kept. A failure leaves Wayland usable. Retry with `--local-x11` or install the native package yourself. See `--check` for dependencies. Native package names include xvfb on Debian and openSUSE, xorg-x11-server-Xvfb on Fedora and xorg-server-xvfb on Arch. For NixOS see the module instructions below. The private copy lives at ~/.local/share/wayland-isolator-x11.

Use **Control** in the active viewer to send keyboard and pointer events. The top row sends F1–F12 to a selected target. Closing a viewer pauses input. Sync desktop text defaults to on, with Ctrl+C and Ctrl+V for explicit transfers in the active viewer. Only one viewer can use the clipboard bridge at a time. Clear the checkbox to opt out or use Paste in and Copy out manually. Desktop clipboard history may keep text you copy. Only share a session with applications you trust.

Hold the right mouse button inside the picture and drag to turn a camera. Movement scales with the displayed picture and continues across its margins. The desktop cursor stays free. At a screen edge, release, reposition and drag again. If the viewer loses focus or capture, turn **Control** back on before continuing.

## Supported imports

- **Flatpak** accepts x86_64 single-file application bundles with valid application metadata and an already installed matching runtime. On confirmation, Flatpak installs offline into a dedicated per-user store. The installed commit must match the bundle. No normal desktop entry, overrides or remotes are added to the usual store. Generic apps get a restricted X11 launch without network, desktop portals, host bus or direct GPU access. Apps that require them, including some GTK image loaders, can fail. System runtime lookup was tested. User-only runtime lookup is experimental. No flatpakref, runtime bundles or automatic dependency downloads.
- **AppImage** requires an x86_64 type 2 ELF image with SquashFS and AppRun, plus unsquashfs from squashfs-tools. Opening extracts in memory and runs AppRun. There is no FUSE mount or execution of the outer runtime. Packages needing FUSE, GPU devices, writable installation paths or desktop services may fail.
- **Debian** requires dpkg-deb. Only amd64 or all packages containing regular files and directories with a supported executable under usr/bin are accepted. No links, special files or maintainer scripts are used. Data is unpacked in a disposable directory on launch. No system installation, dependency resolution or root access. Programs with hardcoded install paths may fail.
- **Python** uses system Python 3 in isolated mode. Standalone scripts and selected entries must parse and compile and be at most 4 MiB. For multiple files use **Folder**. It preserves relative paths, assets and empty directories, sets the working directory to /project and adds the entry directory and project root to the import path. Use absolute package imports or a small entry script. There is no pip, venv activation or dependency installation. Missing modules and common missing shared libraries appear in the status line.
- Folder limits are 512 MiB, 20,000 entries, depth 48. Links including hardlinks, special files and traversal are refused. Single packages are limited to 2 GiB, Debian data to under 1 GiB. Large packages may exhaust RAM. Native apps have a read-only payload, a persistent per-session home for that app and temporary storage, without network, session bus or host input devices. Project files stay read-only. Write settings under the app home so they persist. See Isolation.md for trust boundaries.

## Local Flatpak import policy

Install the matching runtime first. Use **App library → Flatpak** and review the file, target and hash. Only confirmed bundle installs get a short-lived filtered connection to the host AccountsService. The importer checks its real user ID, permission to install user apps and the requested reference. It also requires Flatpak to confirm its content policy. No authorization override is requested. The private store is accepted only when the installed commit matches. Guest apps receive no policy connection.

Missing policy services, unreadable account filters, a denied request or an unrecognized policy result stop the import. Check system D-Bus, AccountsService, xdg-dbus-proxy and the malcontent library. A Flatpak build without parental-control support cannot confirm content policy here. Ask your administrator to check these services. Do not disable policy or start the installer as root. The installer’s `--check` reports optional prerequisites. Only a confirmed import tests the account decision.

## Fedora Atomic and NixOS

**Kinoite and Silverblue** use the booted deployment. Run `--check` from the host terminal outside Toolbox. If dependencies are missing, run the matching installer with `--fresh --install-system` or `--upgrade --install-system`. Review the list, then type LAYER or use the Layer packages button. If GTK or Python bindings are missing, use the terminal. Dependencies can also be added by rpm-ostree. Normal system authorization still applies. Check `rpm-ostree status`, choose when to boot the new deployment, rerun `--check` and repeat setup. A pending deployment blocks new layering. Setup never reboots, removes an RPM, applies live changes or runs DNF on the Atomic host. X11 is optional and uses xorg-x11-server-Xvfb. The package planner and dialogs have simulated deployment tests. Native boot and layering need validation.

### Native Nix flake

Thanks to @rbn0000 for the native flake and packaging contribution. From the source root, use `nix flake check --no-build`, `nix build .#default` for Standard. Run the corresponding executable in `result/bin` with `doctor`. The flake pins Nixpkgs in flake.lock. The NixOS module option `programs.prism-isolator.enable` and edition option are opt-in. Review the module before activating it. Keep the desktop portal, graphics driver, Flatpak, AccountsService, malcontent and unprivileged namespaces available. The native package checks its own dependency tree and keeps the manager outside the display sandbox for filtered policy checks. It shares the corresponding Bash installation's session data, including a recognized legacy path. Close other managers first. Native Nix launches do not run the Bash installer or download applications. The separate FHS option below remains available.

**NixOS x86_64** uses a declarative FHS environment. On a current graphical NixOS system, print the module with `bash INSTALLER.sh --nixos-module` using this edition’s filename. Save it to a new file named prism.nix and review before importing it. The same module ships in the source ZIP. Use a configuration pinned to the revision in the module header, or review the closure against your own Nixpkgs. Include `./prism.nix` in your existing configuration’s imports. Retain the portal backend and graphics driver for your desktop. The module enables Flatpak, portals, graphics, malcontent and AccountsService, and provides prism-env with Weston, Xwayland, Xvfb, Marco and GTK. Review and activate the configuration yourself. The installer does not edit or rebuild NixOS. Ensure unprivileged namespaces, a graphical login, system D-Bus, a render node and /dev/net/tun work.

Run `prism-env bash INSTALLER.sh --check`, then `prism-env bash INSTALLER.sh`. Normal desktop and CLI launches re-enter the wrapper. Keep the module active for updates and through uninstall. The private environment mounts the Nix store read-only for runtime paths. Keep secrets out of the store. Module evaluation passed against the stated Nixpkgs revision. Building the closure, hardware access, portal activation and the nested desktop remain unverified on a NixOS host.

## Dependencies and desktops

Linux x86_64, Python 3.10+, a hardware-accelerated GPU, working unprivileged Bubblewrap namespaces, /dev/net/tun, pasta, Flatpak, GTK 3, Xwayland, Marco and a suitable private compositor are required. Check the installer report for additional command and library dependencies. A GTK-capable host desktop is enough. The launcher prefers KWin with virtual output if available. Otherwise it looks for the local Weston runtime or native Weston with headless GL and kiosk support. It never changes the login session. Force a backend with `--backend kwin` or `--backend weston`.

- `--local-weston` on supported Debian-family systems downloads and extracts Weston, matched libweston and if necessary passt into the user runtime directory using configured APT sources. Other libraries and tools must already be present.
- On mutable distributions, `--install-system` previews missing native packages and requires explicit typed approval before using sudo. Review your package manager's transaction. APT, DNF, pacman and zypper names are suggestions and can vary by distro. You can install them separately. No privileged setup happens by default.

## Commands and removal

Use `~/.local/bin/wayland-isolator` with manager, list, status, start, show, hide or stop. Use the session ID from list. To remove launcher files close the manager and stop the sessions, then use `~/.local/bin/wayland-isolator uninstall`. Private profiles, library, logs and optional runtimes remain. Data is under ~/.local/state/wayland-isolator and the launcher under ~/.local/share/wayland-isolator.
