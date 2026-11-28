---
name: schafsherde
description: "Startet das Hütespiel „Auf die Alm“: Jedes Schaf und jeder der drei Hütehunde ist ein eigener Haiku-Agent, gedacht wird über das angemeldete Claude Code. Nutzen, wenn jemand das Schafsherden-Spiel spielen, starten oder stoppen will."
argument-hint: "optional: api | regelmodus | stopp | parallel 8"
allowed-tools:
  - Bash
---

# Schafsherde – Auf die Alm

Du startest nur das Spiel. Die Schafe und Hunde denken selbst: Der Spielserver ruft für jeden Agenten-Zug `claude -p --model haiku` auf, also das Claude Code, das hier angemeldet ist.

Wunsch des Nutzers: $ARGUMENTS

## Starten

1. Baue den Befehl. Grundform:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/spiel/server.py"
   ```

   Setze davor Umgebungsvariablen nur, wenn der Wunsch es verlangt:
   - „api“ → `SCHAF_KI=api` (braucht `ANTHROPIC_API_KEY` in der Umgebung; frag nie nach dem Schlüssel)
   - „regelmodus“, „ohne KI“, „offline“ → `SCHAF_KI=aus`
   - „parallel N“ oder „schneller“ → `SCHAF_PARALLEL=N` (Standard 6, „schneller“ = 10)
   - ein Port → `PORT=N`

2. Starte ihn mit dem Bash-Werkzeug **im Hintergrund** (`run_in_background: true`).
3. Lies die erste Ausgabezeile. Sie lautet `Schafsherde läuft auf http://localhost:PORT · KI: …`. Kommt sie nach ein paar Sekunden nicht, lies die Ausgabe auf Fehler und sag sie dem Nutzer.
4. Öffne die Adresse im Browser (macOS: `open <adresse>`, Linux: `xdg-open <adresse>`). Gibt es dafür kein Werkzeug, nenne die Adresse.
5. Antworte in zwei bis drei Sätzen: Adresse, welche KI läuft, und wie man spielt: Rechts Befehle an Rex, Luna und Bello tippen. Mit den Tasten 1–3 einen Hund wählen und auf die Wiese klicken. Die Regler stellen Sturheit, Kommunikation und Eigenständigkeit der Schafe ein, die Herde hat 3 bis 20 Schafe, eins davon ist schwarz.

## Stoppen

Wünscht der Nutzer „stopp“, beende den Hintergrundprozess, den du gestartet hast. Kennst du ihn nicht mehr, beende alle Spielserver mit `pkill -f "${CLAUDE_PLUGIN_ROOT}/spiel/server.py"` und sag das so.

## Hinweis zum Verbrauch

Jeder Agenten-Zug ist ein kurzer Haiku-Aufruf aus dem Claude-Kontingent des Nutzers. Bei 20 Schafen sind das einige Aufrufe pro Minute und Schaf. Erwähne das nur, wenn der Nutzer nach Kosten oder Verbrauch fragt.
