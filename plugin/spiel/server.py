#!/usr/bin/env python3
"""Server für das Schafsherden-Spiel „Auf die Alm“.

Liefert die Spielseite aus und beantwortet die Denk-Anfragen der Schaf- und
Hunde-Agenten. Jede Anfrage ist ein eigener, kurzer Haiku-Aufruf.

KI-Anbindung (Umgebungsvariable SCHAF_KI, Standard „auto“):
  claude  – über das lokal angemeldete Claude Code (`claude -p --model haiku`).
            Kein API-Schlüssel nötig, es zählt dein normales Claude-Kontingent.
  api     – direkt über die Anthropic-API mit ANTHROPIC_API_KEY.
  aus     – Regelmodus ohne KI.
  auto    – claude, wenn die Claude-Code-CLI da ist, sonst api, sonst aus.

Weitere Variablen: PORT (Standard 8777, sonst nächster freier Port),
SCHAF_PARALLEL (gleichzeitige Agenten-Aufrufe, Standard 6),
SCHAF_MODELL (Standard „haiku“ für Claude Code, „claude-haiku-5-5“ für die API).

Start:  python3 server.py
"""
import json
import os
import shutil
import subprocess
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HIER = Path(__file__).resolve().parent
PARALLEL = max(1, int(os.environ.get("SCHAF_PARALLEL", "6")))
SPERRE = threading.BoundedSemaphore(PARALLEL)
LEERER_ORDNER = tempfile.mkdtemp(prefix="schafsherde-")  # kein CLAUDE.md, keine Projektdateien


def api_schluessel():
    return os.environ.get("ANTHROPIC_API_KEY", "").strip()


def waehle_ki():
    wunsch = os.environ.get("SCHAF_KI", "auto").lower()
    claude = shutil.which("claude")
    if wunsch == "claude" or (wunsch == "auto" and claude):
        return ("claude", claude) if claude else ("aus", None)
    if wunsch == "api" or (wunsch == "auto" and api_schluessel()):
        return ("api", None) if api_schluessel() else ("aus", None)
    return ("aus", None)


KI, CLAUDE_BIN = waehle_ki()
MODELL = os.environ.get("SCHAF_MODELL") or ("haiku" if KI == "claude" else "claude-haiku-5-5")


def frage_claude_code(system, prompt):
    """Ein Agenten-Zug über die Claude-Code-CLI, ohne Werkzeuge und ohne Sitzungsspeicher."""
    umgebung = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE")}
    befehl = [
        CLAUDE_BIN, "-p",
        "--model", MODELL,
        "--effort", "low",
        "--system-prompt", system,
        "--tools", "",
        "--strict-mcp-config",
        "--setting-sources", "",
        "--no-session-persistence",
        "--output-format", "json",
    ]
    lauf = subprocess.run(befehl, input=prompt, capture_output=True, text=True,
                          timeout=90, cwd=LEERER_ORDNER, env=umgebung)
    try:
        daten = json.loads(lauf.stdout)
    except json.JSONDecodeError:
        raise RuntimeError((lauf.stderr or lauf.stdout or "keine Antwort").strip()[:300])
    if daten.get("is_error"):
        raise RuntimeError(str(daten.get("result", "Fehler"))[:300])
    return daten.get("result", "")


def frage_api(system, prompt, max_tokens):
    nutzlast = {
        "model": MODELL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(nutzlast).encode(),
        headers={"x-api-key": api_schluessel(), "anthropic-version": "2023-06-01",
                 "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            daten = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"API {e.code}: {e.read()[:200].decode(errors='ignore')}")
    return "".join(b.get("text", "") for b in daten.get("content", []))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(HIER), **kw)

    def log_message(self, fmt, *args):
        pass

    def antwort(self, code, daten):
        body = json.dumps(daten).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            return self.antwort(200, {"ki": KI != "aus", "art": KI, "modell": MODELL, "parallel": PARALLEL})
        if self.path in ("/", ""):
            self.path = "/index.html"
        if self.path.split("?")[0] != "/index.html":
            return self.antwort(404, {})
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/llm":
            return self.antwort(404, {"fehler": "unbekannt"})
        if KI == "aus":
            return self.antwort(503, {"fehler": "KI ist aus"})
        laenge = int(self.headers.get("Content-Length", 0))
        anfrage = json.loads(self.rfile.read(laenge) or b"{}")
        system = str(anfrage.get("system", ""))
        prompt = str(anfrage.get("prompt", ""))
        max_tokens = min(int(anfrage.get("max_tokens", 200)), 400)
        try:
            with SPERRE:
                text = frage_claude_code(system, prompt) if KI == "claude" else frage_api(system, prompt, max_tokens)
            return self.antwort(200, {"text": text})
        except Exception as e:
            return self.antwort(502, {"fehler": str(e)})


def starte():
    port = int(os.environ.get("PORT", "8777"))
    for versuch in range(port, port + 30):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", versuch), Handler)
        except OSError:
            continue
        art = {"claude": f"Claude Code ({MODELL})", "api": f"Anthropic-API ({MODELL})", "aus": "aus – Regelmodus"}[KI]
        print(f"Schafsherde läuft auf http://localhost:{versuch}  ·  KI: {art}  ·  {PARALLEL} Agenten gleichzeitig", flush=True)
        server.serve_forever()
        return
    raise SystemExit(f"Kein freier Port zwischen {port} und {port + 29}.")


if __name__ == "__main__":
    starte()
