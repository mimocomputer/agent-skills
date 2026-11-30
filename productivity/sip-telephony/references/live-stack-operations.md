# Betriebs-Runbook: die laufende Telefon-Anlage auf diesem Host

Fuer jede Session gedacht, die einen *bereits aufgebauten* Stack bedienen, pruefen oder
anpassen soll — statt ihn neu zu planen. Alle Pfade relativ zu `$HERMES_HOME` (`~/.hermes`).
Zahlen/Nummern sind hier bewusst maskiert; echte Werte stehen nur in den `0600`-Dateien.

## 1. Inventar (was laeuft wo)

- **Asterisk 22.5.2** aus dem Distro-Paket (`asterisk`, `asterisk-modules`, `asterisk-dev`),
  Dienst `asterisk.service`, CLI `sudo asterisk -rx "<Befehl>"`.
- **PJSIP-Endpunkt `fo-endpoint`** registriert sich beim Anbieter (Trunk, UDP/5060).
  Pruefen: `sudo asterisk -rx "pjsip show registrations"` → muss `Registered` zeigen.
- **Brueckendienst `hermes-realtime-bridge`** (systemd *user*): `realtime_bridge.py`
  verbindet den Asterisk-AudioSocket-Kanal mit der OpenAI-Realtime-API.
  - Unit: `~/.config/systemd/user/hermes-realtime-bridge.service`
  - Code: `$HERMES_HOME/scripts/realtime_bridge.py` (live, massgeblich)
  - Konfiguration/Persona: `$HERMES_HOME/rt-bridge.env` (wird per `EnvironmentFile` gelesen)
  - Dumps: `/tmp/hermes_call/ai_reply.sln` (KI) und `ai_input.sln` (Anrufer), 16 kHz PCM
- **Zugangsdaten** (nie ausgeben, nie in den Chat): `$HERMES_HOME/sip.env` (SIP),
  `$HERMES_HOME/sip-targets.env` (`name=+E.164`-Ziele: `handy`, `backsim`, `fonial`),
  API-Schluessel in `$HERMES_HOME/.env`.
- **Dialplan-Generator:** `$HERMES_HOME/asterisk/gen_configs.py` → schreibt
  `extensions.conf` + `pjsip.conf`; installiert wird nach `/etc/asterisk/`.
- **Module:** AudioSocket-Module liegen in `/usr/lib/<arch>-linux-gnu/asterisk/modules/`;
  die Distro-Originale in `/root/asterisk-module-backup-22.5.2/` (Sicherung vor dem Ersatz).
- **Wiederaufbau der Breitband-Module (vollstaendig, offline):**
  `$HERMES_HOME/asterisk/wideband-audiosocket/` enthaelt `build.sh`, den Upstream-Tarball
  `asterisk22.tar.gz` und die gebauten `.so`-Dateien. `./build.sh` baut nur,
  `sudo ./build.sh --install` sichert die Originale, installiert und laedt die Module in
  Abhaengigkeitsreihenfolge neu. Kein Netzzugriff noetig.
- **Rohanalyse-Skripte** (Diagnose, nicht Dauerbetrieb): `$HERMES_HOME/scripts/`
  (`tone_test.py`, `tone_send.py`, `audiosocket_probe.py`, `as_test*.py`, `stt.py`,
  `stt_realtime_test.py`, `sip_announce.py`, `sip_invite_probe.py`, `fonial_probe.sh`).

## 2. Tagesbetrieb

```bash
# Bruecke: Status / Start / Stop / Log
systemctl --user is-active hermes-realtime-bridge
systemctl --user restart hermes-realtime-bridge     # nach Code- oder rt-bridge.env-Aenderung
journalctl --user -u hermes-realtime-bridge -f

# Registrierung + Kanaele
sudo asterisk -rx "pjsip show registrations"
sudo asterisk -rx "core show channels concise"      # leer = kein Gespraech

# Anruf ausloesen (Test; funktioniert zuverlaessig) — MIT Rufnummernanzeige
TARGET=$(grep -oP '^handy=\K.*' $HERMES_HOME/sip-targets.env | tr -d ' +')
sudo asterisk -rx "channel originate Local/${TARGET}@ai-out extension s@ai"

# Besser: Helfer mit individueller Begruessung (setzt rt-call.env und waehlt)
$HERMES_HOME/scripts/hermes_call.sh handy "Melde dich freundlich als Hermes."

# Auflegen / aufraeumen
sudo asterisk -rx "channel request hangup all"
```

Beobachten waehrend des Gespraechs:

- `sudo asterisk -rx "pjsip show channelstats"` → Codec + RX/TX-Pakete; gesund ist
  **G.722 mit beiden Zaehlern > 0 und `Lost 0`**.
- `journalctl --user -u hermes-realtime-bridge` → `Anrufer: …` ist die Live-Transkription
  der Gegenseite, `Agent: …` der gesprochene Text der KI, `… an KI: X s | von KI: Y s`
  der Mengenfluss, `[AudioSocket] Ende: …` die Schlussbilanz.
- Antwortet statt des Menschen eine Netzansage oder Mailbox, steht deren Text im
  `Anrufer:`-Eintrag (z. B. „Ruf kann derzeit nicht entgegengenommen werden“) — nicht als
  Nutzerfeedback fehldeuten.

## 2a. Billiger Weg: Ansage / Abfrage nach Signalton (ohne Realtime-Session)

Fuer Infos und Alerts braucht es **keine** OpenAI-Realtime-Session. Der urspruengliche
Stack ist intakt und laeuft ueber `$HERMES_HOME/scripts/voice_call.py` (Call-File-Weg,
SetVar `HERMES_SOUND`) mit den Dialplan-Kontexten `[announce]` und `[converse]`:

```bash
# Ansage abspielen, danach auflegen (billigster Fall, ein Anruf)
python3 $HERMES_HOME/scripts/voice_call.py --target handy --play /pfad/ton.mp3 --name alert

# Ansage + Frage, dann Aufnahme und Transkription (Zweiweg ohne Realtime)
python3 $HERMES_HOME/scripts/voice_call.py --target handy --play /pfad/frage.mp3 \
        --name frage --record --transcribe
```

`--play` installiert das Audio als rohe `.sln16` + `.ulaw` unter
`/usr/share/asterisk/sounds/custom/` (16-kHz-WAV half nicht, siehe Abschnitt 5).
Die Rufnummernanzeige ist auf diesem Weg korrekt (gemessen: `From:
<sip:SIP_NUMBER@sip.plusnet.de>`), weil das Call-File eine `CallerID:`-Zeile traegt.
Berichtigt 28.11.2026: `[converse]` schrieb ins Leere — siehe Fallen unten.

Fuer Alerts aus Cronjobs gibt es den Einzeiler `$HERMES_HOME/scripts/hermes_alert.sh`:
Text -> Sprachdatei -> Anruf (Kontext `announce`), alles ohne Realtime-Session. Standard ist
inzwischen **Piper lokal** (`--tts piper`, kostenlos/offline); `--tts elevenlabs` nutzt den
frueheren Weg (Rueckfall), `--piper-voice <pfad>` waehlt die Piper-Stimme (Standard
`$HERMES_HOME/cache/piper-voices/de_DE-thorsten-medium.onnx`). Zahlen und Details:
`references/realtime-bridge.md`, Abschnitt „Lokale Stimme (Piper)“.

```bash
$HERMES_HOME/scripts/hermes_alert.sh "Server-Alarm: Speicher fast voll." handy
$HERMES_HOME/scripts/hermes_alert.sh --record "Bitte kurz bestaetigen." handy
# Cronjob: nur anrufen, wenn der Test fehlschlaegt
$HERMES_HOME/scripts/hermes_alert.sh --if-cmd "systemctl is-active foo" "foo ist ausgestiegen." handy
```

Optionen: `--record` (Antwort + Transkript), `--dry-run` (nur Sprachdatei), `--quiet`,
`--voice ID`, `--name NAME`, `--if-cmd "CMD"` (Tor: nur bei Exitcode 0 wird gewaehlt —
sonst Exit 0 ohne Anruf), `--force`. Die Sperre gegen Parallelandrufe ist eingebaut.
Sprachdatei kommt bei `--tts elevenlabs` aus `ELEVENLABS_API_KEY` in `$HERMES_HOME/.env`;
Standardstimme ist ElevenLabs „Adam“ (`pNInz6obpgDQGcFmaJgB`, Modell
`eleven_multilingual_v2`) — dieselben Vorgaben wie `text_to_speech`. Der Piper-Standardweg
braucht keinen API-Key. Verifiziert 28./29.11.2026: Anruf angenommen, Ansage gespielt
(CDR `disposition=ANSWERED`, 7 s billsec bei 7,8 s Prompt), Tor-Fall ohne Anruf, `--dry-run`
mit echter Sprachdatei.

## 2b. Gemessene Piper-Stimmen (aarch64, 2 vCPU; Nov 2026)

Gleicher Satz („Hallo, hier ist Hermes. Was ist die Hauptstadt von Portugal?“):

| Stimme | Kaltstart | Synthese | Audio | RTF |
|---|---|---|---|---|
| `de_DE-thorsten-medium` (Referenz) | 1,8 s | 0,39 s | 3,8 s | 0,10 |
| `de_DE-azruk-medium` (Dennis, Live) | 2,7 s | 0,43 s | 4,0 s | 0,11 |
| `de_DE-magier2-medium` (Dennis, IVR) | 2,7 s | 0,43 s | 4,0 s | 0,11 |

Die Latenz haengt an der Groessenklasse (`-medium`/`-low`/`-x_low`), nicht am Sprecher: Dennis'
selbst trainierte `-medium`-Stimmen liegen im selben Bereich wie `thorsten-medium` (etwas hoehere
Kaltstartzeit, Synthese praktisch gleich). Messskript: `$HERMES_HOME/scripts/measure_piper.py <modell.onnx> …`.

**Wichtig:** Das TelephonyHermes-Repo legt die Stimmen per **Git-LFS** ab (`.gitattributes`:
`voices/*.onnx filter=lfs`). Ein frischer Klon enthaelt nur 133-Byte-Pointer, und
`PiperVoice.load()` scheitert mit `INVALID_PROTOBUF: Protobuf parsing failed`. Erst `git lfs pull`
(bzw. `git lfs install`) holt die echten ~63 MB pro Modell.

### Zwei Modelle, zwei Anweisungen — beide noetig

Am Telefon sind **zwei** Modelle beteiligt: die **Sprachschicht** (GPT-Live, fuehrt das Gespraech)
und der **Hermes-Unterprozess** (hinter `frage_hermes`, fuehrt die Werkzeuge aus). Die Sperr-Meldung
sieht nur der Unterprozess; die Stimme hoert dessen Antwort als Werkzeug-Ergebnis. Deshalb:

- **Hook-Meldung** klar als Freigabe (nicht als Fehler) formulieren, mit dem Hinweis, sie nicht
  erneut zu versuchen — sonst kuendigt der Unterprozess „Werkzeugfehler" an.
- **Guard-Text** (`HERMES_LIVE_QUERY_GUARD`) darf **nicht** mehr anweisen, selbst eine Mail zu
  schreiben („ohne vorher per AgentMail zu fragen"). Seit Hook + Freigabe-Dienst entstehen so
  **doppelte** Mails: eine automatische mit Kennung und eine handgeschriebene ohne. Stattdessen:
  „Schicke KEINE eigenen Freigabe-Mails — das erledigt der Freigabe-Dienst."
- **Sprach-Anweisung** (`HERMES_LIVE_INSTRUCTIONS`) braucht den Satz, dass Freigabepflicht kein
  Fehler ist und die Aktion nach Julians Bestaetigung ausgefuehrt wird — sonst erzaehlt die Stimme
  dem Anrufer von einem „Werkzeugfehler", obwohl alles richtig lief.

## 2d. PIN rotieren (haeufige Frage)

**Die massgebliche PIN steht in astdb (`inbound/pin`), nicht in `~/.hermes/inbound.env`.** Der
Dialplan liest sie bei **jedem Anruf** per `${DB(inbound/pin)}`; die env-Datei ist nur die Ablage
fuer den Menschen. Wer nur `inbound.env` aendert, aendert nichts — die alte PIN funktioniert weiter,
und ein Dienst-Neustart hilft auch nicht (die Live-Bruecke hat mit der PIN nichts zu tun).

```bash
setup_inbound_pin.sh --rotate      # neue Zufalls-PIN (schreibt env UND astdb)
setup_inbound_pin.sh --set 123456  # eigene 6-stellige PIN
setup_inbound_pin.sh --show        # aktuelle PIN anzeigen
```

Kein Neustart noetig. Gegenprobe: `sudo asterisk -rx "database show inbound"` zeigt
`/inbound/pin` (Wert im Klartext — danach ggf. rotieren).

## 2c. Eingehende Anrufe (Empfang) — seit 29.11.2026

Eingehende Anrufe auf unsere Nummer landen im Kontext `[from-fonial]` (im Endpunkt
`context=from-fonial`). Der Kontext ist eine **PIN-Schranke** (Julians Vorgabe: 1c — PIN fuer
alle, keine Whitelist), danach Agent oder Mailbox-Menue (2c — Nachricht oder auflegen):

1. `Answer()` → `Set(INBOUND_PIN=${DB(inbound/pin)})`, dazu Anrufer-ID (`CID`) und Sperrpruefung.
2. `Read(PIN,custom/inbound_pin,6,,1,10)` — bis zu 6 Ziffern, `#` schliesst ab.
3. Richtig → `Dial(AudioSocket/127.0.0.1:9093/${UUID()}/c(slin16))` = **gpt-live-Bruecke (Weg A)**.
4. **`*` an der PIN-Stelle** (oder nur `#`) → Mailbox-Menue; `Read(OPT,1)` → „1" →
   `Record(…/${CALLERID(num)}_${UNIQUEID}.wav)`. **Nicht mehr `0`** — die PIN darf jede Ziffer
   enthalten. Der `Read` konsumiert `#` (Log: `DTMF begin ignored '#'`); `*#` → `${PIN}="*"` → Menue
   (verifiziert via `core show channels concise`: danach `Playback(custom/inbound_menu)`).
5. **3 falsche PINs → auflegen** (`giveup`, Ansage `inbound_thanks`).
6. **Anrufer-ID-Sperre:** Fehlversuche in astdb (`inbound/fail/<cid>`); ab **5** wird
   `inbound/block/<cid>=${EPOCH}` gesetzt und **1 h** gesperrt (danach raeumt `DB_DELETE` auf).
   Unbekannte Rufnummer → `CID=unbekannt`. Achtung: `database show inbound` zeigt Werte im
   Klartext — PIN danach rotieren.

### Harte Werkzeug-Sperre fuer Anrufe (pre_tool_call-Hook)

Veraendernde Werkzeuge am Telefon technisch blocken (nicht nur per Prompt):
`~/.hermes/hooks/gate_mutating.py`, registriert in `config.yaml` via
`hooks_auto_accept: true` und `hooks.pre_tool_call` (ein Eintrag, `fail_closed: true`).
Gemessene Fallen:

1. **Payload-Feld heisst `tool_input`, nicht `args`**; Werkzeugnamen sind konkret (`terminal`,
   `write_file`, `read_file`, `web_search`) — **nicht** `file`. Sonst greift der Hook nie.
2. **Die Umgebung der Hook-Unterprozesse wird bereinigt** — ein env-Flag kommt als `None` an.
   Scoping daher ueber eine **Marker-Datei mit Ablaufzeit** (`/tmp/hermes_call_gate`, Inhalt =
   Unix-Zeit), die die Bruecke vor jeder Anrufer-Frage schreibt. TTL knapp halten (`timeout+15`),
   sonst sperrt sie auch die eigene interaktive Sitzung mit.
3. **Antwortformat** `{"action":"block","message":"…"}` (oder `{"decision":"block","reason":"…"}`);
   `{}` laesst durch.
4. **Nach jeder Skript-Aenderung** ist die Freigabe entwertet (mtime) → `hermes hooks revoke "<command>"`
   und neu freigeben (`hermes hooks list` darf keine mtime-Warnung zeigen).
5. **Mail-Werkzeuge erlauben**, sonst kann der Agent nicht um Erlaubnis bitten. Default-Deny fuer
   unbekannte Werkzeuge ist beabsichtigt.
6. **Luecken schliessen:** `unlink`, `shred`, `rename` sowie `find … -delete/-exec` mit sperren.
7. **`2>/dev/null` ist kein Schreiben** — vor der Umlenkungspruefung wegstreichen, sonst werden
   harmlose Lese-Befehle geblockt. `tool_search`/`tool_describe` sind nur lesend und gehoeren in die
   Erlaubnisliste.

### Bestaetigung ohne Sprachmodell (approval_service.py)

Der Gate-Hook legt jede blockierte Aktion als `~/.hermes/approvals/pending/<id>.json` ab (mit
vollstaendigen Argumenten, gekappt bei 200 kB). Der Dienst `hermes-approval.service`
(`scripts/approval_service.py`, Dauerschleife, 30-s-Takt, **kein LLM**):

1. verschickt die Anfrage per Mail an Julian (Kennung, genauer Befehl, **Anrufer-Nummer**,
   `OK <id>` / `NEIN <id>`), Datei wandert nach `announced/`;
2. liest Julians Antworten aus dem AgentMail-Postfach (Absender muss passen) und gleicht die
   Kennung ab;
3. fuehrt bei `OK` den Befehl aus (`bash -lc`, 300 s) bzw. schreibt die Datei, legt das Ergebnis
   nach `done/<id>.json` und meldet es ueber den eingestellten Kanal.

Anfragen verfallen nach 24 h. Nicht ausfuehrbare Werkzeuge (z. B. `patch`) werden nur gemeldet.

**Anrufer-Nummer in der Mail (Julians Vorgabe).** Die Kette ist vierstufig, weil die
Hook-Umgebung bereinigt wird und die Bruecke die Nummer nicht selbst kennt:

1. **Dialplan** (`[from-fonial]`, Agenten-Zweig): UUID vorab ziehen und die Nummer darunter
   ablegen — `Set(AS_UUID=${UUID()})` + `Set(FILE(/var/lib/hermes-call/calls/${AS_UUID})=${CID})`,
   dann erst `Dial(AudioSocket/.../${AS_UUID}/c(slin16))`.
2. **Bruecke** (`realtime_bridge.py`): merkt sich das UUID aus der ersten AudioSocket-Nachricht
   (`self.as_uuid`), liest ueber `caller_for(uuid)` die Nummer und schreibt sie fuer die Dauer der
   Frage nach `/tmp/hermes_call_caller` (neben `/tmp/hermes_call_gate`).
3. **Gate-Hook** (`hooks/gate_mutating.py`): liest die Datei und legt sie als `caller` in die
   Freigabe-Anfrage.
4. **Freigabe-Dienst**: Mailzeile `Anrufer-Nummer: <Nr>`; fehlt sie, steht dort `unbekannt`.

Das Spool-Verzeichnis legt `gen_configs.py` als `asterisk:asterisk 0777` an. Ausgehende
Testanrufe ueber `[ai]`/`[ai-out]` fuellen es nicht — dort steht in der Mail `unbekannt`.

### Nachrichten und Kanal

- Hinterlassene Nachrichten gehen als **Audio** raus, nicht als Transkript:
  `hermes-vm-deliver.path` beobachtet `/var/lib/hermes-call/inbox`, `scripts/vm_deliver.py` wandelt
  nach MP3 und verschickt (danach `processed/`).
- Kanal umschaltbar per `HERMES_LIVE_NOTIFY=mail|chat` in `live-bridge.env`; `scripts/notify.py`
  kapselt beides: Mail ueber die AgentMail-API (Anhaenge als Base64), Chat ueber
  `hermes send --to matrix` (kein LLM, Anhang als `MEDIA:<pfad>`).
- Mailbox-Ansage: nach `*` erst `inbound_vm` („nach dem Signalton"), dann `Record`. **Kein eigener
  Signalton** — `Record()` piept selbst; ein zusaetzlicher Ton ergibt zwei Toene.
- **Anrufer-ID kommt nicht aus `CALLERID(num)`.** Der Provider liefert die Nummer im
  `From`-Header (`From: "+49…" <sip:+49…@sip.plusnet.de>`, dazu `Remote-Party-ID`), aber
  `CALLERID(num)` trug die **angerufene** Nummer. Im Dialplan daher aus dem Header parsen:
  `Set(FROMHDR=${PJSIP_HEADER(read,From)})` → `CUT(…,<,2)` → `CUT(…,>,1)` → `CUT(…,:,2)` →
  `CUT(…,@,1)` → `Set(CALLERID(num)=…)`.
- **Wartezeit nach `*`:** `TIMEOUT(digit)` steuert den `Read` **nicht** — der Read laeuft voll in
  seinen eigenen Timeout (gemessen: `Read(PIN,…,6,,1,10)` blieb nach einer allein gedrueckten `*`
  ~12 s stehen). Loesung: **erste Ziffer separat lesen** —
  `Read(FIRST,custom/inbound_pin,1,,1,8)` → `GotoIf($["${FIRST}"="*"]?menu)` → sonst
  `Read(REST,,5,,1,8)` → `Set(PIN=${FIRST}${REST})`. Danach löst `*` in ~2 s aus (gemessen t+5
  bis Playback statt t+14), und die richtige PIN erreicht weiter den Agenten.
- **Path-Trigger verpasst Aufnahmen:** eine Aufnahme, die noch <2 s alt ist, wird uebersprungen —
  und wenn danach keine Aenderung mehr im Ordner passiert, feuert der Path-Unit nie wieder. Daher
  zusaetzlich ein **Timer** (`hermes-vm-deliver.timer`, jede Minute) als Sammellauf.
- **Zwei Verarbeitungsketten am Aufnahmeordner sind eine zu viel:** `hermes-inbound-vm.timer`
  (`scripts/inbound_vm.py`) transkribierte und mailte — Julians Vorgabe ist aber **Audio**, nicht
  Transkript. Dieser Timer ist abgeschaltet; zustaendig ist allein `hermes-vm-deliver.path`.
- **Path-Unit-Falle:** `hermes-vm-deliver.service` lief in `start-limit-hit`, weil die MP3 im
  ueberwachten Ordner entstand und den Trigger erneut ausloeste. MP3 gleich nach `processed/`
  schreiben und `StartLimitIntervalSec=0` setzen.
- Ansagen-Stimme: `de_DE-audio_book-medium` (HF `domoskanonos/piper-tts-models-de`), per
  `scripts/gen_inbound_prompts.py` (VOICE oben) einspielen.

Bausteine:

- **PIN**: `scripts/setup_inbound_pin.sh [--rotate]` erzeugt 6 Ziffern, legt sie in
  `$HERMES_HOME/inbound.env` (0600) UND in astdb (`inbound/pin`, vom Dialplan gelesen) ab und
  gibt den Wert **nicht** aus. Niemals auf der Kommandozeile (der Wert erscheint sonst in
  argv/Log). Nach einem Leak: `--rotate`.
- **Ansagen**: `scripts/gen_inbound_prompts.py` erzeugt `inbound_pin`, `inbound_pin_wrong`,
  `inbound_menu`, `inbound_vm`, `inbound_thanks` mit Piper als `.sln16`+`.ulaw` unter
  `/usr/share/asterisk/sounds/custom/`.
- **Bruecke**: `hermes-live-bridge.service` (systemd user, Port 9093) ist **enabled**.
  Begruessung/Instruktion aus `$HERMES_HOME/live-bridge.env`.
- **Mailbox-Verarbeiter**: `scripts/inbound_vm.py` (systemd user `hermes-inbound-vm.timer`,
  alle 2 Min) transkribiert neue Aufnahmen und mailt sie per AgentMail (`AGENT_EMAIL`,
  REST `POST /v0/inboxes/{id}/messages/send`) an Julian; Datei wandert nach `processed/`.
- **Test ohne echten Anruf**: `scripts/test_inbound.sh [agent|wrong] [sekunden]` — schiebt einen
  Local-Kanal durch `[from-fonial]` und laesst die Test-Kontexte `[dtmf-test]`/`[dtmf-wrong]`
  die PIN (aus astdb) bzw. eine falsche PIN per `SendDTMF` senden. Beide Pfade verifiziert
  (29.11.): richtige PIN → AudioSocket-Kanal steht, gpt-live-Sitzung in ~1 s, Begruessung
  gesprochen; falsche PIN ×3 → Menue → Aufnahme entsteht.
- **Belege**: `sudo asterisk -rx "dialplan show from-fonial"`; im Bruecken-Log
  `[AudioSocket] verbunden`, `GPT-Live: Session angelegt`, `GPT-Live: Verbindung connected`.

**Fallen (teuer gelernt):**

- **AudioSocket-Dialstring braucht einen DOPPELPUNKT**: `AudioSocket/127.0.0.1:9093/${UUID()}/c(slin16)`.
  Mit Schraegstrich (`127.0.0.1/9093`) meldet `chan_audiosocket` „Destination could not be parsed"
  und Dial scheitert mit cause 38.
- **Aufnahme-Verzeichnis**: `/var/lib/hermes-call/inbox` gehoert `ubuntu:asterisk 775` — Asterisk
  (Gruppe) schreibt die Aufnahme, `ubuntu` verarbeitet sie (Ordner-Recht noetig zum Umbenennen).
  Mit `asterisk:asterisk` kann der Verarbeiter `processed/` nicht anlegen (PermissionError).
- **Kurze Test-Kanaele**: `channel originate … application SendDTMF` beendet sich sofort und
  haengt auf, bevor die WebRTC-Sitzung steht — die Bruecke wirft dann einen kosmetischen
  aioice-Teardown-Fehler (`Transaction.__retry` auf geschlossenem Socket), der Dienst laeuft
  weiter. Fuer Tests die Kontexte `[dtmf-test]`/`[dtmf-wrong]` mit `Wait` benutzen.

**Falle „eingehender Anruf erreicht uns nicht" (Anruf klingelt, landet in der Provider-Mailbox):**
Erst messen, ob ueberhaupt etwas ankommt: `sudo timeout 60 tcpdump -i any -n 'udp port 5060'`
waehrend des Anrufs. Erscheint **kein INVITE**, routet der Provider den Anruf gar nicht zu uns —
dann ist es kein Asterisk-Problem, und jede Aenderung bei uns ist vergebens.

Gemessen: Der Provider sondiert unseren registrierten Kontakt mit **OPTIONS** (an
`sip:<user>@<oeffentliche-IP>:5060`), und Asterisk antwortet darauf **404 Not Found** (Log:
`res_pjsip/pjsip_distributor.c: Request 'OPTIONS' … No matching endpoint found`). Nach einigen
404ern stellt der Provider das Sondieren ein; trotz korrekter Registrierung kam **kein INVITE** an.

**Geloest (29.11.2026) — es war weder die Zuordnung noch der Domain-Teil:** Asterisk behandelt ein
OPTIONS wie einen INVITE und sucht dazu eine **Extension mit dem Namen des Request-URI-Users** im
Kontext des Endpunkts. Der Provider adressiert `sip:<SIP-Benutzer>@<unsere-IP>`, unser Kontext
hatte nur `_X.` (nur Ziffern) → kein Treffer → **404**. Mit `core set debug 5` sieht man, dass die
IP-Zuordnung sehr wohl greift (`matched to endpoint <ep>`) — die 404 kommt trotzdem, weil keine
Extension passt. Fix: im Kontext `[from-fonial]` `exten => <SIP_USER>,1,Goto(inbound,1)` plus die
Durchwahl-Form `_X.`; der Ablauf liegt unter `exten => inbound,1,…`. Lokal belegt:
`sipsak -vv -s sip:<SIP_USER>@127.0.0.1:5060` → vorher 404, nachher **200 OK** (unbekannter User
weiterhin 404). Der Provider (FreeSWITCH) wertet ein 404 als „Geraet offline", stellt das Sondieren
ein und schaltet Anrufe in seine Mailbox.

**Zusaetzlich noetig (beides muss stimmen):** die **Portal-Zuordnung**. Ein Anruf klingelt die
Geraete des der Nummer *zugewiesenen Mitarbeiters*; hing unser IP-Endgeraet unter einem *anderen*
Mitarbeiter, klingelt es nur bei dessen Geraeten und laeuft dann in die Mailbox (Befund: Nummer bei
„Julian", Geraet „Hermes Agent" bei „Mimo Bot"). Julian hat die Nummer im Portal
umgehaengt.

**Dritte Falle — fragmentierte UDP-Datagramme (Oracle Cloud), der eigentliche Killer:** Der
INVITE des Providers ist ~1,6 kB und wird in 1500-Byte-IP-Fragmente zerlegt. Nur das erste
Fragment traegt den UDP-Header (mit dem Port); die Folgefragmente nicht. Fehlt in der
**VCN-Sicherheitsliste** eine UDP-Regel (und nur die *stateful*-Verfolgung laesst die kleinen
OPTIONS durch) oder ist sie auf einen Port beschraenkt, verwirft die Cloud die Folgefragmente →
Reassemblierung scheitert, Asterisk sieht den INVITE nie, und wir senden dem Provider „ip
reassembly time exceeded". Beleg: `/proc/net/snmp` `ReasmReqds>0, ReasmOKs=0, ReasmTimeout>0`;
`sudo tcpdump -i any -n -v 'host <provider>'` zeigt nur `offset 0, flags [+]`, keine `offset >0`.
Fix (OCI-CLI, ist auf diesem Host konfiguriert):
`oci network security-list update --security-list-id <id> --ingress-security-rules file://rules.json`
mit einer UDP-Regel **ohne Port-Beschraenkung** (`protocol=17`, `udp-options` mit
`source-port-range`/`destination-port-range` = null) fuer den SBC-Pool (92.197.176/177/182.0/24).
Oracle-Doku: „only the first fragment contains the port information … the fragments after the
first one are dropped" → beide Ports auf ALL. Am Host zusaetzlich `iptables -I INPUT <vor REJECT>
-f -j ACCEPT` plus `-p udp --dport 5060` und den RTP-Bereich (10000:20000) erlauben.

Diagnose-Werkzeuge: `sudo asterisk -rx "pjsip show identifies"` / `"pjsip show registrations"` /
`"core set debug 5"` (danach `core set debug 0`) / `"pjsip set logger on|off"`;
`sudo asterisk -rx "pjsip send register fo-registration"` erzwingt eine Registrierung, auf die der
Provider direkt mit einem OPTIONS antwortet.

**Falle „Provider sondiert, aber der INVITE erreicht Asterisk nicht" (Fragmentierung + Cloud-Firewall):**
Wenn die OPTIONS ankommen und beantwortet werden (Log: `Received SIP request … OPTIONS`), aber im
Log **kein** `Received SIP request … INVITE` steht, obwohl tcpdump den INVITE am Host zeigt, dann
wird er zwischen Netzwerkkarte und Socket verworfen — typischerweise weil er **fragmentiert**
ankommt. Ein INVITE mit SDP ist ~1,6 kB; über eine 1500-Byte-Strecke zerlegt der Sender ihn in
IP-Fragmente. tcpdump verraet es in der IP-Zeile: `flags [+]` und `length 1500`. Das **erste**
Fragment traegt den UDP-Header (Port 5060), die **Folgefragmente nicht** — conntrack kann sie
keinem Flow zuordnen, sie laufen durch bis zur letzten Regel der Cloud-Firewall (bei Oracle eine
`REJECT`-Regel am Kettenende), die Reassemblierung scheitert und der Socket bekommt nie ein
vollstaendiges Datagramm. Deshalb kommen OPTIONS (817 B, ein Paket) durch, der INVITE nicht.
Fix (Regeln **vor** die REJECT-Regel setzen): `iptables -I INPUT <pos> -p udp --dport 5060 -j ACCEPT`,
ebenso den RTP-Bereich (`--dport 10000:20000`, siehe `rtp.conf`) und **IP-Folgefragmente**
(`-f -j ACCEPT`, nft: `ip frag-off & 0x1fff != 0 accept`); danach reboot-fest sichern. Beleg fuer
die Diagnose: `sudo tcpdump -r <pcap> -n -e -v 'udp port 5060' | grep -B1 "INVITE sip"` zeigt
`flags [+]`. Gegenprobe, dass der Fix greift: nach einem Testanruf steht `Received SIP request …
INVITE` im Log und der Kanal wird beantwortet.

Fuer den Mitschnitt immer `tcpdump 'host <provider-ip>'` nehmen, **nicht** `'udp port 5060'` —
Folgefragmente haben keinen UDP-Header und fehlen in einem Port-Filter, sodass die Fragmentierung
unsichtbar bleibt.

## 3. Persona, Stimme, Modell

`$HERMES_HOME/rt-bridge.env`:

- `HERMES_RT_INSTRUCTIONS` — Systemanweisung der Stimme. Enthaelt bewusst Selbstwissen
  (wer Hermes ist, welcher Stack hier laeuft), weil die Realtime-Sitzung **keinen**
  Zugriff auf Gedaechtnis, Skills oder Dateien hat.
- `HERMES_RT_GREETING` — Auftrag fuer die erste Aeusserung (der Angerufene soll nicht ins
  Leere sprechen).
- `HERMES_RT_MODEL` (Standard `gpt-realtime-2.1`), `HERMES_RT_VOICE` (`marin`).

Nach Aenderung: `systemctl --user restart hermes-realtime-bridge`. Grenzen des Modells:
siehe Abschnitt „Die KI weiss zu wenig“ unten.

**Pro Anruf gilt `$HERMES_HOME/rt-call.env`** (`GREETING=…`, optional `INSTRUCTIONS=…`,
`0600`). Die Bruecke liest die Datei bei **jedem Gespraechsbeginn neu** — eine Aenderung
wirkt also ohne Dienst-Neustart, und fehlende Schluessel fallen auf `rt-bridge.env` zurueck.
So wird die Begruessung individuell zum gerade getaetigten Anruf gesetzt, statt fuer alle
Anrufe gleich zu sein. Beleg im Log: `Pro-Anruf-Datei rt-call.env: GREETING, INSTRUCTIONS`
und `Begruessung (pro Anruf): …`. Datei danach stehen lassen oder loeschen — beides ist
richtig, der naechste Anruf setzt sie ohnehin neu.

Der uebliche Weg, beides zusammen zu setzen und zu waehlen, ist der Helfer:

```bash
$HERMES_HOME/scripts/hermes_call.sh dennis \
  "Melde dich freundlich als Hermes und sag, dass du dich vorstellst." \
  "Der Angerufene ist Dennis, ein Freund von Julian. Antworte locker und knapp."
```

Erstes Argument: Name aus `sip-targets.env` **oder** `+E.164`. Zweites: Begruessung.
Drittes (optional): Instruktion nur fuer diesen Anruf.

## 4. Dialplan aendern

```bash
cd $HERMES_HOME/asterisk
sudo HOME=/home/ubuntu python3 gen_configs.py     # HOME ist noetig, sonst fehlschlagend
sudo cp extensions.conf pjsip.conf /etc/asterisk/
sudo asterisk -rx "dialplan reload"
sudo asterisk -rx "dialplan show ai"              # Gegenprobe
```

- `[ai]` = produktiver Weg: `Answer()` + `Dial(AudioSocket/127.0.0.1:9092/${AS_UUID}/c(slin16),…)`.
- `[ai-rtp]` = UnicastRTP-Variante, **defekt** (nur Diagnose).
- `[ai-as]` (8 kHz zurueck) und die `rtc-io`/`rtp-*`/`tone-io`-Kontexte sind Testaufbauten.
- Nur ein Brueckenprozess darf auf **9092** (AudioSocket) hoeren, sonst `Errno 98`;
  UnicastRTP nutzt 9094.

## 5. Audioqualitaet pruefen und begruenden

- Soll: **16 kHz in beide Richtungen** (Anbietertrunk kann G.722 = 16 kHz, kein Opus).
- Beweis fuer 16 kHz hin zur KI: Logzeile `eingehendes Paket: 640 Byte (20 ms bei 16000 Hz)`
  (= 32 000 Byte/s). 320-Byte-Frames waeren 8 kHz.
- Beweis fuer den Rueckweg: `pjsip show channelstats` (G.722, RX/TX > 0, 0 Lost) plus
  `von KI: X s` in der Schlussbilanz.
- Messmethode ohne Telefonat: `channel originate AudioSocket/127.0.0.1:9092/<uuid>/c(slin16)
  application Dial Local/s@rtc-io` — die Lokalseite spielt eine Frage, `[rtc-io]` nimmt auf.
- Grundlagen, Build-Rezept fuer die Breitband-Module und die UnicastRTP-Fehlmessung:
  `references/audio-quality-and-codecs.md`; Wire-Format/Details: `references/realtime-bridge.md`.

Nach einem `apt upgrade` von Asterisk pruefen, ob das Paket die selbstgebauten Module
ueberschrieben hat (`module show like audiosocket`; Gegenprobe
`strings <Modulpfad>/res_audiosocket.so | grep ast_format_slin16` — fehlt der Treffer, ist
wieder das schmalbandige Paketmodul aktiv). Neu installieren mit
`sudo $HERMES_HOME/asterisk/wideband-audiosocket/build.sh --install`.
Grundlagen und Messungen: `references/audio-quality-and-codecs.md`.

## 6. Wissensfragen der KI (Stand Nov 2026)

Die Realtime-Sitzung bekommt `instructions` + Greeting. Zusaetzlich ist jetzt das
**Funktionswerkzeug `frage_hermes`** verdrahtet: Die Bruecke fuehrt es LOKAL aus
(`hermes chat -q <frage> --oneshot -Q -t <toolsets> --max-turns 4` als Unterprozess) und
schiebt nur den Antworttext zurueck — kein Firewall-Eingriff, im Gegensatz zu MCP-Werkzeugen,
die OpenAI selbst aufruft. Steuerung in `rt-bridge.env`: `HERMES_RT_QUERY_TOOLSETS`
(Standard `web,search,vision,session_search` — bewusst **ohne** `terminal`/`file`/`memory`,
weil Anrufer-Audio nicht vertrauenswuerdig ist) und `HERMES_RT_QUERY_TIMEOUT` (Sekunden).
Beleg im Log: `* Werkzeug frage_hermes: '<frage>'` / `  Antwort: <text>`.

Grenzen: Der Unterprozess erbt Julians `display.personality: pirate` — deshalb traegt der
Prompt die Anweisung „normale Sprache, kein Rollenspiel“, und die Realtime-Instruktion sagt
„fasse in eigenen Worten zusammen“. Ohne diese zwei Bremsen antwortet die Stimme im Piraten-Ton.
Der Aufruf dauert 5–25 s; die Instruktion laesst die KI das vorher ankuendigen („Ich schaue
kurz nach“). Reine Selbstwissens-Fragen (Aufbau/Anbieter) deckt auch Abschnitt 3 ab.

## 7. Fallen, die schon Geld/Zeit gekostet haben

- **`voice_call.py` ist kein Erfolgsindikator**: es meldet `Warnung: Call-File nicht lesbar
  abgelegt` und teils `200 OK`, ohne zu waehlen (Spool leer, kein CDR) — manchmal waehlt es
  aber doch. Erfolg immer in `full.log`/CDR/channelstats pruefen, fuer Tests direkt
  `channel originate` benutzen.
- **Modulname:** `res_audiosocket.so` (ohne Unterstrich); `module show like audio_socket`
  findet nichts und taugt nicht als Anwesenheitspruefung.
- **`response_cancel_not_active`** ist ein harmloses Wettrennen (Antwort war schon fertig),
  kein Defekt — im Log als Notiz gefuehrt.
- **Kanal ohne Bruecken-ID = klingelt noch**, mit Bruecken-ID = abgenommen; die Bruecke startet
  die Sitzung erst beim Abnehmen.
- **Notrufnummern nie** — keine Ausnahmen.
- **Aufnahme-Ziel darf nicht unter `/tmp` und nicht unter `/var/spool/asterisk` liegen.**
  `Record()` in `[converse]` braucht ein Verzeichnis, in das der Benutzer `asterisk`
  schreiben darf; `/tmp/hermes_call` wird zusaetzlich von systemd-tmpfiles weggeraeumt
  (und ein von ubuntu angelegtes Verzeichnis ist fuer asterisk nicht schreibbar →
  **stiller** Fehlschlag, gar keine Datei). `/var/spool/asterisk` ist dagegen
  `750 asterisk:root` — ubuntu kommt nicht hinein und meldet dann „keine Aufnahme
  entstanden“, obwohl die Datei da ist. Richtig ist `/var/lib/hermes-call`
  (`asterisk:asterisk 775`, wird von `gen_configs.py` angelegt); `voice_call.py`,
  `gen_configs.py` ([converse]) und `FO_REC_DIR` muessen dazu passen.
- **Keine zwei Anrufe parallel.** Wird gewaehlt, waehrend ein `PJSIP/fo-endpoint`-Kanal
  noch offen ist, klingelt das Ziel doppelt und landet oft in der Mobilbox, waehrend der
  erste Anruf weiterlaeuft. `scripts/hermes_call.sh` prueft das selbst und verweigert
  (Ausnahme `--force`). Manuell nie zwei `channel originate` hintereinander absetzen;
  erst `sudo asterisk -rx "channel request hangup all"`.
- **`/tmp/hermes_call` wird von tmpfiles gepruned.** Der Dump-Pfad wurde in `__init__`
  geoeffnet; fehlte der Ordner, starb JEDER ankommende Kanal mit `FileNotFoundError`
  (`Unhandled exception in client_connected_cb`) — der Anruf klingelte durch, es kam aber
  kein Ton. `_open_dump()` legt den Ordner jetzt selbst an und schluckt Fehler; nach einem
  `/tmp`-Aufraeumen trotzdem einmal `mkdir -p /tmp/hermes_call`.
- **Kein Feedback bei einem Crash vor dem ersten Ton** (Anrufer hoert Stille, Verbindung
  steht): Erfolg/Abbruch immer in `journalctl --user -u hermes-realtime-bridge` pruefen,
  nicht im Rueckgabewert von `channel originate`.
- **Immer `Local/<ziel>@ai-out`, nie direkt `PJSIP/<ziel>@fo-endpoint`.** `channel
  originate` direkt auf den Endpunkt erbt den CallerID des CLI-Kanals, und der heisst
  `"Anonymous"` — das Mobiltelefon zeigt dann „anonym“. `[ai-out]` (aus `gen_configs.py`)
  leert `CALLERID(name)`, setzt `CALLERID(num)` und waehlt selbst; der von `Dial()`
  erzeugte PJSIP-Kanal erbt das → `From: <sip:SIP_NUMBER@sip.plusnet.de>` (ohne
  Anzeigename). Zielargument ohne fuehrendes `+` (Muster `_X.`), das `+` setzt der Dialplan.
  Der Endpunkt-`callerid` in `pjsip.conf` ist fuer ausgehende Anrufe **wirkungslos**.
- **Rufnummernanzeige messen**: neben dem Anruf
  `sudo tcpdump -i any -s0 -A -w /tmp/sip.pcap 'udp port 5060'` laufen lassen, danach
  `sudo tcpdump -r /tmp/sip.pcap -A | grep -E "INVITE sip:|^From:"`. Der `From`-Header
  verraet den Anzeigenamen; die CDR/`channelstats`-CallerID allein sagt nichts darueber.
- **Transkription der Gegenseite** laeuft mit `language: de` (frueher ohne Sprachangabe →
  das Modell erkannte tuerkische/ungarische Fragmente). Rein kosmetisch fuers Log; das
  Modell selbst versteht das Rohaudio.
