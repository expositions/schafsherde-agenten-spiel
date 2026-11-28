# Schafsherde – Auf die Alm

Ein kleines Hütespiel, in dem nicht Regeln, sondern Agenten die Tiere steuern.

- **Jedes Schaf ist ein eigener Haiku-Agent.** Es sieht, wo die Alm liegt, wie nah der nächste Hund ist und wer neben ihm steht. Dann entscheidet es: grasen, wandern, der Gruppe folgen, fliehen, zur Alm laufen oder bocken.
- **Schafe reden miteinander**, wenn sie sich nahe sind. Was eins sagt, hören nur die Nachbarn in Rufweite, und das fließt in deren nächste Entscheidung ein.
- **Rabe, das schwarze Schaf**, ist störrischer als der Rest und versucht, andere zum Ausbüxen zu überreden.
- **Drei Hütehunde (Rex, Luna, Bello) sind ebenfalls Agenten.** Sie verstehen deine Befehle in normaler Sprache, funken sich gegenseitig an und teilen die Arbeit auf. Rex plant zuerst, Luna und Bello stimmen sich danach mit seinem Plan ab.
- **Einstellbar:** 3 bis 20 Schafe, Sturheit, Kommunikation und Eigenständigkeit.

Ziel: alle Schafe auf die Alm oben rechts.

## Die KI ist dein Claude Code

Das Spiel braucht keinen API-Schlüssel. Der kleine Spielserver ruft für jeden Agenten-Zug das lokal angemeldete Claude Code auf (`claude -p --model haiku`), ohne Werkzeuge und ohne Sitzungsspeicher. Die Aufrufe zählen zu deinem normalen Claude-Kontingent.

Wer lieber direkt über die API geht, startet mit `SCHAF_KI=api` und gesetztem `ANTHROPIC_API_KEY`. Ohne beides läuft ein einfacher Regelmodus.

## Installation als Claude-Code-Plugin

In Claude Code:

```
/plugin marketplace add expositions/schafsherde-agenten-spiel
/plugin install schafsherde@schafsherde
```

Danach startet `/schafsherde` den Spielserver und öffnet das Spiel im Browser. Weitere Aufrufe:

| Befehl | Wirkung |
|---|---|
| `/schafsherde` | Spiel mit Claude Code als KI starten |
| `/schafsherde parallel 10` | mehr Agenten gleichzeitig denken lassen |
| `/schafsherde regelmodus` | ohne KI spielen |
| `/schafsherde api` | über die Anthropic-API statt Claude Code |
| `/schafsherde stopp` | Spielserver beenden |

## Ohne Plugin starten

```bash
python3 plugin/spiel/server.py
```

Dann die angezeigte Adresse öffnen (Standard `http://localhost:8777`, bei belegtem Port der nächste freie).

Voraussetzungen: Python 3.9 oder neuer (nur Standardbibliothek) und eine angemeldete [Claude-Code](https://claude.com/claude-code)-CLI.

| Umgebungsvariable | Standard | Bedeutung |
|---|---|---|
| `SCHAF_KI` | `auto` | `claude`, `api`, `aus` oder `auto` (Claude Code, sonst API, sonst Regelmodus) |
| `SCHAF_PARALLEL` | `6` | gleichzeitige Agenten-Aufrufe |
| `SCHAF_MODELL` | `haiku` | Modell für die Agenten |
| `PORT` | `8777` | erster Port, der probiert wird |

## Spielen

- Rechts tippst du Befehle an die Hunde, zum Beispiel „Rex, hol das schwarze Schaf, ihr anderen treibt von hinten“. Die Schnellbefehle darunter gehen auch.
- Mit den Tasten **1**, **2** und **3** wählst du einen Hund. Ein Klick auf die Wiese schickt ihn dorthin.
- **Sturheit**: wie wenig sich die Schafe von Hunden beeindrucken lassen und wie oft sie bocken.
- **Kommunikation**: wie weit Schafe einander hören und wie gesprächig sie sind.
- **Eigenständigkeit**: eigene Absicht gegen Herdentrieb, und wie oft ein Schaf neu nachdenkt.

## So funktioniert es

Bewegung, Ausweichen vor Hunden und Herdenzusammenhalt rechnet die Seite selbst, 60-mal pro Sekunde. Die Agenten entscheiden die Absicht dahinter: Ein Schaf sagt etwa „bocken“ oder „zur Alm“, ein Hund wählt „Hauptgruppe treiben“, „Schaf Nr. 4 holen“ oder „zu Punkt x/y laufen“. Ein Schaf denkt alle paar Sekunden neu nach, die Hunde nach jedem Befehl und sonst etwa alle zehn Sekunden.

```
Browser (plugin/spiel/index.html)  ──POST /api/llm──▶  plugin/spiel/server.py  ──▶  claude -p --model haiku
```

## Lizenz

MIT, siehe [LICENSE](LICENSE).
