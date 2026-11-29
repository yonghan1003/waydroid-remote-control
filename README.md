Long-press OK update

Replace BOTH index.html and server.py in your existing remote folder.
Do not change your systemd service or sudoers configuration.

Restart the existing user service:
systemctl --user restart waydroid-tv-remote.service

Refresh the remote page on the iPhone.
- Quick tap OK: normal select.
- Hold OK for about 0.55 seconds: sends Android `input keyevent --longpress 23`.

Optional direct test on CachyOS:
sudo waydroid shell -- input keyevent --longpress 23

Some Android TV apps do not implement a long-press action for the focused item.
