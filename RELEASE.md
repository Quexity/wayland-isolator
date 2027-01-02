# Prism Isolator 2.2.23-experimental

Prism recognizes Revolution 0.9e-prerelease1’s disconnect retry and the prefixed older rebind-and-close messages. It closes only the matched Cordial instance and waits for Revolution to send a fresh game request. Retry timing and Roblox server decisions remain with Revolution and Roblox.

## Previous experimental release 2.2.22

When an approved Revolution process requests a rebind and then announces that it is closing Roblox, Prism can close its matched Cordial instance. Prism waits for a fresh authorized launch request, preserving the link type and the macro’s retry delay. This does not change Roblox server decisions.

## Previous experimental release 2.2.20

Started sessions use a private login name and neutral home path. This keeps the desktop login name out of the usual guest account lookup and home path, including in Default. Existing profile files stay in place. Prism preserves the device identity and network setup, and this change does not change Relay seat limits.

## Previous experimental release 2.2.19

Use **Edit session** to rename, remove from the manager, or reset a stopped session. Reset permanently deletes that session’s private app data and logs, including sign-ins and downloads. Its name, identity, manager preferences, and shared app library are retained. Default can be reset but remains in the manager.

## Previous experimental release 2.2.18

**Settings → Session timezone** uses the system timezone by default. Choose an IANA timezone to override it for newly started private sessions. Prism passes that setting into the Revolution Flatpak. This affects app text formatted using its local clock. Discord renders native timestamp fields according to the reader’s Discord client, and Prism diagnostics stay in UTC.

## Previous experimental release 2.2.17

The viewer uses Session hotkeys for toolbar function keys in both modes. The Dev mode switch in Settings shows a warning and asks for confirmation before enabling Dev. Stop all sessions before changing modes.

## Previous experimental release 2.2.16

In **Settings → Prism updates**, choose Stable or Experimental and check GitHub for a newer installer for your edition. Installation requires approval and stopped sessions. Prism verifies the release asset, updates the managed program files, and reopens after success. The in-app update does not run system package transactions or client setup; use the full installer if new dependencies are required. Native Nix installations update through Nix. Older releases without program-only installer support require a manual update.

## Previous experimental release 2.2.15

Discord /status shows CPU, GPU, VRAM, RAM and swap for each session. It uses the same estimates as Session data, including when the memory trial is off. Unknown readings show N/A. Status replies and previews follow the existing Discord privacy and screenshot settings.

## Previous experimental release 2.2.14

Expand **Session data** on a manager card to see the session's CPU, GPU, dedicated VRAM, RAM and swap in either mode. The panel starts collapsed. Resource accounting covers the verified private worker and its descendants, including the compositor and viewer when they belong to that session. CPU is a share of all logical CPUs. RAM uses a cache-adjusted cgroup working set or proportional resident memory. Swap is available even with the memory trial off when the OS exposes proportional swap. GPU stats depend on the driver. Engine totals can exceed 100%, and partial or unavailable results are marked.

## Previous experimental release 2.2.13

Toolbar F-keys use one press and release. Session hotkeys direct a toolbar tap to a single verified Revolution window when available, including while the game has focus. Ambiguous targets require choosing the app explicitly. Focus is restored after delivery when safe. Physical shortcut handling is unchanged. Live macro acknowledgement is still to be tested.

## Previous experimental release 2.2.12

The visible viewer targets about 30 frames per second. Frame capture uses a single outstanding request and slows down when the system cannot keep up. Sidebar and status updates retain their slower cadence. Hidden or minimized viewers keep on-demand previews without a high-rate capture loop. The Cordial game FPS target and game FPS readings are unchanged.

## Previous experimental release 2.2.11

The Revolution installer prefers native Discord support. When the manager cannot load a compatible system copy, fresh installs and updates can use a bundled, verified dependency set on supported x86-64 glibc Linux. This option asks for approval and needs no package download or administrator access. Its files stay in Prism’s managed directory. No bot connects during setup. A failed or declined optional setup leaves sessions usable. The native Revolution Nix package keeps its existing Discord support.

## Previous stable release 2.2.10

Stable release for Linux x86-64. Stop all sessions and close Prism Manager, then select **Update** in the Revolution Bash installer. Saved profiles and Dev display preferences are retained.

## Changes since 2.2.5

- **Normal uses private Wayland only.** Prism tries private KWin and then available Weston. The session stops with diagnostics if neither passes display, GPU and frame checks. Revolution still runs through private Xwayland. Standalone Xvfb is optional and starts only when you explicitly select X11 in Dev.
- **KWin setup.** On supported distributions, fresh installs and updates offer the native Wayland compositor package. System package changes require approval. Run the installer from a terminal on mutable systems if the graphical installer cannot request package approval. On Fedora Atomic, review the staged deployment, reboot manually, then rerun setup. No full Plasma desktop metapackage is requested.
- **Atomic home paths.** Session logs and project folder imports accept the trusted root-owned `/home → /var/home` alias while continuing to reject other symlinks and overlapping import paths.
- **Dark theme for new Revolution profiles.** Prism seeds the setting before Revolution’s first launch. Existing settings, later edits and deletions are preserved.
- **Revolution rendering mitigation.** The approved Revolution launcher disables WebKitGTK’s DMA-BUF renderer on private Xwayland. This is a targeted mitigation for reported window corruption. Whether it resolves the reported issue on the affected GPU remains unverified. [WebKit issue 280210](https://bugs.webkit.org/show_bug.cgi?id=280210)

Offline checks cover the backend selection, home alias and installer paths. Native AMD, Intel, Fedora Atomic and NixOS startup were not verified for this promotion.

[Discord bot setup](docs/DISCORD.md) · [Nix installation](docs/NIX.md) · [Stable 2.2.5 release notes](https://github.com/Quexity/prism-isolator/releases/tag/v2.2.5)

## Previous stable release 2.2.5

Stable release for Linux x86-64. This brings the features from 2.2.5-experimental to stable. Before updating from 2.0.1, stop all sessions and close Prism Manager. Choose **Update** in the Revolution Bash installer to keep saved profiles, app data and settings.

### What changed since stable 2.0.1

- **Multi-account sessions.** Start multiple independent Cordial sessions from one manager. Each has its own profile and viewer. Closing a viewer leaves its session running. Use **Startup configuration** to choose whether to open Revolution and send a startup key.
- **Normal and Dev modes.** Normal simplifies setup, targets 40 FPS in Cordial and prefers GPU-backed KWin/Xwayland on compatible NVIDIA systems, with a standalone X11 fallback. Dev exposes display, input and other session controls. Normal prepares Roblox in a new session when the approved Cordial build store is empty.
- **Session memory monitoring.** The manager shows estimated memory use and, for an active memory trial, swap use when available. The opt-in soft target applies to each session when supported. It uses existing swap and can cause disk activity or stutter. One user observed around 1 GB of resident RAM with swap enabled. Results depend on the workload and system.
- **Setup and maintenance.** The Revolution installer provisions the verified Cordial bundle if needed. The manager checks for supported official Revolution releases when enabled and defers installation until sessions are stopped. The release source includes the native Nix flake and the reviewed FHS wrapper.
- **Viewer and Discord controls.** Open apps from the viewer’s icon grid and control sessions remotely with the optional bot. Direct private game-page links work through the approved Cordial integration. Modern Roblox share invites remain unsupported.

### Session client

Normal and Dev use approved Cordial. The legacy client no longer appears in the new-session dialog, viewer, or app library, and saved legacy startup entries are ignored. Existing profiles, installed apps and Revolution’s private compatibility routes are retained.

### Appearance

Dark with Ocean blue is the default; choose System, Light, or Dark and an accent colour in Settings in either mode. Existing appearance preferences are retained. The manager updates immediately. Reopen a viewer to pick up the change. Explicit Light and Dark use Adwaita. Captured content and the private desktop theme are unaffected.

### Manager tabs

The Revolution manager opens on **Sessions**, followed by **Bot**, **Settings**, and **App library**. Leaving Bot or closing the manager applies valid bot setup changes. File pickers and safety confirmations still open when needed.

After first-run Roblox setup succeeds and Cordial opens, Prism offers Quick Sign-in help. A visible viewer shows the notice once. Background sessions leave the help available on their manager card. The illustration shows the actual signed-out Roblox login in an isolated Cordial session, with Quick Sign-in highlighted.

### Discord controls in the Revolution edition

The optional bot offers **/start**, **/stop**, **/restart**, **/config**, **/status**, and **/screenshot**. Session arguments autocomplete. The bot uses Discord embeds and replies directly to commands. Action replies confirm a request, and **/status** shows the current state, available RAM and trial swap estimates, and small previews when enabled. **/screenshot** returns a fresh full-resolution PNG of the running private session, even with the viewer hidden.

1. Create a dedicated bot in the Discord Developer Portal. Invite it to servers you trust with the **bot** and **applications.commands** scopes. Leave privileged intents off.
2. In the **Bot** tab, add each authorised Discord user ID with ✓ or Enter. Enter the bot token in the masked local field and leave the Bot tab to apply. Never paste the token into chat. Clear the token and leave the tab to disconnect and forget it.
3. Only authorized users can run commands in servers the bot joins. Only the requester can use their configuration controls. Direct messages are disabled. Closing Prism Manager disconnects the bot while sessions keep running.

**Normal** posts results in the channel, allows screenshots, and saves the token in the local desktop keyring for reconnecting. Anyone who can see the channel can see posted session names, stats, and images, including sensitive text visible in a screenshot. **Dev** lets you choose private replies, disable screenshots, or use a memory-only connection. Earlier single-server setups stay disconnected until you review the disclosure and close settings with the existing masked token present.

The Bash installer requires **discord.py 2.x** in the manager's system Python for this optional feature. The Revolution Nix package declares it. Keyring reconnect requires an unlocked Secret Service and **secret-tool**. If a keyring is unavailable, use Dev's memory-only option. See the [Revolution edition manual](MANUAL.md#optional-discord-bot) for package names.

### Revolution startup readiness

When a configured session opens Revolution and sends a startup F-key, Prism waits for that process's hotkey, runtime, and frontend readiness signals. It allows a short settling delay and sends one tap to the verified private Revolution window. With Cordial selected, Prism waits for a verified game window and reports a timeout if none appears. Automatic retries remain disabled because the available signals cannot reliably distinguish an ignored keystroke from a macro that has started.
