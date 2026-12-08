# Desktop behavior

Expected behavior of the GenOS session. `$mod` is Super.

## Session

`greetd` owns TTY 1 and draws the GenOS login screen with ReGreet inside Hyprland, started through `start-hyprland`. The login Hyprland reads `/etc/greetd/hyprland.lua`. The keyboard is ABNT2. After a successful login, the only session is Hyprland through `start-hyprland`, which reads `~/.config/hypr/hyprland.lua`. That session launches Waybar, Mako, the polkit agent, and `wallpaper show`. If the login screen fails, another TTY is still available with Ctrl+Alt+F2.

Layout is dwindle. Keyboard layout is Brazilian ABNT2. New windows open on the current workspace.

## Bindings

| Keys | Action |
| --- | --- |
| Super+T | Kitty |
| Super+Space | Fuzzel |
| Super+B | Zen Browser |
| Super+K | List of these bindings in Fuzzel (`~/.config/hypr/keys.txt`) |
| Super+Q | Close the active window |
| Super+F | Fullscreen |
| Super+V | Toggle floating |
| Super+M | Exit Hyprland |
| Super+H | Minimize: move the window to the special workspace `minimized` without showing it |
| Super+Shift+H | Show or hide the special workspace `minimized` |
| Super+1 … Super+9, Super+0 | Workspace 1–10 |
| Super+Comma / Super+Period | Previous / next workspace |
| Super+Shift+1 … Super+Shift+0 | Move the window to that workspace |
| Super+Shift+Comma / Super+Shift+Period | Move the window to the previous / next workspace |
| Print | Save a screenshot of every output to `~/Pictures` |
| Shift+Print | Save a selected region to `~/Pictures` |
| XF86AudioRaiseVolume / XF86AudioLowerVolume | Volume ±5% and show the OSD |
| XF86AudioMute | Toggle mute and show the OSD |
| XF86MonBrightnessUp / XF86MonBrightnessDown | Brightness ±5% (never below 1%) and show the OSD |
| Super+W | Next wallpaper |
| Super+Shift+W | Previous wallpaper |
| Super+Ctrl+W | Pick a wallpaper from a Fuzzel list with thumbnails |
| Super+Shift+Left | Move the window to `eDP-1` |
| Super+Shift+Right | Move the window to `HDMI-A-1` |

## Web apps

`webapp add <name> <url>` writes `~/.local/share/applications/<name>.desktop`. Fuzzel lists it. The launcher runs `chromium --ozone-platform-hint=wayland --app=<url>`, so the site opens without the tab strip. `StartupWMClass` is `chrome-<host>_<path>-Default`, which is the class Chromium gives that window.

The icon is a PNG in `~/.local/share/icons/hicolor/256x256/apps/`. The script requests the page's `apple-touch-icon`, then `<origin>/apple-touch-icon.png`, then `https://www.google.com/s2/favicons?domain=<url>&sz=256`.

`webapp remove <name>` deletes that launcher and its icon. It leaves any desktop file whose `Exec` line was not written by `webapp add`.

Sign-in for these windows is Chromium's default profile. Zen remains the handler for ordinary links.

## Browser memory limit

`~/.local/bin/zen-browser` (package `xdg`) starts Zen inside a transient systemd scope with `MemoryMax=12G` and `MemorySwapMax=0`. A tab that leaks memory makes the kernel OOM killer act inside that scope, so only Zen is terminated and the session (Waybar, portals, D-Bus) is unaffected. `~/.local/share/applications/zen.desktop` overrides the system entry so links opened from other applications use the same wrapper. To verify, run `zen-browser` and read `memory.max` in the scope's cgroup under `/sys/fs/cgroup/`; the expected value is `12884901888`.

## Workspaces and monitors

Workspace rules bind workspace 1 to `eDP-1` (the laptop panel) and workspace 2 to `HDMI-A-1` (the external monitor). Each is the default workspace of its monitor. Other workspaces open on the monitor that is focused when they are created.

`workspace-compact.py` starts with Hyprland and keeps the occupied workspaces from 3 upward contiguous. After a window closes or moves, it moves the windows of higher workspaces down so no number is skipped (3, 5 becomes 3, 4). A monitor that was showing a renumbered workspace follows it. Workspaces 1 and 2 are never renumbered.

## Bar

Waybar is a vertical island on the left edge, 48 px wide with `radius_popup` (8) corners, floating `bar_margin` (12) from the screen. It has three sections: workspaces at the top, the clock (hours over minutes) in the middle, and the status cluster at the bottom. Windows tile in the remaining area.

Hyprland has no minimize state. Super+H moves the active window to the special workspace `minimized`. Super+Shift+H shows that workspace over the current one. Super+Shift+1 … Super+Shift+0 moves a window back to a regular workspace. Applications that close to the tray keep running and stay reachable through the tray icon. The active workspace is marked by a 3 px bar in the theme accent on its left side, with no fill and no glow.

The bar shows icons from Symbols Nerd Font. Names, percentages, and titles appear in the tooltip. The clock shows only the time, in EB Garamond. Its tooltip is Waybar's calendar: month and days in `fg`, weekdays in `muted`, week numbers in `faint`, today in the bright accent. Pango markup cannot read GTK colors, so `apply-theme` writes these colors to `calendar.jsonc`, which `config.jsonc` includes. Scroll moves the month. Right click switches between month and year.

Each occupied workspace shows the focused window's icon. Inactive workspaces are drawn at 55% opacity and become opaque on hover. An urgent workspace uses the bright accent. Empty workspaces stay hidden.

The status cluster, from top to bottom, has three groups (Waybar `group/*` modules): apps (tray, media), connections (CPU, memory, Bluetooth, network, volume), and energy (battery, power). Groups have no background. A 1 px line in the `line` color, inset 12 px from the bar edges, separates them. Groups are 12 px apart. Status icons use the `muted` color and turn `fg` on hover.

- Tray shows StatusNotifierItem icons (Steam, Discord and similar) at 16 px. Left click activates the application. Right click opens its menu. `apply-theme` writes the tray settings to `tray.jsonc`, which `config.jsonc` includes, and draws Steam as a monochrome glyph in `fg` (`tray-steam.svg`, from `fa-steam_symbol` in Symbols Nerd Font). Waybar 0.16 loads custom tray icons only from absolute paths, which is why the path is generated. Other applications show their own icon.
- Tray menus and the power menu are GTK menus built by Waybar. Applications send only the items (DBusMenu), so `style.css` sets their look: `surface` background, 1 px `line` border, 8 px corners on a transparent popup window, 4 px of inner padding, items with 6 px corners and an `overlay` hover, separators in `line`, submenu arrows in `muted`, and disabled items in `faint`.
- Media shows play or pause. The tooltip is the artist and the title. Left click toggles playback through `playerctl`. Right click skips to the next track. The module is absent when no player is running. Paused media uses the muted color.
- CPU and memory are hidden below 70%. From 70 they show an icon in the warning color, from 90 in the danger color. The tooltip is the percentage.
- Wi-Fi shows signal strength. Ethernet and a disconnected radio use their own icons. The tooltip is the network name. Click opens the Wi-Fi popup.
- Bluetooth shows one icon. The tooltip lists the connected device. Off and disabled use the faint color. Click opens `bluetui` in Kitty.
- Volume shows a level icon, or a mute icon in steel. The tooltip is the percentage. Scroll changes the volume. Click opens the volume popup.
- Battery shows a level icon. The tooltip is the capacity and the remaining time. Charging uses a charging icon and no color change. Warning starts at 30 and critical at 15.
- Power is a power icon in `muted` that takes the bright accent on hover. It offers Lock (`hyprlock`), Restart, and Power off.

The Wi-Fi popup is 310 px wide. The title "Wi-Fi" sits beside the radio switch, with a caption below it (`N networks available`, or `Off`, `Scanning...`, `Connecting to <name>...`). Networks are rows, sorted by signal. Each row shows the signal icon, a lock when the network is secured, the name, and an action button with 4 px corners. The connected row has an accent tint, a bold name, an accent signal icon, and an action that disconnects when clicked. Any other row connects when clicked. Secured networks without a saved profile show the password field and the connect icon below the list. The error text appears only when needed. A full-width Rescan button in the `overlay` color with 6 px corners ends the panel. Rows fade in one after another. The panel namespace is `genos-popup`, which Hyprland blurs.

The volume popup is 310 px wide. The title "Sound" has a caption with the default output and its volume. Output and Input sections follow, divided by a thin line. Each section has a mute icon, a slider with a `muted` fill and a percentage label, and a list of devices. Device names drop the repeated hardware prefix (for example `HDMI 1 · C24F390`), and the tooltip shows the full name. Each row has an icon by type (headphones, monitor, microphone, speaker). The default device has an accent tint, a bold name, an accent icon, and a check. Any other row becomes the default when clicked. Rows fade in one after another when the device list changes.

The clock popup keeps the time, the date, and the calendar.

## Popups

The clock, Wi-Fi and volume popups open beside the bar, 76 px from the left edge, on the monitor under the cursor. A popup opened from the upper half of the screen grows downward from the cursor. One opened from the lower half grows upward. Each slides 12 px out of the bar while fading in over 180 ms (`popup.h`). Panels have 8 px corners, a 1 px `line` border, and a soft shadow. Inside popups the accent marks only the current item (connected network, default device, today), the radio switch when on, and keyboard focus. Tooltips use a `line` border.

## On-screen display

`~/.config/hypr/osd` changes volume or brightness and sends a Mako notification with the app name `genos-osd` and a `value` hint. Mako draws it at the bottom center, 260 px wide, as an accent title over a progress fill in the accent color. Each change replaces the previous slip and closes after 1.2 seconds. Brightness is written through logind (`busctl ... SetBrightness`), so no extra package or udev rule is needed.

## Notifications

Mako draws a slip at the top right, 200 px wide and at most 36 px tall. The title is the bright accent, the body is faint, and both sit on one line. The frame is a 1 px line in the surface line color. Every corner uses `radius_popup`. The icon is 12 px. The slip closes after 5 seconds. A critical notification takes the bright border and stays until it is closed.

Left click runs the default action when the sending program defined one, then closes the card. A notification with no action only closes. Right click closes it.

## Lock screen

`hyprlock` shows the time in EB Garamond over a darkened, blurred screenshot and asks for the password.

## Look

Still wallpapers live in `~/.local/share/genos/wallpapers`. `swaybg` draws the file linked from `~/.local/state/genos/wallpaper`, scaled and cropped to fill each output. Super+W cycles forward. Super+Shift+W cycles backward. With no image, the desktop stays the abyss color. The login screen does not draw a wallpaper. See `docs/wallpaper.md`.

The theme uses one accent hue per variant. Surfaces, overlays, and lines are neutrals (`<variant>_bg`, `_surface`, `_overlay`, `_line`). Blood and eclipse tint them with the accent hue. Verdigris tints them with the shadow hue of its wallpaper (olive, about 56°), so the surfaces match the image and the accent matches its teal highlight. Gold appears only for warnings. The theme is defined in `home/theme/.config/genos/palette.conf`. `variant=blood` uses crimson for focus. `variant=eclipse` uses violet. `variant=verdigris` uses oxidized teal. `home/theme/.config/genos/variants.conf` maps each wallpaper file name to a variant. `wallpaper` runs `set-variant` on every change and at login, which rewrites `variant` in `palette.conf`, regenerates the theme, and reloads Hyprland, Waybar, and Mako. Run `set-variant <name>` to force a variant until the next wallpaper change. A wallpaper missing from `variants.conf` keeps the current variant. Run `apply-theme`, then `hyprctl reload`. `apply-theme` writes `colors.lua` for Hyprland and `colors.conf` for hyprlock. UI type is Inter, the lock clock is EB Garamond, and GTK prefers the dark theme. `apply-theme` writes Kitty `colors.conf` (background, foreground, cursor, selection) and `opacity.conf`.

Kitty pastes the clipboard with Ctrl+Shift+V and Shift+Insert (remapped from the default primary selection). Ctrl+V is not bound, so terminal programs receive it. Kitty sets `copy_on_select clipboard`. Selecting text with the mouse writes to both the primary selection and the clipboard, so Ctrl+Shift+V pastes the latest selection. Without it, a selection reaches only the primary selection (middle click) and Ctrl+Shift+V pastes an older clipboard entry. On Wayland the source window owns the clipboard, so its content is lost when that window closes. `wl-clip-persist --clipboard regular` starts with Hyprland and keeps a copy of the clipboard after the source closes. It keeps no history.

The window border and the launcher border use the bright accent. The power icon takes it on hover. Fills that carry foreground text keep the darker accent. Blur brightness is 1. `blur_vibrancy` keeps saturation in the glass.

Geometry follows one scale, declared in `palette.conf` and mirrored by hand in the Waybar CSS because GTK CSS has no length variables. Corners: 4 px for controls (buttons, entries, tooltips, calendar days), `radius_window` (6) for windows, list rows and menu items, `radius_popup` (8) for the bar, popups, menus and notifications. Only the switch and the volume slider keep fully round shapes. Spacing uses 2, 4, 8, 12, 16 and 24 px. Every border is 1 px (`border=1`), including the window border. Windows cast a shadow (`shadow_range`, `shadow_alpha`). The active border is a gradient from the bright accent to the dim accent. The bar's workspace marker has square corners.

`~/.config/genos/opacity-mode` switches `opacity_mode` between `transparent` and `opaque`, regenerates the theme, and reloads Hyprland, Waybar, and Mako. Opaque mode turns blur off.
