---
name: coding-workflow
description: "Use when coding a repo: plan, Codex build, review, PR."
version: 1.0.0
author: Hermes Agent (Julian)
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [coding, codex, delegation, review, planning, workflow]
    related_skills: [codex, requesting-code-review, test-driven-development, plan, github]
---

# Coding-Workflow: Supervisor + Codex + unabhängiges Review

## When to Use

Immer laden, sobald Julian Code an einem Repo schreiben oder ändern will — feature, bugfix,
refactor, Portierung, Aufräumen — egal in welcher Session und egal in welcher Sprache.
Sätze wie „bau mir X in <repo>“, „fix das in <repo>“, „das Projekt braucht Y“ sind der Trigger.
Nicht laden für reine Lese-/Erklärfragen ohne Änderung.

Gilt für jede Code-Arbeit an einem Repo. Zielqualität: Plan vor Code,
frischer Kontext für die Umsetzung, **kein Agent bewertet seine eigene Arbeit**.

## Rollen

- **Supervisor = diese Chat-Session.** Plant, fragt, friert ein, startet Läufe,
  sammelt Ergebnisse ein, öffnet den PR. Schreibt selbst keinen Feature-Code.
- **Implementer = Codex CLI** (`codex exec`), ein Lauf pro Task, eigener Git-Worktree,
  sieht **nur** Plan-Datei + Repo — nie den Chat-Verlauf.
- **Reviewer = frischer Kontext mit anderem Modellhaus** als der Implementer.
  Erste Wahl: `delegate_task`-Subagent (läuft auf dem Hermes-Modell, nicht GPT).
  Zweitmeinung bei heiklen Diffs: `codex exec -m <anderes Modell>` oder `codex review`,
  bzw. ein gespawnter Hermes-Prozess mit explizitem Modell:
  `hermes chat -q "<review-prompt>" -Q -m <modell> --provider <provider>`.

## Phase 0 — Vorgespräch: fragen ist billiger als raten

Julian will **mehr** Fragen, nicht weniger. Nie stillschweigend annehmen, aber bündeln
(eine Nachricht mit den 2–4 entscheidenden Punkten statt fünf Einzelnachfragen).

1. Repo + Pfad, Ziel in einem Satz, **Definition of Done** (was muss danach messbar funktionieren?).
2. Test-/Build-Kommando: selbst ermitteln (`make test`, `pytest`, `gradle test`, `npm test`),
   dann bestätigen lassen. Baseline vorher messen (wie viele Tests sind jetzt grün/rot).
3. Nicht-Ziele ausdrücklich festhalten (was wird *nicht* angefasst) und erlaubte Verhaltensänderungen.
4. Projektregeln: `AGENTS.md` / `.hermes.md` / `CLAUDE.md` vorhanden? Wenn nein: Entwurf aus
   README/Build-Dateien ableiten, **zeigen**, nicht heimlich anlegen.
5. Umfang/Zeitbudget: ein Abend oder mehrtägig? Danach richtet sich Worktree- vs. Branch-Strategie.

Kurz zusammenfassen, bestätigen lassen, dann Phase 1.

## Phase 1 — Planungsrunden mit Fragenschleife

Plan als Prosa im Chat, mehrere Runden, Rückfragen ausdrücklich einladen.
Ergebnis nach `.hermes/plans/<slug>.md` (Vorlage: `templates/plan.md`): Ziel, DoD, Nicht-Ziele,
betroffene Dateien, Schrittliste, Testplan, Risiken.

### Rückfragen aus einem laufenden Codex-Lauf hereinholen

Ein headless Lauf bekommt die Anweisung: **„Wenn etwas entscheidend unklar ist: NICHT raten.
Stelle die Fragen an den Anfang der Endnachricht — je Frage die Optionen mit Vor-/Nachteilen,
betroffene Dateien, und was du ohne Antwort annehmen würdest.“**

Zwei Wege, je nach Phase:

- **Live-Relay (Standard in der Planungs-/Explorationsphase):** Codex interaktiv in tmux,
  Pane pollen, sobald eine Frage im Pane steht: Frage wörtlich an Julian im Chat, Antwort per
  `tmux send-keys` zurück in dieselbe Session. Der Lauf behält seinen Kontext.
  ```
  tmux new-session -d -s codex-<slug> -x 140 -y 40
  tmux send-keys -t codex-<slug> 'cd <worktree> && codex -s workspace-write' Enter
  tmux capture-pane -t codex-<slug> -p -S -40      # auf Frage/„❯“ prüfen
  tmux send-keys -t codex-<slug> '<antwort>' Enter
  ```
- **Post-hoc (headless, für Review- und Fix-Läufe):** Lauf endet mit Fragenliste → Fragen an
  Julian → Antworten in den Folge-Lauf. **Kontext bleibt erhalten**, weil Codex Sessions kennt:
  `codex exec resume --last "<antworten>"` (bzw. `resume <session-id>`).

Regel: Eine Frage, deren Antwort den Plan ändert, wird gestellt — auch mitten im Lauf.
Nur kosmetische Entscheidungen entscheidet der Lauf selbst und berichtet sie.

## Phase 2 — Freeze und Implementierung

1. **Freeze:** „Fahrplan steht: <kurz>. Soll ich starten?“ — explizites Go abwarten
   (außer Julian hat vorher „durchziehen“ gesagt, siehe unten).
2. `git status` muss clean sein; sonst fragen. Worktree:
   `git worktree add <pfad>-<slug> -b feat/<slug> main`
   (alternativ `codex exec --worktree` bzw. `hermes chat --worktree` und den Pfad aus der Ausgabe nehmen).
3. Lauf starten:
   ```
   codex exec --sandbox workspace-write -C <worktree> "$(cat .hermes/plans/<slug>.md)"
   ```
   Laufzeit > ~10 min oder unbekannt → `background=true, notify=true` und später Ergebnis einsammeln.
   Interaktiv (Live-Relay) stattdessen die tmux-Variante aus Phase 1.
4. **Gateway-Kontext-Caveat:** Läuft der Aufruf aus einer Hermes-Service-Session und bubblewrap
   scheitert (`setting up uid map: Permission denied`, `loopback: Failed RTM_NEWADDR`), dann
   `codex exec --sandbox danger-full-access` — Sicherheit über Prozessgrenzen: enger Worktree,
   clean status vorher, enger Auftrag, Diff-Review **vor** jedem Commit.
5. Ein Commit pro abgeschlossenem Schritt (`wip: …`). Tests laufen im Lauf mit; Ausgabe einsammeln.
6. Zwischenstand berichten, max. 5 Zeilen: was fertig, was offen, Teststand.

## Phase 3 — Unabhängiges Review

Skill `requesting-code-review` laden und fahren. Kernpunkte:

1. Static-Scan nur auf added lines (Secrets, `eval`/`exec`, `shell=True`, SQL-Formatierung, `pickle.loads`).
2. Baseline-Tests **vor** den Änderungen messen, sonst zählt jeder Altschaden als Regression.
3. Reviewer-Subagent (`delegate_task`) bekommt **nur** Diff + Scan + Testausgabe, kein Chatkontext,
   und antwortet fail-closed in JSON: `security_concerns`/`logic_errors` nicht leer ⇒ nicht bestanden.
4. Diff > 15.000 Zeichen: dateiweise reviewen.
5. **Anderes Modellhaus als der Implementer.** Codex (GPT-Familie) baut ⇒ Reviewer ist der
   Hermes-Subagent (hier DeepSeek) — richtig für den strukturierten Pflicht-Durchgang, aber ein
   Flash-Modell ist bei subtiler Logik/Nebenläufigkeit die schwache Stelle. Deshalb: bei Auth, Geld,
   Persistenz, Nebenläufigkeit, Sicherheit oder >300 Zeilen Diff **eskalieren** — zweiter Review über
   `hermes chat -q "<review-prompt>" -Q -m <starkes Nicht-GPT-Modell> --provider <provider>`
   oder `codex review --base origin/main` als Gegenprobe.
6. Verdikt im Klartext an Julian: gefundene Punkte, Schweregrad, Verdikt, Restrisiko.

## Phase 4 — Fix-Loop (max. 2 Runden)

- Fix-Agent = **dritter** Kontext (nicht Implementer, nicht Reviewer), bekommt nur die Findings + Diff:
  „Fixe genau diese Punkte. Nichts umbauen, nichts ergänzen, keine Features.“
- Danach Phase 3 komplett erneut. Nach 2 erfolglosen Runden: stoppen, Restpunkte vorlegen,
  `git stash` / `git reset` als Ausweg anbieten.

## Phase 5 — Abschluss

- Tests lokal laufen lassen, **Ergebnis berichten** (Anzahl, Vergleich mit Baseline) — nie behaupten,
  was nicht gelaufen ist. Nicht gelaufene Tests ausdrücklich als „nicht getestet“ benennen.
- Commit erst nach bestandenem Review: `[verified] <beschreibung>`. Dann PR:
  `gh pr create --repo <owner>/<repo> --head feat/<slug> --title "…" --body "…"`.
- Kein Push auf `main`, kein `--force` ohne ausdrückliche Rückfrage.
- CI beobachten (`gh pr checks --watch`); der GitHub-Issue-Wächter läuft bereits per Cron.
- Aufräumen: `git worktree remove <pfad>`, tmux-Sessions killen.

## „Durchziehen“

Nur bei ausdrücklichem Auftrag („zieh das durch“, „ohne Zwischenfragen“) laufen
Phase 2→5 ohne Zwischenstopp durch. Auch dann gilt: Plan-Fragen **vor** dem Start bündeln,
Review bleibt Pflicht, und bei irreversiblen Entscheidungen (Push, Löschen, Migration,
API-Bruch) wird weiter gefragt.

## Kapazität auf diesem Knoten (AGENT_HOST)

- 2 vCPU, 12 GB RAM. **Nicht vorab als zu langsam abtun** — kleine und mittlere Repos
  (Python, Java-Single-Modul, JS/TS) bauen in Minuten. Erst messen (Dauer des ersten Laufs
  im Bericht notieren), dann urteilen.
- Max. **2 gleichzeitige** Codex-Läufe; weitere Arbeit sequenzieren.
- Schwere Brocken (großer Rust-/Java-Multimodul-Build, ML-Training, GPU) auslagern: Julians
  Laptop per Tailnet, VPS oder CI — vorher fragen, statt den Knoten zu quälen.
- Cron taugt zum **Anstoßen** von Läufen, nicht für lange Läufe (3-Minuten-Hartgrenze pro Job).

## Pitfalls

- `delegate_task`-Kinder können **nicht** fragen (kein `clarify`, keine Rückfrage an den User) und
  ihre Session ist nicht dauerhaft: für lange Läufe `terminal(background=true, notify=true)`
  oder tmux statt Subagent.
- Subagent-Ergebnisse sind Selbstauskünfte: „Tests grün“ selbst nachprüfen (`git status`, Testlauf),
  bevor es an Julian geht.
- `codex` interaktiv braucht `pty=true` bzw. tmux und ein Git-Repo; headless immer `-C <worktree>`.
- Plan-Datei ist der Übergabepunkt: keine Chat-Historie in den Lauf, sonst ist die Kontexttrennung weg.
- Erst AGENTS.md-Regeln prüfen, bevor Code entsteht — sie werden von Codex/Hermes automatisch geladen.
