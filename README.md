# Waydroid TV Remote

A simple web-based remote control for Android TV running inside [Waydroid](https://waydro.id/).

Control Waydroid from your iPhone, Android phone, tablet, or computer using a web browser. No dedicated mobile app is required.

The goal of this project is to provide a clean, simple remote with large buttons that anyone can use.

## Features

- **D-pad navigation** — Up, Down, Left, Right
- **OK / Select** — Tap to select
- **Long-press OK** — Hold to trigger Android's long-press action
- **Back and Home** — Quick navigation
- **Volume controls** — Volume Up, Volume Down, Mute
- **Media control** — Play / Pause
- **Click sound** — Audio feedback when pressing buttons
- **Connection status** — Shows whether Waydroid is ready
- **Mobile-friendly interface** — Designed for phone screens
- **No app installation required** — Works through a web browser

## Screenshots

<img width="405" height="835" alt="image" src="https://github.com/user-attachments/assets/fbbdfaa0-4c95-4d1e-8831-b37dc23acbc9" />

<!-- Add your remote screenshot here -->
<!-- ![Waydroid TV Remote](screenshots/remote.png) -->

## How It Works

The project uses a lightweight Python HTTP server to communicate with Waydroid.

```text
iPhone / Android / Computer
           |
           | Wi-Fi / LAN
           v
      Web Browser
           |
           v
      Python Server
           |
           v
    Waydroid Shell
           |
           v
     Android TV
```

The web interface sends button commands to the Python server. The server then executes Android key events through `waydroid shell`.

## Requirements

- Linux computer with Waydroid installed
- Android running inside Waydroid
- Python 3
- iPhone, Android phone, tablet, or computer
- Devices connected to the same local network

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yonghan1003/waydroid-tv-remote.git
```

Enter the project directory:

```bash
cd waydroid-tv-remote
```

### 2. Check Python

```bash
python3 --version
```

Python 3 is required.

### 3. Check Waydroid

Start Waydroid and make sure Android is running:

```bash
sudo waydroid session start
```

Check its status:

```bash
sudo waydroid status
```

Wait until the session and container are running.

### 4. Start the remote server

The server needs permission to execute Waydroid shell commands.

Start it with:

```bash
sudo python3 server.py
```

The terminal should display an address similar to:

```text
Waydroid TV Remote
Open on your iPhone: http://<your-server-ip>:8765
```

Keep the server running.

### 5. Open the remote

On your iPhone or another device:

1. Connect to the same Wi-Fi network as your Linux computer.
2. Open Safari, Chrome, or Brave.
3. Enter the address displayed by the server.

Example:

```text
http://<your-server-ip>:8765
```

You should now see the remote control interface.

## Button Controls

| Button | Function |
|---|---|
| Up | Move up |
| Down | Move down |
| Left | Move left |
| Right | Move right |
| OK | Select |
| Hold OK | Android long-press |
| Back | Go back |
| Home | Go to Android home |
| Volume + | Increase volume |
| Volume - | Decrease volume |
| Mute | Mute audio |
| Play / Pause | Control media playback |

### Long-press OK

Tap OK for normal selection.

Hold OK for approximately 0.55 seconds to send an Android long-press key event.

Some Android TV applications may not support long-press actions.

## Automatic Startup (Optional)

You can configure the remote server to start automatically when the computer boots, before anyone logs in.

The server needs root privileges to run Waydroid shell commands, so the simplest method is a systemd **system** service. It runs as root, so no `sudo` or sudoers rule is needed.

Create the service file:

```bash
sudo nano /etc/systemd/system/waydroid-tv-remote.service
```

Add the following configuration. Replace `YOUR-USERNAME` with your Linux username and update the project path if necessary.

```ini
[Unit]
Description=Waydroid TV Remote
After=network.target waydroid-container.service

[Service]
ExecStart=/usr/bin/python3 /home/YOUR-USERNAME/Documents/Waydroid-Remote/server.py
WorkingDirectory=/home/YOUR-USERNAME/Documents/Waydroid-Remote
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save with **Ctrl+O**, **Enter**, then exit with **Ctrl+X**.

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now waydroid-tv-remote.service
```

Check its status:

```bash
systemctl status waydroid-tv-remote.service
```

You should see `Active: active (running)`.

### Reboot test

```bash
sudo reboot
```

Then run the same status command again. It should be running without you doing anything.

One thing to watch: the script runs `waydroid shell`, which needs the Waydroid session to be up. If the service starts before Android has booted, the remote page may show "not ready" for a minute, and it will work once Android is running.

Restart it after updating the project:

```bash
sudo systemctl restart waydroid-tv-remote.service
```

**Note:** The service runs as root, so protect the project files from modification by untrusted users. The Waydroid session must also be running for the remote to control Android.

## Start Waydroid Automatically at Boot (Optional)

The remote needs Waydroid running. To have Android start by itself when the computer boots:

### 1. Make sure the container starts at boot

```bash
sudo systemctl enable waydroid-container
```

### 2. Log in automatically

In GNOME, go to **Settings → System → Users**, unlock, and turn on **Automatic Login**.

(On the SDDM login screen, use **System Settings → Login Screen → Behavior**.)

### 3. Start Waydroid at login

If you're on a Wayland session (Ubuntu or Plasma Wayland):

```bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/waydroid.desktop <<'EOF'
[Desktop Entry]
Type=Application
Name=Waydroid
Exec=sh -c "waydroid session start & sleep 20; waydroid show-full-ui"
EOF
```

## Troubleshooting

### Remote page cannot load

Check that the server is running:

```bash
sudo ss -lntp | grep 8765
```

Check your Linux computer's local IP:

```bash
hostname -I
```

Make sure both devices are on the same network and that your firewall allows connections to TCP port `8765`.

### Remote connects but buttons do not work

Check that Waydroid is running:

```bash
sudo waydroid status
```

Test an Android key event:

```bash
sudo waydroid shell -- input keyevent 23
```

This should send the OK / Select key.

### Long-press OK does not work

Test Android's long-press command directly:

```bash
sudo waydroid shell -- input keyevent --longpress 23
```

Some applications do not implement a long-press action for the selected item.

### Check the server logs

If using systemd:

```bash
journalctl -u waydroid-tv-remote.service -f
```

## Project Structure

```text
waydroid-tv-remote/
├── server.py
├── index.html
└── README.md
```

| File | Purpose |
|---|---|
| `server.py` | Python HTTP server and Android key event handling |
| `index.html` | Web-based remote control interface |
| `README.md` | Project documentation |

## API Endpoints

The Python server provides the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Load remote interface |
| GET | `/api/status` | Check Android status |
| POST | `/api/action` | Send a normal key event |
| POST | `/api/longpress` | Send an Android long-press |
| POST | `/api/text` | Send text input |

## Security Notes

- This project is designed for use on a trusted local network.
- The server listens on `0.0.0.0`, making it accessible to other devices on the network.
- There is currently no authentication or HTTPS.
- Do not expose port `8765` directly to the public internet.
- Restrict network access to trusted devices where possible.
- Keep the Python server and project files protected because the server runs Waydroid commands with elevated privileges.

## Tested Environment

- Linux with Waydroid
- Python 3
- iPhone web browser
- Local Wi-Fi network

## License

Choose a license for your project before publishing. For example, [MIT License](https://opensource.org/license/mit/).

---

**Made for a simpler Android TV experience.**
