# Crappy — The Useless Messenger

A cross-platform desktop assistant that randomly pops up with unhelpful advice, rendered entirely with vector graphics. Think of it as the spiritual successor to Microsoft Clippy.

## Features

- **Floating paperclip character** drawn with PyQt6's QPainter (no images needed)
- **Random popups** every 1–10 minutes with useless wisdom
- **Animations**: eye blinking, arm waving
- **Cross-platform**: Linux (X11 + Wayland via XWayland) and macOS
- **System tray icon** with "Show Now" and "Quit" options
- **Fade in/out** transitions
- **Click to dismiss** or auto-dismisses after 15 seconds
- **Graceful exit**: Press Ctrl+C to quit
- **Easy installation**: Run `./install.sh` to set up system integration
- **Desktop integration**: SVG icon, `.desktop` file, application menu support

## Requirements

- Python 3.14+
- PyQt6 (`pip install PyQt6`)

## Installation & Running

### Automated Install (Recommended)

```bash
cd ~/workspace/personal/crappy
./install.sh
```

This will:
- Install PyQt6 dependencies
- Create a `crappy` command in `~/.local/bin`
- Register the app in your applications menu (Linux)
- Set up the icon

Then simply run:
```bash
crappy
```

### Quick Start (Manual)

```bash
cd ~/workspace/personal/crappy
pip install pyqt6
python3 crappy.py
```

### Run in Background (Linux)

```bash
nohup python3 crappy.py &
```

### Run as Systemd User Service (Linux)

Create `~/.config/systemd/user/crappy.service`:

```ini
[Unit]
Description=Crappy - The Useless Messenger

[Service]
ExecStart=/usr/bin/python3 /home/your-user/workspace/personal/crappy/crappy.py
Restart=on-failure
Environment=DISPLAY=:0

[Install]
WantedBy=default.target
```

Then:
```bash
systemctl --user daemon-reload
systemctl --user start crappy
systemctl --user enable crappy
```

### Packaging as Standalone Binary

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole crappy.py
```

On macOS, to add proper Dock suppression:
```bash
pyinstaller --onefile --noconsole \
    --osx-bundle-identifier com.example.crappy \
    crappy.py

# Edit dist/crappy.app/Contents/Info.plist and add:
# <key>LSUIElement</key><true/>
```

## Configuration

Edit the `MESSAGES` list in `crappy.py` to customize Crappy's wisdom. Current messages are intentionally useless and self-aware.

## Behavior

1. Starts with a 2-second delay on launch
2. Shows Crappy with a random message on your active window
3. Fades in over 300ms
4. Auto-dismisses after 15 seconds (or click anywhere on Crappy to dismiss early)
5. After dismiss, waits 1–10 minutes randomly before showing again
6. System tray icon available (right-click for "Show Now" or "Quit")
7. Press **Ctrl+C** in the terminal to exit gracefully

## Platform Notes

### Linux (X11)
- Window uses `X11BypassWindowManagerHint` for reliable always-on-top behavior
- Transparent background via ARGB visual
- Works best on Wayland via XWayland (auto-enabled by Crappy)

### macOS
- Window type `Tool` suppresses Dock icon
- No drop shadow on shaped window
- Menu bar tray icon (native macOS integration)

## Architecture

- **CrappyWidget**: Main window with QPainter rendering, animations, and user input
- **Scheduler**: Random-interval QTimer that triggers popups
- **TrayManager**: System tray icon and context menu
- Single file: ~380 lines of Python

## Known Limitations

- Wayland on Linux requires forcing XWayland via `QT_QPA_PLATFORM=xcb` (done automatically)
- System tray on GNOME may require `libayatana-appindicator` or equivalent

## License

Public domain. Do with it as you please.
