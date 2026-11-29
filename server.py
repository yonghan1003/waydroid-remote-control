#!/usr/bin/env python3
"""Simple LAN remote for Waydroid Android TV. Run as root via start.sh."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, os, subprocess, socket

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("REMOTE_PORT", "8765"))
WAYDROID = ["waydroid", "shell", "--"]
KEYS = {
    "up": "19", "down": "20", "left": "21", "right": "22",
    "ok": "23", "enter": "66", "back": "4", "home": "3",
    "menu": "82", "volume_up": "24", "volume_down": "25",
    "mute": "164", "play_pause": "85", "backspace": "67",
}

def android(args):
    return subprocess.run(WAYDROID + args, capture_output=True, text=True, timeout=8)

def status():
    try:
        p = android(["getprop", "sys.boot_completed"])
        ready = p.returncode == 0 and p.stdout.strip() == "1"
        return {"connected": ready, "detail": p.stdout.strip() or p.stderr.strip()}
    except Exception as e:
        return {"connected": False, "detail": str(e)}

class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/api/status":
            return self.send_json(200, status())
        if self.path in ("/", "/index.html"):
            data = (ROOT / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        self.send_error(404)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 5000:
                return self.send_json(413, {"ok": False, "error": "Request too large"})
            body = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/api/action":
                key = body.get("key")
                if key not in KEYS:
                    return self.send_json(400, {"ok": False, "error": "Unknown button"})
                p = android(["input", "keyevent", KEYS[key]])
            elif self.path == "/api/longpress":
                key = body.get("key")
                if key != "ok":
                    return self.send_json(400, {"ok": False, "error": "Long press is only enabled for OK"})
                p = android(["input", "keyevent", "--longpress", KEYS[key]])
            elif self.path == "/api/text":
                value = str(body.get("text", ""))
                if len(value) > 1000:
                    return self.send_json(400, {"ok": False, "error": "Text too long"})
                value = value.replace("\\", "\\\\").replace("%", "\\%").replace(" ", "%s")
                p = android(["input", "text", value])
            else:
                return self.send_json(404, {"ok": False, "error": "Unknown endpoint"})
            if p.returncode:
                return self.send_json(503, {"ok": False, "error": (p.stderr or p.stdout).strip() or "Waydroid command failed"})
            return self.send_json(200, {"ok": True})
        except subprocess.TimeoutExpired:
            return self.send_json(504, {"ok": False, "error": "Waydroid timed out"})
        except Exception as e:
            return self.send_json(400, {"ok": False, "error": str(e)})

    def log_message(self, fmt, *args):
        print("[remote] " + fmt % args)

def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 80))
        return s.getsockname()[0]
    except Exception:
        return "YOUR-CACHYOS-IP"
    finally:
        s.close()

if __name__ == "__main__":
    print("Waydroid TV Remote")
    print(f"Open on your iPhone: http://{lan_ip()}:{PORT}")
    print("Keep this terminal open. Press Ctrl+C to stop.")
    print("Waydroid status:", status())
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
