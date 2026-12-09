# Änderungen

Alle Versionen von **HBlink4-FreeRadioID** (DMR Die N8schicht), die neueste oben.
Die Nummern folgen [Semantic Versioning](https://semver.org/lang/de/): `MAJOR.MINOR.PATCH`.
Wie Versionen entstehen, steht in [docs/de/versionen.md](docs/de/versionen.md).

## [1.32.1] – 2026-12-09

### 📘 Umzug von HBlink3/FreeDMR/ADN: Anleitung und Handbuch mit Screenshots vervollständigt

**Was neu ist**
- **Schritt-für-Schritt-Anleitung**: neues Kapitel **12. Von HBlink3, FreeDMR oder ADN umziehen** (Deutsch) bzw. **11. Move from
  HBlink3, FreeDMR or ADN** (Englisch) – vom Fund der alten Installation über Vorschau, Autostart und Gast-Hinweis bis zum
  Aufräumen mit `setup.sh --cleanup`, mit vier Screenshots.
- **Handbuch**: [Installation](docs/de/installation.md#vorhandene-hblink3--freedmr--oder-adn-installation-übernehmen-seit-1320)
  zeigt jetzt auch, wo die übernommenen Muster und Trunks im Adminbereich landen (neuer Screenshot *Muster „Migrated: BRIDGE-DL“
  mit FreeRadioID aus*); [Adminbereich → 📥 Import](docs/de/adminbereich.md#-import) zeigt die Bridge als Pattern mit eigenem Passwort.
- Am Programm ändert sich nichts.

**Technik**
- Neue Bilder `docs/images/admin-migration-muster.png` und `docs/images/admin-import-patterns.png` (Playwright, echtes Dashboard
  mit der übernommenen Beispiel-Konfiguration).

## [1.32.0] – 2026-12-09

### 🚚 Umzug von HBlink3, FreeDMR und ADN direkt im Initial-Installer

**Was neu ist**
- `sudo ./scripts/setup.sh` hat einen neuen **Schritt 4 „Vorhandene HBlink3-/FreeDMR-/ADN-Installationen“**. Das Setup sucht
  selbst in `/opt`, `/srv`, `/usr/local`, `/etc`, `/home`, `/root` und `/var/lib` nach `hblink.cfg`, `freedmr.cfg` und
  ADN-YAML-Dateien, nimmt die `rules.py` daneben mit und erkennt die zugehörigen **systemd-Dienste** und **Docker-Container**
  (läuft / Autostart an). Beispieldateien, Test-Ordner und andere HBlink4-Kopien werden übersprungen.
- Es zeigt eine **deutsche Vorschau** von allem, was übernommen wird – DMR-Port, Standard-Passwort (nur als `••••••••`),
  Talkgroups pro Zeitschlitz (auch aus den Konferenz-Brücken der `rules.py`), Hang-Time, Pings, OpenBridge-Trunks, Links,
  Sperrliste und Muster – sowie was HBlink4 nicht braucht und warum. Erst nach **J** wird etwas übernommen.
- Port, Passwort und Talkgroups werden zur **Vorgabe der folgenden Fragen** und lassen sich dort noch ändern; alles andere
  schreibt das Setup nach der Zusammenfassung direkt in die Einstellungs-Datenbank – mit derselben Prüfung wie im Adminbereich.
- **Alte Installation sauber aus dem Autostart, nichts gelöscht:** Die alten Dienste werden gestoppt und deaktiviert
  (`systemctl stop` + `disable`), Docker-Container gestoppt und auf `--restart=no` gesetzt – vor dem Start von HBlink4, damit der
  DMR-Port frei ist. Ordner, Konfiguration und Unit-Dateien bleiben unverändert. Eine Kopie der alten `hblink.cfg`, `rules.py`
  und Unit-Dateien liegt zusätzlich unter `dashboard/data/migration/`.
- **Altlasten bereinigen** als eigene Funktion: Läuft HBlink4, entfernt `sudo ./scripts/setup.sh --cleanup` die übernommene
  alte Installation endgültig – Programmordner, Unit-Dateien, Docker-Container (das Image bleibt). Vorher zeigt es genau, was
  verschwindet, sichert die alte Konfiguration als `altlasten-<Datum>.tar.gz` und verlangt die Eingabe **ENTFERNEN**.
  Systemordner, Home-Verzeichnisse und das HBlink4-Verzeichnis werden nie gelöscht. `--migration-status` zeigt, was übernommen
  wurde und was noch da ist.
- **FreeRadioID-Gast-Falle richtig abgebildet:** Ein weiterer `MASTER` des alten Servers mit festen IDs in
  `REG_ACL: PERMIT:…` (typisch eine Bridge oder ein anderer Server) wird zum **Muster** „Migrated: …“ mit diesen IDs, ihrem
  eigenen Passwort und **FreeRadioID aus**. Ohne das würde sich die Gegenstelle nur mit dem Server-Passwort anmelden, wäre
  FreeRadioID-**Gast**, und HBlink4 verwürfe ihre Pakete außerhalb der Gast-Talkgroups („Inbound routing denied“). Hat der
  Haupt-Master feste IDs, behalten diese Stationen ebenso volle Rechte. Das gilt auch für den **📥 Import** im Adminbereich.
  Im Zugangs-Schritt weist das Setup nach einer Übernahme zusätzlich darauf hin.
- Ohne Rückfragen (`HB4_ANSWERS`): neue Schlüssel `migrate` (`false` = Vorgabe, `true` = erste gefundene, oder die Nummer) und
  `migrate_autostart_off` (Vorgabe `true`).
- Die Einrichtung hat jetzt **elf** statt zehn Schritte.

**Technik**
- Neu: `scripts/setup_migrate.py` (`scan`, `list`, `show`, `defaults`, `finish [--autostart-off]`, `status`, `cleanup [--yes] [--force]`)
  nutzt den vorhandenen Konverter `dashboard/converter.py`; Einstellungen gehen über `SettingsStore.update()` inklusive
  OpenBridge-, Link- und Muster-Prüfung. Aufzeichnung in `dashboard/data/migration/migration.json` (600).
- `dashboard/converter.py`: `_master_pattern()` macht aus `MASTER`-Abschnitten mit `REG_ACL: PERMIT` (bis 500 IDs) Muster mit
  `freeradioid: false`; ohne Talkgroup-Listen `trust: true`.
- `scripts/setup.sh`: Schritt 4, Zeile *Übernahme* in der Zusammenfassung, `--cleanup` und `--migration-status`.
- Tests: 43 neue in `tests/test_setup_migrate.py` (Suche, Vorschau, Gast-Falle mit `RepeaterMatcher`/`FreeRadioIDAuth`,
  Übernahme, Autostart ohne Löschen, Bereinigung mit Schutz der Systemordner, Ende-zu-Ende-Lauf von `setup.sh`).
- Doku: [docs/de/installation.md](docs/de/installation.md#vorhandene-hblink3--freedmr--oder-adn-installation-übernehmen-seit-1320)
  mit drei Screenshots, [docs/de/anleitungen.md](docs/de/anleitungen.md#2-von-hblink3-freedmr-oder-adn-umziehen),
  [docs/de/adminbereich.md](docs/de/adminbereich.md#-import), Schritt-für-Schritt-Anleitung, `scripts/README.md`, `readme.md`.

## [1.31.0] – 2026-12-06

### 📐 Live-Ansicht schlanker – 1080p ohne Scrollen

**Was neu ist**
- Die Live-Ansicht passt jetzt in einem Browser auf einem **1080p-Bildschirm** (sichtbar etwa 1920 × 950) **ganz ohne Scrollen**
  ins Fenster. Bisher war die Seite dort rund 76 Pixel zu hoch, weil die Fußzeile unter dem Raster hing.
- Das Raster rechnet die **Fußzeile mit ein** und gleicht übrige Ränder automatisch aus; die Fußzeile ist in der Live-Ansicht schmaler.
- **Schlanker:** weniger Abstand unter der Statusleiste, Blöcke mit 10 statt 12 Pixel Abstand, kleinere Innenabstände,
  **Stationen** und **Verbunden** mit flacheren Zeilen (Avatar 32 statt 38 Pixel), die Zeile **Zuletzt** im Funkgerät immer einzeilig.
- Kleine Fenster bleiben lesbar: Bei sehr niedrigen Fenstern (unter etwa 650 Pixel Höhe, bzw. unter 1500 Pixel Breite etwas früher)
  hält das Raster eine Mindesthöhe und die Seite scrollt, statt das Funkgerät abzuschneiden. Tablet-Vorlage *Hotspot*: Funkgerät
  15 statt 13 Zeilen hoch; am Handy hochkant etwas höhere Zeilen, damit beide Zeitschlitze ganz zu sehen sind.

**Technik**
- `n8-live.js` `size()`: Höhe = Fenster − Rasteroberkante − Fußzeile, danach Ausgleich über `scrollHeight`; Mindestzeilenhöhe je
  Geräteklasse (Desktop 17 bzw. 20 Pixel unter 1500 Pixel Breite, Tablet 18, Handy hochkant 30, quer 13).
- `n8-live.css`: `body.lv-on .site-footer`, `body.lv-on #tabLive`, schmalere `.lv-card`/`.lv-head`/`.st-row`/`.lk-row`.
- Test `test_live_view_fits_the_window_with_footer`. Doku: [docs/de/dashboard.md](docs/de/dashboard.md#-live-ansicht--wie-der-n8-hotspot-seit-1280) mit Screenshot bei 1920 × 950.

## [1.30.0] – 2026-12-06

### 📡 Verbundene Stationen statt Ereignisse in der Live-Ansicht

**Was neu ist**
- Rechts in der Live-Ansicht steht jetzt der Block **📡 Verbunden**: alle verbundenen Stationen als sortierte Liste – zuerst
  **↔️ Bridges** (OpenBridge-Trunks, ausgehende Links und Netzwerk-Peers), dann **📶 Repeater**, **📱 Hotspots**, **📲 Apps** und
  zum Schluss **❔ Sonstige**. Jede Gruppe hat eine Überschrift mit Anzahl und eine eigene Farbe; innerhalb der Gruppe geht es nach Rufzeichen.
- Jede Zeile zeigt Rufzeichen, Standort oder Software (z. B. Z3DMR), die Talkgroups pro Zeitschlitz, das FreeRadioID-Abzeichen,
  das 👑/🛡️-Abzeichen und **wie lange die Station schon verbunden ist**. Wer gerade sendet oder Verkehr bekommt, leuchtet.
- Filter oben: **Alle / ↔️ / 📶 / 📱 / 📲**. Ein Klick öffnet die Detailansicht des Repeaters bzw. den Tab **OpenBridge**.
- **Die Ereignisse sind aus allen Vorlagen verschwunden.** In den Vorlagen *Hotspot*, *Leitstelle*, *Cockpit* (Desktop),
  *Hotspot* (Tablet) und *Hotspot* (Handy quer) steht an ihrer Stelle **Verbunden**; die Tablet-Vorlage *Systeme* zeigt stattdessen
  *Zuletzt gehört*, die Handy-Vorlage *Hörer* heißt jetzt *Verbunden*. Wer die Ereignisse doch möchte, holt sie unter
  Admin → 🧩 Live-Ansicht mit **Block hinzufügen** zurück.
- **Gespeicherte eigene Anordnungen bleiben unverändert.** Wer schon eine eigene Anordnung mit Ereignissen gespeichert hat, tauscht
  sie im Block-Menü gegen *Verbunden* oder nimmt die Vorlage neu.

**Technik**
- `dashboard/liveview.py`: neuer Block `linked`, Vorlagen umgestellt. `n8-live.js`: `renderLinked()` (Gruppen `bridge`, `repeater`,
  `hotspot`, `app`, `other`, Daten aus `state.openbridges`, `state.outbounds`, `state.repeaters`, laufende Gespräche aus `state.streams`);
  Stile `.lk-*` in `n8-live.css`; deutsche Texte in `i18n-dashboard.js`.
- Tests: 2 neue in `tests/test_liveview.py` (keine Vorlage mit Ereignissen, Reihenfolge der Gruppen). Doku: [docs/de/dashboard.md](docs/de/dashboard.md#-live-ansicht--wie-der-n8-hotspot-seit-1280),
  [docs/de/adminbereich.md](docs/de/adminbereich.md#-live-ansicht-seit-1280).

## [1.29.1] – 2026-12-06

### 🧰 N8 Guard 1.2.1 – Pfade ohne Rücksicht auf Groß-/Kleinschreibung

**Was neu ist**
- `n8_guard.py` ist jetzt **1.2.1** und wieder dieselbe Datei wie im Portal (adn-frn-server 2.79.0), im N8-HotSpot (3.5.2) und
  in den anderen N8-Systemen.
- Die Pfade mit größerer Grenze (`big=…`, seit 1.2) gelten jetzt **ohne Rücksicht auf Groß-/Kleinschreibung**. Das Portal braucht
  das für ActiveSync und EWS (`/Microsoft-Server-ActiveSync`, `/EWS/Exchange.asmx`); für HBlink4-FreeRadioID ändert sich an den Grenzen nichts.

**Technik**
- Test: `test_big_body_prefix_ignores_case` (`tests/test_n8_guard.py`).
- Doku: [Sicherheit → N8 Guard](docs/de/sicherheit.md).

## [1.29.0] – 2026-12-06

### 🛡️ Härtung wie im N8-HotSpot – strenge Content-Security-Policy, WebSocket nur von der eigenen Seite

Die Sicherheitsfixes aus N8-HotSpot 3.0–3.5 sind jetzt auch in HBlink4-FreeRadioID.

**🛡️ Kein Inline-Code mehr – `script-src 'self'`**
- Dashboard und APRS-Karte laufen mit einer Content-Security-Policy **ohne `'unsafe-inline'`** für Skripte. Der Browser führt
  nur noch Skripte aus, die als Datei vom Dashboard kommen. Sollte jemals HTML in die Seite gelangen (Talker Alias, Rufzeichen,
  Stationsname aus der ID-Datenbank), läuft darin enthaltener Code nicht – eine zweite Schutzschicht neben dem Escapen.
- Alle **132 Inline-Handler** (`onclick`, `onchange`, `oninput`, `onsubmit`, `ontoggle`, `onkeydown`, `onerror`) in
  `dashboard.html`, `aprs.html` und der neuen Live-Ansicht `n8-live.js` (1.28.0) sind ersetzt durch `data-click` / `data-change` / `data-input` / `data-submit` /
  `data-toggle` / `data-enter` mit den Werten als JSON in `data-args`. Ein kleiner Verteiler in der neuen Datei
  `static/act.js` ruft die Funktion auf – auch an den Eltern-Elementen, wie echte Handler; `data-stop` ersetzt
  `event.stopPropagation()`, `data-err` das `onerror` an Avataren und Site-Icons.
- Die großen Inline-Skripte stehen jetzt in eigenen Dateien: `static/dashboard.js` (Dashboard), `static/aprs.js` (Karte),
  `static/dashboard-boot.js` und `static/aprs-boot.js` (Sprachumschalter, Schlagzeilen).
- Kurze Ausdrücke aus den Handlern (z. B. „alle anzeigen“, Passwort zeigen, Farbwähler, OpenBridge-Editor) sind jetzt benannte
  Funktionen am Ende von `dashboard.js`.
- `n8_security.py` bleibt die gemeinsame Datei aller N8-Systeme; das Dashboard verschärft die Regel in `server.py`.
- Im Browser geprüft: Live (mit der neuen Live-Ansicht), Statistik, OpenBridge, Talkgroups und **alle Admin-Seiten** sowie Impressum und Datenschutz ohne
  eine einzige CSP-Meldung; Links hinzufügen und bearbeiten, Passwort zeigen, Einstellungsbereiche wechseln und Regler laufen
  über den neuen Verteiler.

**🐞 Nebenbei behoben**
- IDs und Talkgroups landeten als Text in JavaScript-Strings im HTML (`'${escapeHtml(t.id)}'`) – ein Apostroph hätte den Knopf
  zerbrochen. Jetzt stehen alle Argumente sauber maskiert als JSON in `data-args`.
- Verbundene Systeme und anklickbare IDs reagieren jetzt auch auf **Enter**, wenn sie mit der Tastatur angewählt sind.

**🔌 WebSocket nur von der eigenen Seite**
- `/ws` und `/api/aprs/ws` prüfen jetzt den `Origin` des Browsers. Eine **fremde Webseite** wird mit Close-Code **4403**
  abgewiesen (Schutz gegen Cross-Site WebSocket Hijacking).
- Wird die **öffentliche Ansicht abgeschaltet** (Einstellungen → Zugang), trennt das Dashboard **sofort** alle Live-Verbindungen
  ohne Anmeldung – bisher liefen sie weiter, bis der Besucher die Seite neu lud.

**⚡ Live-Meldungen einmal serialisiert, parallel gesendet**
- Alle Live-Meldungen (Rufe, Status, Talkgroups, Avatare, Einstellungen, Statistik) laufen über einen gemeinsamen Versand:
  **einmal** serialisiert, einmal für alle Nicht-Admins um IP-Adressen gekürzt, **parallel** an alle Browser. Bisher wurde
  nacheinander gesendet – ein hängender Browser hielt alle anderen auf.
- Wer **5 Sekunden** lang nichts abnimmt (hängendes Handy, schlechtes WLAN), wird getrennt und verbindet sich von selbst neu.
  Das gilt auch für die APRS-Karte.

**📦 Kleinere Anfragen, Portal-Feed nacheinander**
- Größte Anfrage von **256 MB auf 4 MB** gesenkt – auch ohne Längenangabe (chunked) wird mitgezählt. Nur das Hochladen einer
  Sicherung zum Prüfen (`/api/admin/backup/inspect`) darf weiter bis 256 MB groß sein.
- Portal-Feed (`/api/n8/feed`): höchstens **256 KB**, Anfragen werden **nacheinander** entschlüsselt (jede kostet ein scrypt
  mit 16 MB Speicher, auch eine mit falschem Schlüssel).

**⚖️ Fußzeile**
- „Impressum · Datenschutz“ hat in der Fußzeile jetzt sicheren Abstand (`.site-footer .n8legal-links`).

**🧰 Gemeinsame Dateien**
- **N8 Guard 1.2** (`dashboard/n8_guard.py`, in allen N8-Systemen gleich): neuer Parameter `big` – einzelne Pfade dürfen
  größere Anfragen schicken, alles andere bleibt klein.
- **N8 Admin-Kit** (`scripts/n8-admin.sh`) auf den Stand des N8-HotSpot gebracht: Unter `set -euo pipefail` konnten
  `fix-perms`, Keep-Alive und Absturz-Wächter auf einer frischen Installation still abbrechen (fehlende Unit oder Datei).
  Jetzt abgesichert – wie im Hotspot seit 3.2.1/3.2.2.

**🧪 Tests & Doku**
- Neu `tests/test_hardening_129.py`: keine Inline-Handler/-Skripte, jede genannte Funktion existiert global, CSP-Header
  `script-src 'self'`, WebSocket 4403 von fremder Seite, öffentliche Ansicht aus → anonyme Verbindung mit 4401 getrennt,
  413 über 4 MB, Sicherung prüfen weiter möglich, langsamer Browser wird getrennt, Portal-Feed begrenzt und nacheinander.
- Tests, die Skriptteile in `dashboard.html` suchten, lesen jetzt `dashboard.js`.
- Doku: [Sicherheit](docs/de/sicherheit.md).

## [1.28.0] – 2026-12-06

### 🧩 Live-Ansicht wie der N8-HotSpot – Blöcke und Anordnung wie im N8 Client

**Was neu ist**
- Der Tab **🎙️ Live** sieht jetzt aus wie das Dashboard des **N8-HotSpot**: ein **📻 Funkgerät** mit Display pro Zeitschlitz
  (wer spricht, Name, Talkgroup, Dauer, Quelle, sonst *Bereit*), LEDs, der Zeile **Zuletzt**, einer Infozeile und der
  Statistik-Leiste **Heute** (Gespräche, Sprechzeit, Stationen, Talkgroups).
- **Sieben Gehäuse-Designs** wie im HotSpot: N8 Night, Bernstein-LCD, Grün-LCD, OLED Schwarz, Feldfunk Oliv, Arktis Weiß und
  Röhre & Holz.
- **📊 Anzeige** unter dem Funkgerät, wählbar: **Wasserfall** (beide Zeitschlitze, zwei Minuten), **Aktivität** (fünf Minuten),
  **Talkgroups heute** und **Letzte Durchgänge**.
- **👥 Stationen** mit Talkgroup-Chips, Filter *Alle / Lokal / Netz* und den Talkgroups des Tages; **💬 Ereignisse** zeigen jedes
  Gespräch als Sprechblase, dazu Systeme, die sich verbinden oder trennen.
- Die Live-Ansicht füllt das Fenster: ein Raster aus **12 × 24** Feldern, jeder Block scrollt in sich. Die bisherigen Teile –
  **Kennzahlen**, **Zuletzt gehört**, **Verbundene Systeme** und **Server-Protokoll** – gibt es weiter als Blöcke.
- Besucher können **Design und Anzeige selbst wählen** (Klick auf den Namen am Funkgerät); die Wahl bleibt in ihrem Browser.
- **Zuletzt gehört** zeigt jetzt bis zu 30 Einträge mit Dauer; der Umschalter *Alle / 🎙️ On air* sitzt im Kopf des Blocks.

**Neuer Punkt im Adminbereich: 🎨 Darstellung → 🧩 Live-Ansicht**
- Bedienung wie das Layout im **N8 Client**: je eine Anordnung für **Desktop**, **Tablet**, **Handy hochkant** und **Handy quer**
  (das Dashboard erkennt die Klasse an der Fenstergröße).
- **Vorlagen** je Geräteklasse – am Desktop *Hotspot* (Standard), *Leitstelle*, *Cockpit*, *Systeme* und *Klassisch* (wie vor
  1.28), am Handy u. a. *Hörer*.
- **Ziehen** zum Verschieben, **auf einen anderen Block ziehen** zum Tauschen, **Griff unten rechts** für die Größe; ein Klick
  öffnet das Block-Menü mit *Tauschen gegen …*, *Nimmt den Platz ein* und *Block entfernen*; **Block hinzufügen** setzt einen
  fehlenden Block auf den ersten freien Platz; **Standard** setzt die Geräteklasse zurück.
- Dazu Standard-**Design** und -**Anzeige**, ob Besucher sie ändern dürfen, und welche Teile das Funkgerät zeigt (LEDs, Zuletzt,
  Infozeile, Heute).

**Technik**
- Neu: `dashboard/liveview.py` (Blöcke, Vorlagen, Prüfung `clean_layout()` – keine Überlappung, nichts außerhalb des Rasters,
  Mindestgrößen), `dashboard/static/n8-live.js` und `n8-live.css`.
- Neue Einstellungen in SQLite: `live.layout` (nur Geräteklassen, die vom Standard abweichen), `live.skin`, `live.viz`,
  `live.visitor_choice`, `live.radio.{leds,heard,info,today}`; eigene Prüfungen über `CUSTOM_VALIDATORS` in
  `hblink4/settings_db.py`. `/api/config` liefert `live` und `live_meta`.
- Last-Heard-Einträge tragen jetzt `start`, `connection_type` und `duration`; `LAST_HEARD_MAX = 30`.
- Tests: `tests/test_liveview.py` (28 Tests). Doku: [docs/de/dashboard.md](docs/de/dashboard.md#-live-ansicht--wie-der-n8-hotspot-seit-1280),
  [docs/de/adminbereich.md](docs/de/adminbereich.md#-live-ansicht-seit-1280), Anleitung Schritt 11.

## [1.27.0] – 2026-12-04

### 👑 Abzeichen an den Stationen – wie im N8-Client und im N8-Portal

**Was neu ist**
- Stationen, deren **DMR-ID zu einem Dashboard-Konto** gehört, tragen vor dem Rufzeichen ein Abzeichen: 👑 *Server owner* (gelb)
  für den Superadmin, 🛡️ *Admin* (blau) für Admins. Dieselben Zeichen und Farben wie an den FRN-Stationen im N8-Client (ab 1.35.0)
  und im N8-Portal (ab 2.77.0, dort zusätzlich ⭐ *Room owner*).
- Zu sehen in **Last Heard**, in den **Zeitschlitzen**, bei den **verbundenen Repeatern/Hotspots** (9-stellige IDs mit zwei
  angehängten Ziffern zählen zur 7-stelligen DMR-ID) und überall, wo eine ID anklickbar ist.
- Benutzer ohne Admin-Rolle und **gesperrte Konten** bekommen keins. Die DMR-ID trägst du unter 👥 *Users* ein.

**Technik**
- `AuthStore.station_roles()`, öffentliche API `GET /api/station-roles` (nur DMR-ID → Abzeichen, keine Kontonamen); das Dashboard
  lädt sie beim Start und alle 2 Minuten. Test `TestStationRoles`.

## [1.26.0] – 2026-12-02

### 🆘 Notzugang vom Portal

**Was neu ist**
- HBlink4-FreeRadioID nimmt den **Notzugang des N8-Portals** an: einen Admin-Zugang für den Notfall, wenn die eigenen Konten kaputt, vergessen
  oder gesperrt sind. Festgelegt wird er im Portal (adn-frn-server ab 2.71: 🔐 Admin → 👥 Benutzer & Zugang → 🆘 Notzugang).
- Er kommt mit dem **Portal-Feed** – verschlüsselt und signiert mit dem Sync-Schlüssel, nur aus einer gültigen Anfrage des Portals,
  **nur als scrypt-Hash**, nie als Passwort. Jeder Stand trägt eine Revision; nur eine neuere wird übernommen, ein alter Stand hebt
  keinen Widerruf auf. Unvernünftige scrypt-Werte werden abgelehnt.
- **Anmelden** im normalen Anmeldefenster: Scheitert die normale Anmeldung und passen Name und Passwort zum Notzugang, entsteht beim
  ersten Gebrauch ein Admin-Konto mit seinem Namen (Anzeigename „🆘 Notzugang“, ohne nutzbares eigenes Passwort). Wo eine gefährliche Aktion das Passwort noch einmal verlangt, gilt das Passwort des Notzugangs.
- **5 falsche Passwörter in 15 Minuten** sperren den Notzugang 15 Minuten.
- **Widerruf im Portal** löscht das angelegte Konto samt Sitzungen, sobald der neue Stand ankommt.
- Jede Anmeldung und jede Sperre meldet HBlink4-FreeRadioID mit der nächsten Zusammenfassung (mit Push sofort) ans Portal – dort Protokoll und
  🔔 Sicherheits-Mail an die Admins. Die Rückmeldung erscheint nie öffentlich.

**Neuer Punkt im Adminbereich: 👥 Benutzer & Zugang → 🆘 Notzugang**
- Zeigt, ob ein Notzugang da ist (Konto, wer ihn wann festgelegt hat, wann er ankam), ob er gerade gesperrt ist, und die letzten
  Ereignisse. **„Notzugang vom Portal auf diesem System annehmen“** (Standard: an) lehnt ihn ab; ein angelegtes Konto wird dann gelöscht.

**Technik**
- Neu: `dashboard/n8_emergency.py` und `dashboard/static/n8-emergency.js` (**N8 Notzugang 1.0**, in allen N8-Repositorys gleich); Zustand unter `n8.emergency` in der Datenbank;
  API `GET/POST /api/admin/emergency`.
- Tests: `tests/test_emergency.py`. Doku: [docs/de/notzugang.md](docs/de/notzugang.md).

## [1.25.0] – 2026-12-02

### 🔒 Sicherheit verbessert · 🧹 wöchentliche Datenbank-Pflege

- **🧹 Datenbank einmal pro Woche pflegen** (N8 DB-Wartung 1.1, neu in diesem System): Prüfen, Verkleinern (`VACUUM` beim ersten Mal,
  danach `incremental_vacuum`), `ANALYZE`/`PRAGMA optimize`, `-wal` leeren – in der Nacht von Samstag auf Sonntag um 04:00, verpasst
  spätestens nach 8 Tagen. Ergebnis in `dbmaint.json` im Datenordner und im Dienstprotokoll.
- **N8 Guard 1.1:** Auch Anfragen ohne Längenangabe (`Transfer-Encoding: chunked`) werden beim Eintreffen gezählt und über der
  Grenze mit `413` abgewiesen – sie können den Speicher nicht mehr füllen.
- **N8 Admin-Kit angeglichen:** `scripts/n8-admin.sh` und `n8_admin.py` sind wieder in allen N8-Systemen gleich. Die Root-Helfer
  (Keep-Alive, Absturz-Wächter, Rechte) fassen den Datenordner nur noch mit den Rechten des Dienstes an und folgen keinem Symlink (aus
  N8 Gateway 0.10.1). Dazu (Keep-Alive fragt
  Ports nur beim Kernel ab, harmlose Journal-Zeilen werden im Absturzbericht nur gezählt, längere Zeit für „Berechtigungen korrigieren“,
  Demo-Absturzprotokolle).
- Doku: *Sicherheit* um „Datenbank-Pflege einmal pro Woche“ ergänzt.
- Tests: `tests/test_n8_hardening.py` (DB-Pflege), `tests/test_n8_guard.py` (Anfragen ohne Längenangabe).
- Gepflegt werden `dashboard.db` und `aprs.db` – über die offenen Verbindungen des Dashboards.

## [1.24.0] – 2026-12-02

### 🔐 Kommunikation zwischen den N8-Systemen nur noch verschlüsselt

**Bestandsaufnahme – welche Verbindungen es zwischen HBlink4-FreeRadioID und den anderen N8-Systemen gibt**
- 📰 **Portal-Feed, Abruf** (N8-Portal → HBlink4): war schon Ende-zu-Ende mit dem Sync-Schlüssel verschlüsselt, wurde aber auch über
  unverschlüsseltes HTTP angenommen.
- ⚡ **Portal-Feed, Push** (HBlink4 → N8-Portal): Ende-zu-Ende verschlüsselt, das Push-Ziel durfte aber eine `http://`-Adresse sein.
- ⚖️ **Impressum & Datenschutz** (HBlink4 → N8-Portal): nur `https://` (außer localhost), Weiterleitungen auf `http://` wurden aber gefolgt.
- 📰 **News-Ticker** (HBlink4 → N8-Portal): erlaubte `http://`.
- 🛡️ **FreeRadioID-Login** (DMR-Server → freeradioid.net): `https://` als Vorgabe, eine `http://`-Adresse in der Konfiguration wäre aber
  benutzt worden – der erwartete Anmelde-Hash wäre dann im Klartext gereist.
- 🔌 **DMR-Server ↔ Dashboard**: Unix-Socket (verlässt den Rechner nicht); per TCP über das Netz ohne Verschlüsselung.
- 📡 **HomeBrew, OpenBridge, APRS-IS**: Funkprotokolle ohne Verschlüsselung – bewusst **nicht** verändert, damit Repeater, Hotspots und
  Fremdnetze (FreeDMR, Funkerportal, Kunze-Testserver, APRS-IS) verbunden bleiben.

**Neu: N8 Transport 1.0 (`dashboard/n8_transport.py`, gemeinsamer Baustein für alle N8-Systeme)**
- **Nur `https://`** für N8-Verbindungen – `http://` nur zu diesem Rechner (localhost, 127.0.0.1, ::1), beim Abruf durch das Portal auch
  zu Adressen im eigenen Netz (N8 Hotspot, N8 Gateway im LAN). Ein Name gilt nie als „eigenes Netz“, nur eine echte LAN-IP.
- **Zertifikat wird geprüft**: Zertifikatskette (System-CAs) und Hostname, mindestens **TLS 1.2**.
- **Keine Herabstufung**: Weiterleitungen von `https://` auf `http://` (oder von localhost ins Internet) werden abgelehnt.
- **Eingehend**: `request_is_secure()` – HTTPS direkt, über einen Reverse-Proxy mit `X-Forwarded-Proto: https`, oder von diesem Rechner
  ohne Proxy.
- Nur Standardbibliothek.

**Umgestellt**
- `n8feed.py`: Abruf (Portal-Seite) und Push über N8 Transport; ein Push-Ziel mit `http://` wird nicht beliefert (Fehler im Status), der
  Abruf über HTTP läuft dann weiter. Neuer Parameter `strict` für `Pusher` und `fetch()`.
- **Portal-Feed nur über HTTPS:** `POST /api/n8/feed` ohne HTTPS (und nicht von diesem Rechner) → **403** „only over HTTPS – enter the
  address with https:// in the portal“. Das Portal zeigt diesen Grund am Widget. Der Inhalt war und bleibt zusätzlich Ende-zu-Ende verschlüsselt –
  HTTPS schützt jetzt auch Adresse, Zeit und Größe.
- `n8_ticker.py` → **N8 Ticker 1.1.0**: nur HTTPS mit Zertifikatsprüfung, `http://`-Portal wird nicht abgefragt.
- `n8_legal.py` → **N8 Legal 1.2.0**: Abruf über N8 Transport (Zertifikatsprüfung, keine Weiterleitung auf `http://`).
- `hblink4/freeradioid.py`: FreeRadioID-Login nur über HTTPS mit Zertifikatsprüfung (TLS ≥ 1.2); eine `http://`-Adresse wird
  abgelehnt (Fehler im Log) und die Vorgabe `https://freeradioid.net/api/adn-login.php` benutzt. Nur `http://localhost` bleibt für Tests erlaubt.

**Neuer Schalter „Nur verschlüsselte N8-Verbindungen“** (`n8.encrypted_only`, Standard **an**)
- Unter *🌐 Netz, Ports & Domains → 🔐 Verschlüsselung* und *Einstellungen → Dashboard-Zugang*. Ausschalten ist nur ein sichtbarer
  **Notbehelf** für ein N8-System ohne HTTPS (Portal-Feed und Ticker erlauben dann `http://`). Impressum & Datenschutz und der
  FreeRadioID-Login bleiben immer bei HTTPS. Jede Änderung steht im Protokoll.

**Neue Übersicht 🔐 Verschlüsselung** (*Admin → 🌐 Netz, Ports & Domains → 🔐 Verschlüsselung*, N8 Kit 1.8.0)
- Alle Verbindungen auf einen Blick mit Richtung und Ampel: 🟢 verschlüsselt · 🟡 Hinweis · 🔴 wird abgelehnt · ⚪ aus · ℹ️ Funkprotokoll.
- Gruppen: *Verbindungen zu anderen N8-Systemen*, *Partner & Downloads*, *Auf diesem Server & im Browser* (DMR-Server ↔ Dashboard,
  HTTPS des Dashboards und der APRS-Kartendomains), *Funkprotokolle*.
- Zeigt live, ob die letzte Anfrage des Portals über HTTPS kam, ob eine ohne HTTPS abgelehnt wurde und ob der Push klappt.
- Warnt, wenn DMR-Server und Dashboard per TCP über das Netz verbunden sind (dann nur im eigenen Netz oder über VPN).
- Neue API: `GET /api/admin/crypto`, `POST /api/admin/crypto/options` (nur Admins). Auch auf dem Handy gut lesbar.

**N8 Kit 1.8.0**
- `N8Kit.net.view(el, 'crypto', { req })` – dieselbe Ansicht für alle N8-Systeme, mit englischen Texten.

**🧩 Für die anderen N8-Systeme (adn-frn-server, N8 Crosslink, N8 Hotspot, N8 Gateway)**
- `n8_transport.py` neu dazulegen und `n8feed.py`, `n8_ticker.py`, `n8_legal.py`, `n8-kit.js` aus diesem Repository übernehmen
  (die Dateien sind gleich in allen Repositorys). Ohne `n8_transport.py` starten die drei Python-Bausteine nicht.
- Im Portal die Adresse von HBlink4-FreeRadioID mit **`https://`** eintragen (z. B. `https://dmr.die-n8schicht.de`).

**Doku**
- Handbuch [Sicherheit → Verschlüsselte Verbindungen](docs/de/sicherheit.md) mit Tabelle aller N8-Verbindungen und Screenshots,
  [Adminbereich → Netz, Ports & Domains](docs/de/adminbereich.md) um 🔐 Verschlüsselung ergänzt.
- Anleitung in neun Sprachen: neuer Schritt **10. Verbindungen verschlüsseln** mit Bild (Deutsch und Englisch).

**Tests**
- 41 neue Tests (`tests/test_n8_transport.py`): Adressen, Zertifikatsprüfung, Herabstufung bei Weiterleitung, eingehende Anfragen,
  Push/Abruf, Ticker, Legal, FreeRadioID, Server-Endpunkte, Schalter, Übersicht, N8 Kit. Insgesamt 468 Tests grün.

## [1.23.0] – 2026-12-01

### 📰 News-Ticker des Portals · ⚖️ Impressum & Datenschutz vom Portal übernehmen · ⚡ Widget im Portal live per Push

**📰 News-Ticker unter der Kopfzeile (N8 Kit 1.7.0)**
- Unter der Kopfzeile läuft eine schmale Leiste über die ganze Breite mit den **neuesten Schlagzeilen des N8-Portals** – wie im Live-Dashboard
  des adn-frn-server. Angeheftete zuerst, wichtige in Orange, mit Symbol und Datum; ein Klick öffnet die News, „Alle News →“ die Übersicht.
- Läuft langsam, hält unter der Maus und mit Tastaturfokus an, steht bei „Bewegung reduzieren“ still. Auf dem Handy kompakt (nur Symbol + Titel).
- **Ohne Anfrage aus dem Browser beim Portal:** HBlink4-FreeRadioID holt die Schlagzeilen selbst und reicht sie unter `GET /api/n8/ticker` weiter –
  höchstens alle 2 Minuten für alle Besucher zusammen, bedingt mit `If-None-Match` (ohne Änderung 304), bereinigt (nur bekannte Felder,
  nur http/https-Links, höchstens 15). Fällt das Portal aus, bleibt die letzte Liste bis zu einer Stunde stehen. Passt zur
  Content-Security-Policy (`connect-src 'self'`) und schickt keine Besucherdaten an Dritte.
- Die Leiste verschwindet, wenn das Portal den Ticker abschaltet oder keine News hat.
- Neuer gemeinsamer Baustein **N8 Ticker 1.0** (`dashboard/n8_ticker.py`, nur Standardbibliothek); `n8-kit.js` auf **N8 Kit 1.7.0**
  (`N8Kit.ticker`, Vorgabe für die Kopfzeile jetzt `.n8-topbar, .topbar`), Ticker-Stil in `n8-kit.css`.

**⚖️ Impressum & Datenschutz vom Portal übernehmen (N8 Legal 1.1)**
- **Standard: vom N8-Portal übernehmen** (`https://www.auf-der-nachtschicht.de`) – die Angaben werden nur noch am Portal gepflegt und
  sind in allen N8-Systemen gleich. Abschaltbar mit **✏️ Eigene Angaben** unter 🎨 Darstellung → ⚖️ Impressum & Datenschutz → 🔗 Quelle der Angaben.
- **Stündlicher Abgleich** (erster nach 1,5–5,5 Minuten) und **🔄 Jetzt abgleichen**: bedingter Abruf mit `ETag`/`If-None-Match` – hat
  sich am Portal nichts geändert, antwortet es mit **304, nichts wird übertragen**. Prüfsumme SHA-256, nur `https://`, höchstens 512 KB.
- Übernommene Angaben sind im Adminpanel nur zum Ansehen (🔒) mit Herkunft, Änderungs- und Prüfzeit; die Datenschutzerklärung entsteht
  weiter aus den Funktionen von HBlink4-FreeRadioID.
- Wer eigene, bestätigte Angaben hat, die vom Portal abweichen, behält sie beim ersten Abgleich automatisch („Eigene Angaben“).
- Neu: `GET /api/legal/export` (mit ETag, 304) – jedes N8-System kann selbst Quelle sein; `POST /api/admin/legal/source`,
  `POST /api/admin/legal/sync`. Zustand als `n8.legal.sync` in der Tabelle n8_kv.
- `n8_legal.py` und `n8-legal.js` auf **N8 Legal 1.1.0** (gleich wie im adn-frn-server 2.65.0).

**⚡ Widget im Portal live per Push**
- HBlink4-FreeRadioID meldet sich **selbst beim Portal**, sobald sich etwas ändert – das Widget auf der Portal-Seite ist damit **ohne Verzögerung live**.
  Nur bei echter Änderung (Fingerabdruck ohne Zeit), höchstens 1× je Sekunde, sonst alle 5 Minuten ein Lebenszeichen; das Portal fragt
  dann nur noch alle 15 Minuten. Deutlich **weniger Verkehr** als das bisherige Abfragen alle 30 Sekunden.
- Ziel und Takt kommen verschlüsselt mit jeder Anfrage des Portals (`data.push`, geprüft: http/https-Adresse auf `/api/n8/feed/push`,
  Widget-Nummer, Takt 1–60 s / 30–3600 s). Der Push ist N8PF1-verschlüsselt mit dem Sync-Schlüssel; kein Push vor der ersten Anfrage
  und keiner mehr 30 Minuten nach der letzten. Bei Fehlern wartet HBlink4-FreeRadioID länger (5 s bis 5 min), bei 403/404/410 bis zur nächsten Anfrage.
- Der kleine Push-Thread startet erst, wenn ein Portal fragt. Die Zahlen von heute kommen dafür höchstens alle 10 s aus der Datenbank.
- `dashboard/n8feed.py` gleich wie im adn-frn-server 2.66.0 (`Pusher`, `push_target_from`).

**🧪 Tests**
- `tests/test_n8_ticker.py` (seltener, bedingter, bereinigter Abruf, Ausfall, Adresswechsel), `tests/test_legal.py` (Übernahme vom
  Portal, 304 ohne Übertragung, nur ansehen, eigene Angaben, Export mit ETag, Ticker über den eigenen Server),
  `tests/test_portal_feed.py` (Push nur bei Änderung, Lebenszeichen, verschlüsselt, Widget-Nummer).
- Doku: [docs/de/dashboard.md](docs/de/dashboard.md) (Ticker), [docs/de/adminbereich.md](docs/de/adminbereich.md) (Push) und [docs/de/impressum-datenschutz.md](docs/de/impressum-datenschutz.md) mit neuen Screenshots (erfundene Demo-Daten).

## [1.22.0] – 2026-11-30

### ⚖️ Impressum und Datenschutzerklärung – auf jeder Seite, im Adminpanel pflegbar (N8 Legal, gleich in allen N8-Systemen)

**📄 Öffentliche Seiten**
- **`/impressum`** – Angaben nach § 5 DDG (Name, Anschrift, Kontakt), Verantwortlicher nach § 18 Abs. 2 MStV, Haftung für Inhalte und
  Links, Hinweis zur Verbraucherschlichtung.
- **`/datenschutz`** – Datenschutzerklärung mit Verantwortlichem, Server-Protokollen, Cookies (nur technisch notwendige: Sitzung,
  Sprache, Anzeige), Benutzerkonten, Funkbetrieb und Live-Anzeige (Rufzeichen/DMR-ID öffentlich), **Profilbilder von FreeRadioID.net** (vom Server geladen), **APRS-Karte** (90 Tage, Kartenkacheln von OpenStreetMap/OpenTopoMap), Statistiken, Hosting/TLS und den Rechten nach Art. 15–21 und 77 DSGVO.
- Beide Seiten werden **auf dem Server erzeugt** – lesbar ohne Anmeldung und ohne JavaScript, im N8-Design.
- In der **Fußzeile** des Dashboards stehen jetzt **„Impressum · Datenschutz“**, auf der **APRS-Karte** (Vollbild, auch unter den
  eigenen APRS-Domains) in der Zuordnungszeile unten rechts.

**⚙️ Adminpanel: 🎨 Darstellung → ⚖️ Impressum & Datenschutz**
- Betreiber & Anschrift (Name, Verein/Club/Firma, Straße, PLZ/Ort, Land, Rufzeichen), Kontakt & Verantwortung (E-Mail, Telefon,
  Verantwortlicher nach MStV, Register/USt-IdNr., Hosting-Anbieter), Zusatztext fürs Impressum.
- E-Mail wahlweise **verschleiert** (`info(at)…`, Vorgabe) oder als Mail-Link.
- Datenschutzerklärung als **Vorlage** (aus den Angaben und den Funktionen von HBlink4-FreeRadioID erzeugt, mit Ergänzung) oder als **eigener
  Text**; „📋 Vorlage übernehmen“ kopiert die Vorlage zum Anpassen. Texte in Markdown light, sicher umgewandelt (kein HTML/Script).
- **💾 Speichern & bestätigen**, **⟲ Standard**, Vorschau-Knöpfe; jede Änderung steht im Admin-Protokoll (`legal_changed`).
- Gespeichert als ein Wert in der SQLite-Datenbank des Dashboards.

**🔔 Vorbelegung und Hinweisbalken**
- Vorbelegt mit **Dennis Prohl · info(at)auf-der-nachtschicht.de** (Die N8schicht). Wer HBlink4-FreeRadioID selbst betreibt, trägt seine eigenen
  Angaben ein.
- Bis die Angaben **bestätigt** sind und Name, E-Mail und **Postanschrift** vorliegen, sehen Admins nach der Anmeldung einen
  **Hinweisbalken** („Jetzt prüfen“) und im Menü ein **!** – auch bestehende Installationen nach diesem Update.

**🧩 Technik**
- Neuer gemeinsamer Baustein **N8 Legal 1.0** (dashboard/n8_legal.py, dashboard/static/n8-legal.js) – dieselben Dateien in adn-frn-server, HBlink4-FreeRadioID, N8 Crosslink,
  N8-HotSpot und N8-Gateway.
- Neue Routen: `GET /impressum`, `GET /datenschutz`, `GET /api/legal`, `GET|POST /api/admin/legal`, `POST /api/admin/legal/reset`.
- Neuer Test `tests/test_legal.py`; neue Anleitung [docs/de/impressum-datenschutz.md](docs/de/impressum-datenschutz.md) mit
  Screenshots; `IMPRESSUM.md` im Repository.

## [1.21.1] – 2026-11-29

### 🛠️ Logo-Werkzeug robuster
- `tools/n8logos/brand.py` erkennt seine Markierungen für Logo und Familienleiste nur noch, wenn sie allein in einer Zeile am
  Seitenanfang bzw. -ende stehen. Eine Erwähnung im Text kann so nie mehr Inhalt entfernen (im adn-frn-server war das in 2.42 passiert;
  hier war keine Seite betroffen – geprüft).

## [1.21.0] – 2026-11-29

### 🌙 Das N8schicht-Logo-Set in Dashboard, APRS-Karte, Handbüchern, Doku und Anleitungen

**Anwendung**
- Ohne eigenes Logo zeigt die Kopfzeile das **HBlink4-Icon aus dem N8schicht-Logo-Set** (vorher das allgemeine N8schicht-Icon); auch
  `/branding/logo`, die Vorschau unter *Darstellung* und **↺ N8 logo** nehmen es. Die **APRS-Karte** zeigt das APRS-Icon des Sets.
- **Vollständiges Site-Icon-Set**: Favicon 16/32 und `/favicon.ico` (16/32/48) aus dem **Mini-Badge**, Apple-Touch-Icon 180, App-Icons
  192/512 und `site.webmanifest` aus dem vollen Icon – für Dashboard (`dashboard/static/n8logos/icons/hblink4/`) und APRS-Karte
  (`…/icons/aprs/`). Das Favicon ohne eigenes Bild ist jetzt das Mini-Badge statt des großen Logos. Eigene Bilder unter *Darstellung* gehen weiter vor.
- Neue Route `GET /favicon.ico`.

**Handbücher, Doku und Anleitungen**
- Jede Seite unter `docs/de/` beginnt mit dem **breiten Logo** (HBlink4 DMR, bei `aprs.md` N8 APRS), jede Anleitung in allen neun
  Sprachen ebenso; unten die Leiste **„Teil der N8schicht-Familie“** mit den verlinkten Mini-Badges aller Projekte (auch unter `readme.md`).
- Werkzeug **`tools/n8logos/brand.py`** (gleich in allen N8schicht-Projekten): `icons` erzeugt das Site-Icon-Set, `docs` setzt Logo und
  Familienleiste wiederholbar zwischen `<!-- n8logo -->` und `<!-- n8family -->`. Bilder unter `docs/images/n8logos/`.
- Doku *Adminbereich → Darstellung* mit dem neuen Bild `n8-app-icons.png`; neue Screenshots Dashboard (Desktop und Handy).
- Test `tests/test_brand.py`.

## [1.20.0] – 2026-11-29

### 🔗 Die N8-Systeme über Kreuz in der Link-Liste · ⚡ Updates starten nur geänderte Dienste neu · 🌙 N8schicht-Logo-Set

**🔗 Link-Liste über Kreuz (wie Master & Backup)**
- Zeigt die Portal-Seite eines adn-frn-server (ab 2.39.0) dieses Dashboard als Widget, schickt sie bei jedem Abruf die **Links des
  N8-Netzes** mit: das Portal selbst (bei Master & Backup beide) und alle anderen Systeme mit Widget (N8 Crosslink, N8 Hotspot, N8 Gateway).
- Sie stehen **oben in der Link-Liste**, jeweils mit dem **Logo des Systems** (Mini-Badge aus dem N8schicht-Logo-Set) – ein Klick und man ist
  im anderen System. Eigene Links folgen darunter, doppelte Adressen nur einmal.
- Nur aus einer gültigen, mit dem Sync-Schlüssel verschlüsselten Anfrage; geprüft (bekannte Systeme, nur http/https, höchstens 8),
  gespeichert in `<data>/n8net.json`, nach 24 h ohne Abruf wieder weg. Systeme nur im LAN (Hotspot, Gateway) sehen nur Besucher aus dem LAN.
- `dashboard/n8feed.py` (in allen N8-Systemen gleich): `answer_request(…, on_data)`, `links_from()`, `NetLinks`.

**⚡ Update: nur geänderte Dienste neu starten (N8 Admin-Kit, in allen N8schicht-Projekten gleich)**
- `scripts/n8-admin.sh update` startet nicht mehr pauschal beide Dienste neu, sondern nur, was sich geändert hat:
  - **hblink4** (DMR-Server) nur bei Änderungen an `hblink4/`, `run_hblink.py`, `requirements.txt`, `pyproject.toml` oder seiner Unit –
    ändert ein Update nur das Dashboard, **bleiben alle Repeater, Hotspots und OpenBridges verbunden**;
  - **hblink4-dash** bei Änderungen an `dashboard/`, `hblink4/`, `run_dashboard.py`, den Requirements oder `VERSION`;
  - Doku, Tests, Skripte: kein Neustart. Ein Dienst, der nicht läuft (aber aktiviert ist), wird gestartet.
- Grundlage: `git diff` alter → neuer Stand, Prüfsummen der systemd-Units (samt Drop-ins) und beobachteter Dateien vor und nach dem Update,
  `n8_need_restart` für Nacharbeiten. Im Protokoll je Dienst der Grund. Beim Rollback startet genau das wieder neu, was neu gestartet wurde.
- Neu: `n8-admin.sh restart-plan [ALT NEU]` zeigt vorab, welche Dienste ein Update neu starten würde (ändert nichts).
- Dazu aus dem Kit: nach dem Vorspulen werden die Projektdaten (`n8-admin.conf`) der **neuen** Version gelesen.

**🌙 N8schicht-Logo-Set**
- `dashboard/static/n8logos/`: für jedes N8schicht-System Icon (512×512), breites Logo (1200×360), Symbol und Mini-Badge als SVG –
  erzeugt mit `tools/n8logos/make.py` im adn-frn-server, gleich in allen Projekten.

**Doku & Tests**
- [`docs/de/adminbereich.md`](docs/de/adminbereich.md): Link-Liste über Kreuz, Neustart nur geänderter Dienste.
- Test `test_portal_feed.py::test_network_links_across` (falscher Schlüssel ändert nichts, unbekannte Systeme und `javascript:` fallen weg,
  LAN-Systeme nur im LAN, Logo erreichbar).

## [1.19.0] – 2026-11-27

### 📰 Live-Daten für die Portal-Seite des ADN FRN Servers

- **Neu: Portal-Feed.** Die Portal-Seite eines adn-frn-server (ab 2.33.0) zeigt diesen DMR-Server als **Widget am Rand**: Status (DMR-Server
  verbunden?), Repeater & Hotspots, wer gerade spricht (TG, Zeitschlitz, Repeater bzw. Verbindung), Durchgänge und Sprechzeit heute,
  OpenBridge-Trunks und zuletzt gehört.
- Einstellung unter **Einstellungen → 🔐 Zugang zum Dashboard**: *Live-Daten für die Portal-Seite* (Standard aus) und *Sync-Schlüssel für die
  Portal-Seite* (kommt aus dem Portal: 📰 Portal → 🧩 Widgets → 🎲 Neuer Schlüssel).
- Neuer Endpunkt `POST /api/n8/feed`: **Ende-zu-Ende verschlüsselt mit dem Sync-Schlüssel** (wie Master & Backup beim adn-frn-server: scrypt,
  SHAKE-256, HMAC-SHA-256), jede Anfrage nur einmal und höchstens 5 Minuten gültig, falsche Versuche werden gebremst. Er braucht keine
  Anmeldung und funktioniert auch bei privatem Dashboard – ohne den Schlüssel liefert er nichts.
- Es geht nur hinaus, was die öffentliche Live-Seite zeigt: **keine IP-Adressen, keine Ports, keine Konten**.
- Neue Datei `dashboard/n8feed.py` (in allen N8-Systemen gleich, nur Standardbibliothek). Tests: `tests/test_portal_feed.py`.
- Doku: [docs/de/adminbereich.md](docs/de/adminbereich.md) Abschnitt „📰 Live-Daten für die Portal-Seite“.

## [1.18.1] – 2026-11-26

### 📘 Neue Schritt-für-Schritt-Anleitung in neun Sprachen, bereinigte Doku

**Neu: [`docs/anleitung/`](docs/anleitung/README.md) – bebilderte Anleitung in neun Sprachen**
- Eine Anleitung mit Bildern für die ersten Schritte mit HBlink4-FreeRadioID, jeweils in **Deutsch, English, Français, Français (Belgique),
  Magyar, Svenska, Nederlands, Italiano und Español**. Die Texte sind mit den Fachbegriffen des Funkbetriebs übersetzt und
  verwenden genau die Menünamen, die die Oberfläche in der jeweiligen Sprache zeigt.
- Jede Sprache hat **eigene Bildschirmfotos**: die Oberfläche ist darauf in dieser Sprache zu sehen. Gelbe Rahmen mit Ziffern
  zeigen, wo man klickt: ① ist der Punkt im Menübaum links, ② der Bereich, um den es geht. Die Ziffern im Text gehören dazu.
- Schritte: Installieren · Anmelden · Sprache wählen · DMR-Server einstellen · Zugang und FreeRadioID · APRS einschalten · eigene Domain mit HTTPS · Benutzer hinzufügen · Aktualisieren.
- Oben in jeder Anleitung wechselt eine Sprachleiste zwischen den neun Sprachen; unten steht der Link zur ausführlichen
  deutschen Beschreibung. Die Übersicht [`docs/anleitung/README.md`](docs/anleitung/README.md) listet alle Sprachen.
- Die Bilder sind WebP-Dateien (rund 50 KB pro Bild), damit das Repository klein bleibt.
- Verlinkt in der readme oben in der Doku-Leiste und unter „Schnellstart“.

**Übersetzungen vollständiger**
- Jede Sprachdatei (`n8-i18n-*.js`) enthält jetzt alle Texte aller vier N8-Systeme, nicht nur die des eigenen Systems.
  Damit sind auch Texte übersetzt, die mehrere Systeme gemeinsam nutzen und die bisher nur in einem System gefunden wurden
  (z. B. in Meldungen des Keep-Alive, der Updates oder der Dienste). Die Dateien werden weiter erst geladen, wenn die Sprache
  gewählt ist – Deutsch und Englisch laden nichts zusätzlich.

**Doku bereinigt**
- Alle Stellen, die noch den alten Knopf **🔐 Login** und das Abmelden mit **⏻** neben dem Namen beschrieben, zeigen jetzt das
  neue **Anmeldefenster** und das Benutzermenü **Avatar + Name ▾** (Rolle, Passwort, Adminbereich, Abmelden).
- Alle Links und Bilder der Doku geprüft: keine toten Verweise.

## [1.18.0] – 2026-11-26

### 🌐 Neun Sprachen, neue Kopfleiste und ein Anmeldefenster für alle N8-Systeme (N8 Kit 1.6.0)

**Sprachmenü mit neun Sprachen**
- Statt des Umschalters **DE | EN** gibt es das Sprachmenü **🌐 DE ▾** mit **Deutsch, English, Français, Français (Belgique), Magyar, Svenska,
  Nederlands, Italiano und Español** – in der Kopfleiste und unten im Anmeldefenster. Bedienbar auch mit der Tastatur (↓ ↑, Esc).
- Übersetzt sind über **2200 Texte** der vier N8-Systeme mit den Fachbegriffen des Funkbetriebs (Rufzeichen → *indicatif*, *hívójel*,
  *anropssignal*, *roepnaam*, *nominativo*, *indicativo*; Talkgroup, Time Slot und Color Code bleiben wie im DMR-Alltag), dazu Regeln für
  Zahlen und Zeitangaben („vor 5 Min.“ → „il y a 5 min“, „5 perce“ …). **Français (Belgique)** nutzt das Französische mit belgischen
  Abweichungen (z. B. „GSM“) und dem belgischen Datumsformat.
- **Beim ersten Besuch gilt die Sprache des Browsers**, wenn es eine der neun ist, sonst Deutsch. Die Wahl gilt sofort und per Cookie für alle
  N8-Oberflächen auf demselben Server; `?lang=fr` (bzw. `hu`, `sv`, `nl`, `it`, `es`, `fr-BE`) im Link wählt die Sprache direkt.
- **Datum, Uhrzeit und Zahlen** folgen der Sprache (bisher immer deutsches Format).
- Jede weitere Sprache liegt in einer eigenen Datei `static/n8-i18n-<sprache>.js` (rund 80 KB) und wird **nur geladen, wenn sie gewählt ist** –
  beim ersten Aufruf noch vor dem Anzeigen der Seite, damit nichts auf Deutsch aufblitzt.
- Mit einem Sprach-Scan aller Seiten wurden außerdem Texte gefunden, denen bisher die deutsche oder englische Übersetzung fehlte; sie sind ergänzt.

**Einheitliches Anmeldefenster**
- In allen N8-Systemen dasselbe Fenster: Logo und Titel, Benutzername und Passwort mit **👁** zum Anzeigen, Hinweis bei eingeschalteter
  **Feststelltaste**, Schalter **„Angemeldet bleiben“**, Sprachmenü und ein Hinweis, ob die Verbindung verschlüsselt ist (🔒 HTTPS / HTTP).
- Fehler und Sperren (Login-Sperre des N8 Guard) erscheinen direkt im Fenster, das Fenster wackelt kurz; während der Anmeldung dreht ein
  Ladekreis im Knopf. Esc oder ✕ schließt (außer, wenn das Dashboard privat ist und die Anmeldung verlangt).

**Benutzermenü ▾ in der Kopfleiste**
- Angemeldet zeigt die Kopfleiste **Avatar + Name ▾**. Das Menü darunter: Name, Rolle (Superadmin, Admin, …) und die passenden Einträge –
  Konto bzw. Passwort, Adminbereich und **⏻ Abmelden**. Vorher waren es zwei lose Knöpfe.

**Kopfleiste auf Handy und Tablet**
- Unter 900 px Breite ist die Kopfleiste überall gleich aufgebaut: oben Logo, Titel und rechts Sprache · Links · Anmeldung als kompakte
  Knöpfe, darunter die Reiter als wischbare Leiste. Bisher sah jedes System auf dem Handy anders aus.

**In HBlink4-FreeRadioID**
- Benutzermenü mit Avatar (FreeRadioID-Profilbild, wenn vorhanden), 🔑 Passwort ändern, ⚙️ Adminbereich und Abmelden.
- „🌐 Network Info“ zeigt auf dem Handy nur das Symbol.
- Ergänzt: „No users heard yet“, „Callsign DB: …“, „No group calls in this period yet.“ und weitere Texte, die bisher nur englisch waren.
- Last Heard und APRS zeigen Datum und Uhrzeit im Format der gewählten Sprache.
- Doku: [Sicherheit & N8 Kit](docs/de/sicherheit.md), [Dashboard](docs/de/dashboard.md) – Sprachen, Anmeldefenster, Benutzermenü, neue Bilder.

## [1.17.0] – 2026-11-26

### 🔐 Sicherheits-Update
Prüfung aller N8-Portale auf Sicherheitslücken, Fehler, Flooding, Brute-Force und Hintertüren. Hintertüren wurden keine gefunden; Login-Sperre,
CSRF-Header und die Verbindungsgrenzen der APRS-Schnittstelle waren schon vorhanden. Neu:

- **N8 Guard gegen Flooding** – neuer, in allen N8-Systemen gleicher Wächter vor dem Dashboard (`n8_guard.py`, Version 1.0.0):
  Anfragen-Budget je IP-Adresse (API 1200/min, Seiten 600/min, Anmeldung 30/min, WebSocket 60 neue/min und höchstens 24 gleichzeitig),
  darüber `429 Too Many Requests` mit `Retry-After`; zu große Anfragen werden mit `413` abgewiesen, bevor sie gelesen werden (Grenze 256 MB, damit große Backups weiter hochgeladen werden können).
  Statische Dateien und die Let's-Encrypt-Prüfung zählen nicht mit. Der Speicher für die Zähler ist begrenzt (höchstens 20 000 IPs),
  damit ein Angriff mit vielen Adressen den Server nicht vollschreibt.
- Tests: Prüfungen für den N8 Guard.
- Doku: [Sicherheit](docs/de/sicherheit.md) um den N8 Guard ergänzt.

## [1.16.1] – 2026-11-26

### Behoben
- **APRS-Karte wurde beim nahen Heranzoomen dunkel:** Die Karte ließ bis Zoomstufe 19 zu, die topografische Karte (OpenTopoMap) liefert
  aber nur Kacheln bis Stufe 17 – darüber blieb die Fläche leer und erschien dunkel, egal wo. Jetzt kennt die Karte die letzte Stufe jedes
  Kartenservers (OpenStreetMap 19, OpenTopoMap 17) und **vergrößert darüber die letzten Kacheln**, statt nichts zu zeigen. Heranzoomen geht
  jetzt überall bis Stufe 20.
- Für einen **eigenen Kachelserver** gibt es die neue Einstellung *Höchste Zoomstufe des eigenen Kachelservers* (APRS → Karte, erweitert,
  Standard 18).

### Wichtig beim Update
- Nichts zu tun – die Karte im Browser einmal neu laden.

## [1.16.0] – 2026-11-25

### 🔤 Schriftauswahl mit Vorschau – in allen N8-Systemen (N8 Theme 2.1)
- Unter *Darstellung → 🎨 Aussehen* neue **Schriftauswahl mit Vorschau** (Rufzeichen, TG, Frequenz, Umlaute, Ziffern in jeder Schrift):
  **IBM Plex Sans** (neuer Standard, technisch und sehr gut lesbar), Inter, Barlow, Exo 2, Rajdhani oder die Systemschrift. Ein Klick wirkt
  sofort, gespeichert wird mit dem Aussehen.
- Zahlen, Anzeigen und Code stehen jetzt überall in **JetBrains Mono** (`--n8-mono`, auch `--mono`).
- Alle Schriften **selbst gehostet** (`fonts/` neben `n8-theme.js`, Fontsource 5.3.0, Schnitte 400/600/700, Latin + Latin-Extended, SIL OFL 1.1,
  Lizenz je Ordner) – keine Anfrage an Google Fonts oder andere fremde Server; die Sicherheitsregeln (`font-src 'self'`) bleiben unverändert.
- Gemeinsame Dateien `n8-theme.js`/`n8-theme.css` (N8 Theme 2.1) und die Prüfung des Themes um `font` erweitert; Doku um „Schrift“ ergänzt.

## [1.15.3] – 2026-11-25

### 🗑 Abstürze bereinigen – in allen N8-Systemen
- **Admin → System → 💥 Abstürze**: jeder aufgeklappte Befund hat **🗑 Diesen Befund löschen**, unten gibt es **🗑 Alle löschen**
  (bzw. **🗑 Angezeigte löschen**, wenn nach einem Dienst gefiltert ist) – jeweils mit Rückfrage. Gelöscht werden der Eintrag in
  `crashes.jsonl` und das Protokoll `crash/<id>.log`; bei „Alle“ auch Reste und der Gelesen-Stand. Die laufende
  Faulthandler-Datei bleibt. Neue Befunde danach zählen wieder als neu.
- Neue Adresse `POST /api/admin/crashes/delete` (`{"all": true}` oder `{"ids": [...]}`), Konsole `n8-admin.sh crashes-clear`.
- Gemeinsame Bausteine `n8_admin.py`, N8 Kit 1.4.2 (`n8-kit.js`) und `n8-admin.sh` – gleich in allen N8-Systemen; Test `tests/test_crash_delete.py`.

## [1.15.2] – 2026-11-25

### 🐛 Update-Fenster: „Nicht aktualisiert“ statt fälschlich „zurückgenommen“
- Brach ein Update ab, bevor es irgendetwas geändert hatte (z. B. „von Hand geänderte Dateien“), meldete das Update-Fenster trotzdem
  „Das Update wurde zurückgenommen“ und hakte „Dienst startet neu“ ab – irreführend. Jetzt liest es das Ergebnis des Updates
  (`/api/admin/update-log`) und zeigt **„Nicht aktualisiert – es läuft unverändert die bisherige Version“** mit dem Grund. Nur ein
  echter Rückbau heißt weiter „zurückgenommen“ (mit Grund). N8 Kit 1.4.1, gleich in allen N8-Systemen.

## [1.15.1] – 2026-11-25

### 🛠️ Update: fehlende Programmdateien werden wiederhergestellt statt das Update abzubrechen
- „Update jetzt“ (`scripts/n8-admin.sh update`) brach ab mit „Im Programmverzeichnis wurden Dateien von Hand geändert – nichts
  aktualisiert“, wenn im Programmordner nur Dateien **fehlten** (z. B. Doku, LICENSE, `.github` – etwa nach einer Installation, die
  nicht alles kopiert hat). Jetzt stellt das Update **fehlende** Dateien aus git wieder her (`git checkout -- <Datei>`, im Protokoll:
  „N fehlende Programmdatei(en) aus git wiederhergestellt“) und läuft weiter. Wirklich **geänderte** Dateien sind weiterhin ein
  Grund zum Abbruch – nichts von Hand Geändertes geht verloren.
- Gemeinsames N8 Admin-Kit (`scripts/n8-admin.sh`), gleich in allen N8-Systemen.

## [1.15.0] – 2026-11-25

### 🌐 Neue Rubrik „Netz, Ports & Domains“ – wie in N8 Crosslink
- Alles zu Netz, HTTPS und Domains steht jetzt **nur noch** unter **🌐 Netz, Ports & Domains** (gleich in allen N8-Systemen):
  - **🔌 Ports**: Web-Port, HTTP-/HTTPS-Port, DMR-Port (UDP), APRS-Server (Bind, Filter- und Full-Feed-Port) und APRS-Uplink – mit
    *eingehend/ausgehend* und Protokoll, ein Knopf zum Speichern, Hinweis auf nötige Neustarts und **♻️ Dashboard neu starten**.
  - **🔒 Domains & HTTPS**: Domain eintragen → Neustart → Zertifikat von Let's Encrypt; Tabelle mit DNS-Auflösung, Zertifikat
    (gültig/Test/abgelaufen, bis wann, Aussteller), **🔄 Erneuern**, **Entfernen** und Schalter *HTTPS mit Let's Encrypt*. Die
    APRS-Kartendomains stehen mit in der Liste (gleiches Zertifikat).
- Entfernt: *Einstellungen → 🔒 HTTPS & web* und die HTTPS-Kachel unter *System* („Server & HTTPS“ heißt jetzt **🖥️ Server**).
- Neue Adressen (gleich in allen N8-Systemen): `GET/POST /api/admin/ports`, `GET/POST /api/admin/domains`,
  `POST /api/admin/domains/<domain>/renew`, `DELETE /api/admin/domains/<domain>`, `POST /api/admin/domains/options`.

### 👥 Benutzer & Zugang – jetzt die gemeinsame Vorlage für alle N8-Systeme
- **📜 Protokoll** steht jetzt mit unter *Benutzer & Zugang* (vorher unter *Betrieb*) – so in allen N8-Systemen: 👥 Benutzer · 🔑 Sitzungen · 📜 Protokoll.
- Der Neustart-Knopf (und das Umschalten von HTTPS) wird beim Absturz-Wächter als geplant gemeldet und erscheint nicht mehr als Absturz.
- **👥 Benutzer** und **🔑 Sitzungen** sehen aus wie bisher und sind jetzt die Ansicht des N8 Kit 1.4 (`N8Kit.access.view`), die
  ADN-FRN-Server, N8 Hotspot, HobbyRadioPortal und N8 Crosslink genauso nutzen. Deutsch als Grundsprache, Englisch umschaltbar.

## [1.14.1] – 2026-11-25

### 🐛 Behoben: „Fehler -15“ beim Neustart des eigenen Dienstes (Admin → System → Dienste)
- **Ursache:** Startet man die Weboberfläche über *Dienste* neu (oder stoppt sie), beendet systemd **alle** Prozesse des Dienstes – auch das
  gerade laufende `sudo systemctl …`. Das meldete sich mit Rückgabewert −15 (SIGTERM) zurück, die Oberfläche zeigte „Fehler -15“, obwohl
  der Neustart geklappt hatte; im Ereignisprotokoll stand „restart … – Fehler -15“.
- **Jetzt:** Der eigene Dienst wird erkannt (`/proc/self/cgroup`), die Antwort geht zuerst raus, eine Sekunde später wird der Neustart
  ausgelöst. Die Ansicht zeigt „Die Weboberfläche startet neu – einen Moment …“ und lädt sich von selbst neu, sobald sie wieder antwortet.
  Gemeinsamer Baustein (`n8_admin.py`, `n8-kit.js`), gleich in allen N8-Systemen.

### 🖥️ Ganze Browser-Breite: überall genau wie N8 Crosslink
- **Gleicher Seitenrand** in allen N8-Systemen: 12 px links und rechts, Kopfzeile und Inhalt stehen auf den Pixel genau wie in N8 Crosslink
  (vorher je nach System 12–16 px; `n8-kit.css`).
- **Adminbereich als Seite statt Fenster:** Der Adminbereich öffnet sich nicht mehr als schwebendes Fenster mit Rand, sondern wie in
  N8 Crosslink **unter der Kopfzeile über die ganze Browser-Breite**; **⚙️ Admin** ist in der Menüleiste hervorgehoben, ein Klick auf
  Live, Statistik usw. (oder Esc) verlässt ihn. Screenshots des Adminbereichs erneuert.

## [1.14.0] – 2026-11-25

### 💥 Neu: Absturz-Erkennung – jeder Absturz wird mit Ursache und Protokoll festgehalten, gemeldet und der Dienst neu gestartet
Gleiche Grundlage in allen N8-Systemen (N8 Kit 1.3, `scripts/n8-admin.sh`, `n8_crash.py`) – ausgelöst durch häufige Abstürze von N8 Crosslink,
bei denen nicht erkennbar war, welcher Teil schuld ist. Überwacht werden hier: DMR-Server (`hblink4.service`) und Dashboard (`hblink4-dash.service`).
- **Absturz-Wächter (systemd, als root):** jeder Dienst bekommt ein Drop-in `n8-crashwatch-<id>.conf` mit `ExecStopPost=+… crash-hook`.
  Nach **jedem** Ende prüft er, ob es geplant war (Stoppen/Neustart von Hand, Update, Keep-Alive, Herunterfahren); alles andere wird
  festgehalten – **Absturz durch ein Signal**, **Fehlercode**, **systemd-Watchdog**, **Speicher voll (OOM)**, **Zeitüberschreitung**,
  **unerwartetes Ende** – mit den letzten 200 Journal-Zeilen, Coredump-Kurzinfo und Python-Stack. systemd startet den Dienst sofort neu
  (Dienste ohne `Restart=` bekommen `Restart=on-failure`); bleibt er ausgefallen (`failed`), startet ihn der Keep-Alive neu (`reset-failed`,
  höchstens 4× je Stunde). Neustarts durch den Keep-Alive werden mit Grund festgehalten.
- **Welcher Teil war es?** Die Python-Dienste melden selbst: **faulthandler** (Stack aller Threads beim harten Ende, auch beim Watchdog),
  **Hänger-Wächter** (Event-Loop steht > 8 s → Stack und Teil, z. B. „Datenbank ← Live-Daten“), abgestürzte Tasks und Threads.
  Teile: DMR-Server: HomeBrew-Protokoll · FreeRadioID · OpenBridge · DAPRS · Zugangsregeln · Benutzer-Cache · Einstellungen (DB) · Ereignisse ans Dashboard · DMR-Daten · Routing; Dashboard: APRS · Avatare · Backup · Anmeldung · HTTPS · ID-Datenbank · Talkgroups · OpenBridge-Statistik · Webinterface.
- **⚙️ Admin → 🖥️ System → 💥 Abstürze:** alle Befunde mit Zeit, Art, Teil, Ursache und vollständigem Protokoll zum Aufklappen, Zähler je Teil
  (7 Tage, als Filter) und die überwachten Dienste.
- **Hinweisfenster nach der Anmeldung:** neue Befunde erscheinen direkt nach dem Admin-Login als Fenster („Gelesen“, „Später“, „Alle Abstürze
  ansehen“) und als roter Zähler im Admin-Menü, bis sie als gelesen markiert sind.
- Konsole: `sudo scripts/n8-admin.sh crashes`; einrichten von Hand: `sudo scripts/n8-admin.sh setup-crashwatch` (macht sonst „Update jetzt“, die
  Berechtigungsprüfung oder spätestens der Keep-Alive). Dateien im Datenordner: `crashes.jsonl`, `crash/<id>.log`.
- Neue Adressen (gleich in allen N8-Systemen): `GET /api/admin/crashes`, `GET /api/admin/crashes/<id>`, `POST /api/admin/crashes/ack`.

## [1.13.4] – 2026-11-25

### 🖥️ Ganze Browser-Breite und dieselbe Menüleiste in allen N8-Systemen
- **Volle Breite:** Seiten, Fußzeile und das Admin-Fenster nutzen jetzt die **ganze Breite des Browserfensters** (vorher höchstens 1400–1600 Pixel);
  der Rand passt sich der Fensterbreite an (10–24 Pixel).
- **Einheitliche Menüleiste nach dem Vorbild des ADN-FRN-Servers:** gleiche Höhe (64 px), gleiche Glas-Kachel, Logo 46 px, Titel 19 px mit
  Farbverlauf, Untertitel 12 px, das Hauptmenü als Pille in der Mitte (gleiche Knöpfe, gleiche Hervorhebung der aktiven Seite), rechts Links,
  DE | EN und Anmelden/Benutzer in gleicher Größe, darunter die schmale Statusleiste. Das gilt in HobbyRadioPortal, ADN-FRN-Server,
  HBlink4-FreeRadioID, N8 Hotspot und N8 Crosslink gleich (N8 Kit 1.2 „N8 Frame“, gemeinsam in `n8-kit.css`). Auf dem Handy bleibt die
  jeweilige kompakte Kopfzeile.

## [1.13.3] – 2026-11-25

### 🧭 Baum-Menü: anfangs zugeklappt, überall gleich
- Alle Gruppen des Admin-Menüs sind jetzt **standardmäßig zugeklappt** – offen ist nur die Gruppe der gerade gewählten Seite.
  Eine Gruppe, die du aufklappst, bleibt offen, bis du den Browser-Tab schließt (vorher wurde der Zustand dauerhaft gespeichert).
- Das gilt in allen fünf N8-Systemen gleich: HobbyRadioPortal, ADN-FRN-Server, HBlink4-FreeRadioID, N8 Hotspot und N8 Crosslink
  nutzen denselben Baum aus dem N8 Kit, mit denselben Gruppen in derselben Reihenfolge.
- Status-Punkte im Menü (z. B. ● online) stehen schlank rechts statt als Plakette.

## [1.13.2] – 2026-11-25

### 🧭 Frühere Unter-Menüs im Baum-Menü
- Das frühere Seitenmenü der **Einstellungen** (Dashboard · DMR-Server) steckt jetzt im Baum: **⚙️ Einstellungen** mit den Abschnitten
  des Dashboards (Ankündigung, Zugang, FreeRadioID-Daten, Rufzeichen-Datenbank, Talkgroups & Statistik, Tab Konfiguration, HTTPS & Web,
  Updates) und ein eigener Eintrag **🛰️ DMR-Server** mit den Abschnitten für HBlink4 (DMR-Server, Zugang für Repeater & Hotspots,
  FreeRadioID-Login, Geräteerkennung, Muster/Sperrliste/Links).
- Ebenso **📡 APRS**: Übersicht · Server · Uplink & Downlink · DAPRS-Dekodierung · DMR → APRS · Karte · Domains als Zweige.
- Die Seitenleisten in den Seiten selbst (und die Auswahlliste am Handy) sind entfallen – der Inhalt hat die volle Breite.
- N8 Kit: Einträge im Baum können Zweige haben (`children`); sie klappen mit ihrem Eintrag auf und zu.

## [1.13.1] – 2026-11-25

### 🐛 Fix: Keep-Alive startete einen gesunden Dienst neu („Antwort ist kein JSON“)
- **Ursache:** Macht die Anwendung HTTPS selbst (Let's Encrypt im Dashboard), leitet Port 80 nur noch auf `https://<domain>/` weiter.
  Der Keep-Alive fragte `http://127.0.0.1/api/n8/health`, bekam die Weiterleitung statt der Antwort, meldete „Antwort ist kein JSON“ –
  und startete deswegen HBlink4 alle paar Minuten neu (bis zur Grenze von 4× je Stunde). Die Prüfung der Weboberfläche hielt die
  Weiterleitung dagegen fälschlich für „gesund“.
- **Weiterleitungen werden jetzt verfolgt – aber immer zurück auf 127.0.0.1** (gleiches Schema, gleicher Port, gleicher Pfad). So wird
  stets die Anwendung auf diesem Rechner gefragt, nie die öffentliche Adresse (kein Hairpin-NAT, kein Zertifikatsproblem, und
  `/api/n8/health` bleibt „nur lokal“). Eine Weiterleitung ins Leere zählt nicht mehr als „Weboberfläche antwortet“.
- **„Zustand unbekannt“ führt nie mehr zu einem Neustart.** Startet ein Dienst neu, dann nur, wenn die Anwendung ihn ausdrücklich als
  gestört meldet (oder wenn er nicht läuft / sein Port nichts annimmt). Keine oder eine fremde Antwort von `/api/n8/health` wird mit
  ❔ angezeigt und einmal ins Protokoll geschrieben – ob die Weboberfläche selbst lebt, prüft weiterhin ihre eigene Prüfung.
- Gilt für alle fünf N8-Systeme (gemeinsames `scripts/n8-admin.sh`).

> Auf bestehenden Servern genügt „Update jetzt“; danach den Keep-Alive unter *System → 💓 Keep-Alive* wieder fortsetzen, falls er pausiert ist.

## [1.13.0] – 2026-11-25

### 🧭 Neu: Admin-Menü als Baum – in allen fünf N8-Systemen gleich
- Die Reiterleiste im Adminbereich ist einem **Baum-Menü links** gewichen, wie im HobbyRadioPortal. Alle N8-Systeme
  (HobbyRadioPortal, ADN-FRN-Server, HBlink4-FreeRadioID, N8 Hotspot, N8 Crosslink) nutzen jetzt **dieselben Gruppen in derselben
  Reihenfolge**: 📡 Betrieb · 👥 Benutzer & Zugang · 🎨 Darstellung · 🌐 Netz & Domains · 🖥️ System.
- Gruppen lassen sich auf- und zuklappen (der Zustand wird im Browser gemerkt); auf dem Handy wird das Menü zu einer
  aufklappbaren Leiste „☰ <aktueller Bereich>“.
- HBlink4: Einstellungen, OpenBridge, APRS, Import und Protokoll unter **Betrieb**; Benutzer und Sitzungen unter
  **Benutzer & Zugang**; „🖥️ Server & HTTPS“ und **💾 Backup** unter **System**. Das Menü sitzt links im Admin-Fenster.

### 🖥️ Neu: Derselbe Bereich „System“ überall
- **⬆️ Update · 🧩 Dienste · 🔐 Berechtigungen & sudo · 💓 Keep-Alive** sind gemeinsame Ansichten des N8 Kit 1.1.0 und sehen in
  allen N8-Systemen gleich aus – mit denselben Texten, Knöpfen und Adressen (`/api/admin/services`, `/api/admin/perms`,
  `/api/admin/perms/fix`, `/api/admin/keepalive`, `/api/admin/update-log`).
- **Update:** Stand, GitHub, „Jetzt prüfen“, „Update jetzt installieren“ und daneben das **Update-Protokoll** mit dem Ergebnis des
  letzten Updates (erfolgreich / zurückgenommen).
- **Dienste:** Zustand, Autostart-Schalter und Starten · Stoppen · Neu starten – nur, was die sudo-Regeln freigeben.
- **Berechtigungen & sudo:** zeigt zuerst nur, was nicht stimmt; die bestandenen Prüfungen klappen auf. **🛠️ Korrigieren**
  repariert und prüft erneut.
- **Keep-Alive:** Zustand je Dienst, Internet, Heartbeat, Einstellungen und Protokoll.

### 🔓 Update ohne Passwort
- **„Update jetzt“ fragt nicht mehr nach dem Passwort.** Eine Admin-Sitzung (Cookie + CSRF-Header) und die Rolle aus
  „Wer darf Update jetzt drücken“ genügen. Installiert wird wie bisher als root über `scripts/n8-admin.sh update --auto` mit
  Prüfung und automatischem Zurücksetzen.

### 📐 Symmetrische Blöcke
- Kacheln einer Reihe sind im Adminbereich jetzt **gleich hoch**, die Knöpfe stehen unten bündig; eine einzelne letzte Kachel
  nimmt die volle Breite ein.

### 🧰 Kleinigkeiten
- N8 Kit: Schriften im Menü und auf den Knöpfen werden jetzt richtig gesetzt (die `font`-Kurzform mit `inherit` war ungültig und
  wurde vom Browser verworfen).

### 💓 Neu: Keep-Alive – hohe Verfügbarkeit ohne Zutun
- **Dienste-Wächter:** Ein systemd-Timer (`hblink4-keepalive.timer`) prüft **jede Minute als root**, ob jeder Dienst wirklich arbeitet –
  nicht nur „läuft“, sondern das Dashboard antwortet, HBlink4 am DMR-Port lauscht, das Dashboard mit HBlink4 verbunden ist und – wenn eingeschaltet – der APRS-Server läuft. Bleibt ein Dienst 3 Minuten krank (oder steht er auf `failed`), wird er neu gestartet,
  **höchstens 4× je Stunde** – danach meldet der Keep-Alive „aufgegeben“ statt endlos neu zu starten.
- **Netz-Wiederverbindung:** Fällt das Internet aus (1.1.1.1, 9.9.9.9 und github.com auf Port 443 nicht erreichbar), startet der
  Keep-Alive **nicht** sinnlos neu. Ist das Netz nach mindestens 60 s wieder da, startet er die Netzdienste einmal neu, damit
  alle Verbindungen sofort wieder stehen (abschaltbar).
- **Externer Ping (Heartbeat):** Optional eine Adresse für Uptime Kuma („Push“) oder Healthchecks.io – jede Minute ein Ping,
  wenn alles gesund ist, sonst die Fehler-Adresse. So merkst du auch, wenn der ganze Server weg ist.
- **Von Hand gestoppt bleibt gestoppt:** Wer einen Dienst im Webinterface stoppt, wird vom Keep-Alive nicht übergangen; erst
  „Starten“ gibt ihn wieder frei. Für Wartungen gibt es **⏸ 1 h pausieren**.
- Neue lokale Adresse `/api/n8/health` (nur von 127.0.0.1, nie über einen Proxy) liefert dem Keep-Alive den echten Zustand.
- Eingerichtet von `install`, `update` und `fix-perms`; `check-perms` prüft den Timer mit.

> Auf bestehenden Servern genügt „Update jetzt“ im Webinterface; der Keep-Alive richtet sich dabei selbst ein.

## [1.12.5] – 2026-11-25

### 🔧 Berechtigungen: Dienst unter dem eigenen Konto ist in Ordnung
- Läuft HBlink4 unter einem normalen Benutzerkonto (UID ≥ 1000, z. B. `adn`), meldet `n8-admin.sh` die Login-Shell nicht mehr als
  Warnung, sondern als gewollt. Nur System-Dienstbenutzer mit Shell werden weiter angemerkt.
- N8 Admin-Kit: Update-Prüfung zählt jede HTTP-Antwort außer 5xx (auch für den Keep-Alive), Grundlage für den Keep-Alive.

## [1.12.4] – 2026-11-25

### 🐛 Fix: Dashboard startet nach dem Umstellen auf das N8 Admin-Kit nicht mehr (Neustart-Schleife)
- Die Startprüfung des Dashboards (`_ensure_writable`) verlangte, dass **jede** Datei im Datenordner für den Dienst-Benutzer
  schreibbar ist. `update.log` und `update.result` schreibt „Update jetzt“ aber bewusst **als root** (der Dashboard liest sie nur).
  Folge: „The dashboard (running as adn) cannot write these files: …/update.result (owner: root)“, `exit 1`, systemd startet neu –
  dutzende Neustarts, und die Prüfung nach dem Update hielt das Dashboard (zu Recht) für tot.
- Diese Dateien (und die des Keep-Alive) sind jetzt ausgenommen. Der Hinweis zur Abhilfe nennt `sudo scripts/n8-admin.sh fix-perms`
  statt `chown -R … /opt/HBlink4` (das hätte das Programm wieder dem Dienst gegeben).
- Test `tests/test_n8_admin_kit.py`.

> Sofort-Abhilfe ohne Update: `sudo chown adn:adn /opt/HBlink4/dashboard/data/update.* && sudo systemctl restart hblink4-dash`
> (Benutzer = der aus `User=` in `hblink4-dash.service`).

## [1.12.3] – 2026-11-25

### 🐛 Fix: „Version … antwortet nicht – zurück auf …“ bei jedem Update
- Die Prüfung nach dem Update fragte nur `http://127.0.0.1:<Port>/api/version` und wertete nur 2xx/3xx. Läuft das Dashboard mit
  **HTTPS auf eigenem Port**, auf einer **bestimmten Adresse** oder antwortet es mit 401/403, galt es als tot – das Update wurde
  zurückgenommen, obwohl das Dashboard lief („auch 1.12.1 antwortet nicht“).
- Jetzt zählt **jede HTTP-Antwort außer 5xx**; reicht das nicht, gilt das Dashboard als lebendig, wenn `hblink4-dash` läuft und sein
  Prozess auf einem TCP-Port lauscht (`ss -ltnp`). Gewartet wird bis zu 2 Minuten.
- **Zurücksetzen robuster:** vorher `git update-index --refresh` (Rechte-Korrektur ändert Zeitstempel – „Entry … not uptodate“),
  eine liegengebliebene `index.lock` wird entfernt, notfalls `reset --hard` bzw. `checkout -f`; schlägt alles fehl, steht der Befehl im Protokoll.
- N8 Admin-Kit: Keep-Alive-Grundlage (Timer, Prüfungen, Heartbeat) – eingeschaltet wird es mit der nächsten Version.

> Wenn ein Update so abgebrochen ist (Stand gemischt): `cd /opt/HBlink4 && sudo rm -f .git/index.lock && sudo git -c safe.directory=/opt/HBlink4 fetch origin main && sudo git -c safe.directory=/opt/HBlink4 reset --hard origin/main && sudo ./scripts/n8-admin.sh fix-perms && sudo systemctl restart hblink4 hblink4-dash`
> (Einstellungen und Daten liegen nicht im git – `config/config.json`, `dashboard/config.json`, `dashboard/data/` bleiben.)

## [1.12.2] – 2026-11-25

### 🐛 Fix: „sudo verweigert“ und „Installiert vX · ?“ nach dem Umstellen auf das N8 Admin-Kit
- **git `safe.directory`:** Seit der Programmordner root gehört, lehnte git ihn für den Dienst-Benutzer ab („dubious ownership“) –
  das Webinterface sah keinen Commit (`?`) und bot kein „Update jetzt“ an. `fix-perms` trägt den Ordner jetzt systemweit ein
  (`git config --system`), `check-perms` prüft es.
- **Webinterface noch mit NoNewPrivileges gestartet:** Die Unit war korrigiert, der laufende Prozess aber noch alt – sudo wurde
  abgelehnt. `check-perms` prüft jetzt den **laufenden** Prozess (`/proc/<pid>/status`), `fix-perms` startet das Webinterface dann
  nach 5 Sekunden selbst neu (auch wenn „Korrigieren“ im Browser gedrückt wurde).
- Die Meldung „sudo verweigert“ zeigt jetzt auch den Grund (letzte Zeile von sudo).

> Einmal auf der Konsole: `sudo git -c safe.directory=/opt/HBlink4 -C /opt/HBlink4 pull --ff-only && sudo /opt/HBlink4/scripts/n8-admin.sh fix-perms`

## [1.12.1] – 2026-11-25

### 🐛 Fix: `n8-admin.sh fix-perms` brach nach „korrigiere …“ ohne Meldung ab
- Im gemeinsamen N8 Admin-Kit endete die Hilfsfunktion für die Ausschlüsse im Programmordner (`prune_args`) mit dem Status des
  letzten Vergleichs. Unter `set -e` beendete das das ganze Skript – **ohne Fehlermeldung**, direkt nach „korrigiere …“.
  Betroffen waren `fix-perms`, „Korrigieren“ im Webinterface und **jedes Update** (Abbruch nach der Zeile „Version: …“, also vor
  Rechten, sudo, Neustart und Prüfung). Die Funktion gibt jetzt immer 0 zurück; im Test korrigiert `fix-perms` alle Fehler und prüft erneut.
- `n8-admin.conf`: Werte aus der Unit (`grep … | cut`) brechen nicht mehr ab, wenn die Zeile fehlt (z. B. kein eigener Port eingetragen).

> **Auf bestehenden Servern einmalig** (das laufende alte Skript kann sich nicht selbst reparieren):
> `sudo git -c safe.directory=/opt/HBlink4 -C /opt/HBlink4 pull --ff-only && sudo /opt/HBlink4/scripts/n8-admin.sh fix-perms`

## [1.12.0] – 2026-11-25

**🧩 Gleiches Update-System wie N8 Crosslink – mit Berechtigungsprüfer, sudo-Einrichtung und schlanker Dienste-Übersicht. HobbyRadioPortal-Anbindung und Umzug ins Portal entfernt.**

### ⬆️ Update über den Root-Helfer `scripts/n8-admin.sh`
- Gemeinsamer Helfer der N8schicht-Projekte (dieselbe Datei wie in N8 Crosslink und ADN-FRN-Server; Projektdaten in
  `scripts/n8-admin.conf`).
- **Update now** (weiter mit Passwortabfrage und Rechte-Einstellung *Who may press “Update now”*) legt nur `dashboard/data/update.request`
  an; die Path-Unit `hblink4-update.path` startet `hblink4-update.service` als root → `n8-admin.sh update --auto`: nur vorspulen, Pakete bei
  geänderten `requirements*`, **Berechtigungen und sudo prüfen/korrigieren**, beide Dienste neu starten, Dashboard prüfen – antwortet es
  90 s nicht, **zurück auf den alten Stand**. Ergebnis unter *Letztes Update*, Protokoll unter *🖥️ System → 📜 Update-Protokoll*.
- `scripts/update.sh` macht von der Konsole dasselbe (`--check` entfällt). Der alte *N8 update guard* (`n8-update-guard.sh`, `ExecStartPre`,
  `n8_update_guard.py`) entfällt; das Update entfernt die Zeile aus der installierten Unit und die alte Regel `/etc/sudoers.d/hblink4-update`.
- **Das Programmverzeichnis gehört jetzt root**; nur `dashboard/data`, `config/`, `logs/` und `dashboard/config.json` gehören dem
  Dienst-Benutzer. `config.json` und Datenbanken 600.

### 🔐 Berechtigungen & sudo · 🧩 Dienste (Adminbereich → 🖥️ System)
- Prüfliste mit Abzeichen und **🛠️ Korrigieren**: Dienst-Benutzer, Programm root-eigen, Daten und Konfiguration, systemd-Units,
  Update-Auslöser, `hblink4-dash` darf sudo (kein `NoNewPrivileges`, keine enge `CapabilityBoundingSet` – sonst Drop-in
  `n8-admin.conf`), sudo installiert/eingebunden/gültig/aktuell/wirksam. Konsole: `sudo scripts/n8-admin.sh check-perms` / `fix-perms`.
- Dienste `hblink4`, `hblink4-dash` und der Update-Auslöser schlank mit Status, **Autostart**-Schalter und **▶ / 🔄 / ⏹**.
- sudo-Freigaben in `/etc/sudoers.d/hblink4-n8admin`, nur exakte Befehle. Die mitgelieferte `hblink4-dash.service` läuft deshalb mit
  `NoNewPrivileges=no` und ohne `CapabilityBoundingSet` (nur `AmbientCapabilities=CAP_NET_BIND_SERVICE` bleibt).
- API: `GET /api/admin/services`, `POST /api/admin/services/{unit}/{action}`, `GET /api/admin/perms`, `POST /api/admin/perms/fix`,
  `GET /api/admin/update-log`; alles im Audit-Log. `install_services.sh` ruft am Ende `n8-admin.sh fix-perms` auf.

### 🧹 HobbyRadioPortal entfernt
- Keine lokale Portal-Schnittstelle mehr (`X-HobbyRadioPortal`, `HB4_PORTAL_LOCAL`, Pseudo-Benutzer „portal“, gesperrte
  Portal-Einstellungen); alle Admin-Adressen brauchen eine Anmeldung.
- **📦 Umzug ins HobbyRadioPortal** entfernt: Umzugscodes, `/api/admin/migration…`, `/api/migration/export`, `dashboard/migration.py`
  (auch `portalize`). Backup, Wiederherstellung, Klonen und AutoBackup bleiben unverändert.
- Doku bereinigt (Betrieb, Adminbereich, APRS, Backup, Installation, Sicherheit, README).

### ⚠️ Einmalig nach dem Update
- Von 1.11 oder älter: einmal `sudo /opt/HBlink4/scripts/n8-admin.sh fix-perms` (bzw. Pfad deiner Installation) – richtet Besitzer, sudo,
  „Update now“ und die Drop-in-Datei für `hblink4-dash` ein; danach `sudo systemctl restart hblink4-dash`.

## [1.11.0] – 2026-11-25

**🔌 HobbyRadioPortal ohne Token.** Läuft das Portal auf demselben Rechner, verwaltet es APRS und DAPRS direkt – kein Token anlegen,
kopieren und im Portal eintragen mehr. Ausführlich: [docs/de/sicherheit.md](docs/de/sicherheit.md#hobbyradioportal-auf-diesem-server-ohne-token).

### Was sich ändert
- **API-Tokens sind weg:** der Bereich *🔌 Portal-Zugang (API-Token)* unter Sessions, `GET/POST /api/admin/api-tokens`,
  `DELETE /api/admin/api-tokens/{id}` und `python -m dashboard.auth api-token …`; die Tabelle `api_tokens` in `dashboard.db` wird beim Start
  gelöscht. Unter Sessions steht stattdessen ein kurzer Hinweis, was das Portal darf.
- **Als Portal gilt nur ein direkter Aufruf auf diesem Rechner:** Absender und `Host` Loopback (`127.0.0.1`, `::1`, `localhost`),
  Kopfzeile `X-HobbyRadioPortal: 1`, **keine** Proxy-Kopfzeile (`X-Forwarded-For`, `X-Real-IP`, `Forwarded`, `X-Forwarded-Host/-Proto`,
  `Via`, `CF-Connecting-IP`, `True-Client-IP`, `X-Client-IP`). Anfragen über nginx/Caddy (die auch von 127.0.0.1 kommen) und von anderen
  Rechnern sind damit nie „das Portal“. Die Proxy-Vorlagen in der Doku setzen `X-Forwarded-For` (Caddy macht es von selbst).
- **Was das Portal darf, bleibt gleich:** öffentliche Daten, `/api/admin/settings` (ohne *Dashboard access*, *HTTPS & web*, *Updates*),
  `/api/admin/aprs…`, `/api/admin/audit` – nie Benutzer, Sitzungen, Backups, Passwörter, Updates oder Neustarts. `X-Dashboard: 1`
  (CSRF) bleibt Pflicht. Im Protokoll steht `portal (<Portal-Benutzer>)` statt `api:<Token-Name> (…)`.
- **Abschalten:** `HB4_PORTAL_LOCAL=0` in der Umgebung des Dashboard-Dienstes (das Portal zeigt dann nur Live-Daten).

### Doku und Tests
- [Sicherheit](docs/de/sicherheit.md), [Adminbereich](docs/de/adminbereich.md), [Betrieb](docs/de/betrieb.md), [APRS](docs/de/aprs.md)
  umgestellt; Screenshot *Sitzungen* neu.
- `tests/test_portal_local.py` statt `test_api_tokens.py`: erlaubte und gesperrte Pfade, gesperrte Einstellungen, Proxy-Kopfzeilen und
  öffentlicher Host abgelehnt, ohne Kennung oder von einem anderen Rechner kein Zugriff, CSRF bleibt, Protokoll, Abschalten.

## [1.10.0] – 2026-11-25

**`scripts/update.sh` – Update mit einem Befehl, für die Konsole und das HobbyRadioPortal.** Das
[HobbyRadioPortal](https://github.com/dhartmann1979/HobbyRadioPortal) (ab 0.13.0) hat eine Seite *🧩 Dienste*, die alle Dienste auf
dem Server auf Updates prüft und aktualisiert – einzeln oder alle auf einmal. Für HBlink4 nutzt es dieses Skript.
Ausführlich: [docs/de/betrieb.md](docs/de/betrieb.md#aktualisieren).

### ⌨️ `sudo scripts/update.sh [--check]`
- `--check` gibt nur JSON aus: installierte und neueste Version, Zahl der neuen Commits und ihre Titel.
- Ohne Option: holt den Branch von `origin` und spult **nur vor** (fast-forward) – wie *Update now* im Dashboard: nie über von Hand
  geänderte Dateien (Abbruch mit Dateiliste) und nie über eigene Commits.
- Python-Pakete werden nur nachinstalliert, wenn sich `requirements.txt`, `requirements-dashboard.txt` oder `pyproject.toml` geändert haben.
- **Rechte prüfen und korrigieren:** alles gehört dem Dienst-Benutzer (aus `hblink4.service`, sonst Besitzer des Verzeichnisses),
  Skripte ausführbar, `config/` und `dashboard/data/` 750, Datenbanken 600.
- Startet `hblink4` und `hblink4-dash` neu, wartet, bis das Dashboard antwortet, und schaltet den **N8 update guard** scharf
  (`dashboard/data/update.pending`): kommt das Dashboard nach drei Starts nicht hoch, geht es automatisch auf den alten Stand zurück.
- Ohne neue Commits ändert es nichts außer den Rechten (`--restart` startet trotzdem neu).

### 🧪 Geprüft
- Auf einem echten älteren Klon: `--check` (JSON mit Versionen und Commit-Titeln), Update vorgespult, update guard gesetzt,
  Rechte korrigiert, Neustart angestoßen; ein unbrauchbarer Dienst-Benutzer aus systemd fällt auf den Besitzer des Verzeichnisses zurück.

## [1.9.0] – 2026-11-25

**`setup.sh` ohne Rückfragen: `HB4_ANSWERS=/pfad/answers.json`.** Damit kann der Web-Installer des
[HobbyRadioPortals](https://github.com/dhartmann1979/HobbyRadioPortal) (ab 0.11.0) HBlink4 nicht nur umziehen oder aus einem Backup
holen, sondern auch **frisch installieren** (*DMR & APRS → ✨ HBlink4 neu installieren*). Ausführlich:
[docs/de/installation.md](docs/de/installation.md#ohne-rückfragen-hb4_answers).

### ⌨️ `HB4_ANSWERS`
- Die Antworten kommen aus einer JSON-Datei statt aus der Konsole: `server_name`, `dmr_port`, `ts1`, `ts2`, `frid`, `passphrase`,
  `guest_tgs`, `dashboard_title`, `server_description`, `web_port`, `public`, `admin_user`, `admin_password`, `https`, `domain`, `email`,
  `aprs`, `aprs_id`, `aprs_domains`, `aprs_ports`, `aprs_uplink`, `aprs_cb_login`, `svc_user`.
- Fehlende Schlüssel nehmen die Vorgabe bzw. den aktuellen Wert einer bestehenden Installation – derselbe Weg wie Enter bei einer Frage.
- `admin_password` (mindestens 8 Zeichen) wird sofort zum scrypt-Hash; ohne Passwort bricht eine Neuinstallation ab.
- Ohne Backup-Frage, ohne „So einrichten?“; alles Weitere (Konfiguration schreiben, Firewall, Dienste, `check.sh`) wie gewohnt.
- Alle Fragen-Helfer (`ask`, `ask_yn`) nehmen in diesem Modus die Vorgabe – nichts wartet mehr auf eine Eingabe.

### 🧪 Geprüft
- Echter Lauf auf einem frischen Klon (`SKIP_APT=1 SKIP_SERVICES=1 SKIP_FIREWALL=1 HB4_ANSWERS=…`): alle 10 Schritte ohne Eingabe,
  Einstellungen (Server, Titel, FreeRadioID, APRS mit ID und Domain) in der Datenbank, Superadmin-Passwort prüfbar.
- `tests/test_setup_unattended.py`: `setup.sh` kennt `HB4_ANSWERS`, ist syntaktisch in Ordnung und fragt im Modus nichts.

## [1.8.1] – 2026-11-25

**Normale Sicherungen lassen sich jetzt im HobbyRadioPortal wiederherstellen – auch ohne laufenden alten Server.**

Bisher kam HBlink4 nur per Umzugscode ins [HobbyRadioPortal](https://github.com/dhartmann1979/HobbyRadioPortal). Ab Portal 0.10.0 kann
der Web-Installer auch eine **Backup-Datei** einspielen. Dafür gibt es hier einen neuen Baustein. Ausführlich:
[docs/de/backup.md](docs/de/backup.md#aus-einer-sicherung-ins-portal-ab-181).

### 📦 `python3 -m dashboard.migration portalize QUELLE ZIEL [--identity SCHLÜSSEL]`
- Nimmt eine normale Sicherung aus *💾 Backup* (`backup-*.tar.gz`) **oder** ein verschlüsseltes AutoBackup (`auto-*.tar.gz.age`)
  mit dem Wiederherstellungsschlüssel (`.agekey`).
- Prüft das Archiv wie jede Wiederherstellung (sichere Pfade, Größen, SHA-256 jeder Datei, `PRAGMA quick_check` der Datenbanken).
- Schaltet in der **Kopie** das eigene HTTPS aus – Dashboard und alle APRS-Domains –, weil im Portal nginx Port 80/443 übernimmt.
  Das ist dieselbe Änderung, die das Umzugspaket bekommt (`PORTAL_OVERRIDES`).
- Bildet Manifest und Prüfsummen neu und schreibt das Ergebnis atomar mit Rechten 600. Das Original bleibt unverändert.
- Gibt die Vorschau als JSON aus (Version, Titel, Domains, Ports, Benutzer, Datum der Sicherung) – das Portal zeigt sie im Installer.
- Fehler (falscher Schlüssel, beschädigte oder fremde Datei) enden mit Exit-Code 2 und einer klaren Meldung, ohne Zieldatei.

### 🧪 Tests
- `tests/test_migration.py`: normale Sicherung → portalfertig (HTTPS aus, Prüfsummen gültig, Original unverändert, Rechte 600);
  verschlüsseltes AutoBackup nur mit Schlüssel; unbrauchbare Datei → Exit-Code 2 ohne Zieldatei.

## [1.8.0] – 2026-11-24

**Umzug ins HobbyRadioPortal: Der Web-Installer des Portals holt sich diesen DMR-Server mit einem Umzugscode – komplett und verschlüsselt.**

Ziehst du HBlink4 auf den Server des [HobbyRadioPortals](https://github.com/dhartmann1979/HobbyRadioPortal) (ab 0.9.0) um, musst du
kein Backup mehr herunterladen und hochladen. Ausführlich: [docs/de/backup.md](docs/de/backup.md#umzug-ins-hobbyradioportal) und die
[Umzugsanleitung des Portals](https://github.com/dhartmann1979/HobbyRadioPortal/blob/main/docs/UMZUG.md).

### 📦 Admin → 💾 Backup → Umzug ins HobbyRadioPortal
- Neue Karte im Backup-Bereich (nur Superadmin): was mitkommt (Version, Benutzer, Repeater-Regeln, OpenBridge, APRS), welche Domains
  das Portal neu einrichtet und welche **Ports** der neue Server braucht (DMR, OpenBridge, APRS-IS).
- **➕ Umzugscode anlegen**: `hb4m_…`, wird **einmal** angezeigt (mit 📋 Kopieren), gilt **2 Stunden** und für höchstens **3 Abrufe**;
  gespeichert wird nur der SHA-256 des Geheimteils. Liste der Codes mit Zustand, Abrufen und letzter IP, **Widerrufen**.
- Über HTTP verbunden? Ein roter Hinweis rät zu HTTPS oder einem SSH-Tunnel, bevor der Code angezeigt wird.
- Protokoll: *Umzugscode angelegt/widerrufen*, *Umzugspaket geliefert* (mit Größe und IP).

### 🔐 Wie das Portal den Server holt
- `POST /api/migration/info` (Bearer = Umzugscode): Vorschau – Version, Titel, Zahlen, Domains, Ports. Verbraucht keinen Abruf.
- `POST /api/migration/export` (Bearer = Umzugscode): erstellt den **Klon** wie unter 💾 Backup (Programm, Konfiguration, Benutzer,
  Zugangsdaten, Datenbanken, APRS, eigene Dateien, Paketversionen, Repository) und liefert ihn **verschlüsselt** aus.
- Verschlüsselung `n8mig` (nur Standardbibliothek, auch ohne HTTPS sicher): Schlüssel aus dem Geheimteil des Codes per **scrypt**,
  SHAKE-256-Schlüsselstrom und **HMAC-SHA-256** über alles (encrypt-then-MAC). Ohne passenden Code oder bei der kleinsten Änderung
  verwirft das Portal das Paket. `dashboard/n8mig.py` ist im Portal identisch (`portal/n8mig.py`, per Test geprüft).
- Das Paket ist **portalfertig**: im Klon sind das eigene HTTPS von HBlink4 und das Let's Encrypt der APRS-Domains ausgeschaltet –
  auf dem neuen Server übernimmt nginx des Portals Port 80/443 und leitet die Domains an das Dashboard weiter. Die Prüfsummen werden
  erst danach gebildet, die Wiederherstellung prüft das Archiv also vollständig wie jedes Backup. **Der alte Server bleibt unverändert.**
- Zu viele falsche Codes von einer Adresse sperren sie 15 Minuten. Bei privatem Dashboard brauchen nur diese beiden Endpunkte keine
  Sitzung (sie prüfen den Code selbst); CSRF (`X-Dashboard`) gilt auch für sie.
- Kein Zwischenstand bleibt liegen: unverschlüsseltes und verschlüsseltes Paket werden nach dem Senden gelöscht.

### 🛠️ Wiederherstellen ohne Rückfragen
- `scripts/setup_restore.py VERZEICHNIS BACKUP.tar.gz --yes [--account BENUTZER]`: für den Root-Helfer des Portals. Die Vorschau wird
  angezeigt, die Bestätigung *RESTORE* gilt als gegeben, der Dienst-Benutzer kommt aus dem alten Server. Sonst alles wie bisher
  (Ziel-Backup vorher, Rollback bei Fehlern, Paketprüfung mit der Python-Version des Ziels).
- `create_archive(…, stage_hook=…)`: Klon-Kopie vor den Prüfsummen ändern (nutzt der Umzug).

### 🧪 Tests
- `tests/test_migration.py`: Ver- und Entschlüsselung (mehrere Blöcke, falscher Code, verändertes Byte → nichts bleibt liegen),
  Codes (Abrufe, Ablauf, Widerruf, Sperre nach Fehlversuchen, falsches Präfix), Vorschau mit Domains und Ports, der ganze Weg über
  die API bis zum entschlüsselten Klon, den `unpack_archive` vollständig prüft – mit HTTPS aus im Klon und unverändertem alten Server.
- Zusätzlich gegen das echte Portal geprüft: Portal prüft Adresse und Code, holt 147 MB in 7 s, entschlüsselt und übergibt.

## [1.7.0] – 2026-11-24

**Portal-Zugang: API-Token für das HobbyRadioPortal – APRS und DAPRS lassen sich jetzt dort verwalten.**

### 🔌 API-Token
- Neu im Adminbereich unter **🔑 Sessions → 🔌 Portal-Zugang (API-Token)**: Token anlegen (Name), **einmal anzeigen und kopieren**,
  Liste mit den letzten vier Zeichen, angelegt von/wann, zuletzt benutzt, letzte IP, **Beenden** (widerrufen). Höchstens 20 Token.
- Token `hb4p_…` mit 256 Bit Zufall; gespeichert wird nur der SHA-256 (neue Tabelle `api_tokens` in `dashboard.db`, kommt mit ins Backup).
- Anmeldung per `Authorization: Bearer …`. Ein Token handelt mit der Rolle **Admin** (nie Superadmin) und erreicht **nur**
  öffentliche `/api/`-Daten, `/api/admin/settings`, `/api/admin/aprs…` und `/api/admin/audit`. Gesperrt: Benutzer, Sitzungen,
  Token, Backups, Anmeldung/Passwort, Updates, Neustarts sowie die Einstellungsbereiche *Dashboard access*, *HTTPS & web* und *Updates*.
- CSRF-Schutz (`X-Dashboard: 1`) gilt weiter. Im Protokoll steht der Token als `api:<Name> (<Portal-Benutzer>)` (Kopfzeile `X-Portal-User`).
- Kommandozeile: `python -m dashboard.auth api-token create NAME | list | revoke ID [--db PFAD]` – z. B. für Installer.
- Neue Endpunkte (nur für angemeldete Admins, nicht für Token): `GET/POST /api/admin/api-tokens`, `DELETE /api/admin/api-tokens/{id}`.

### 🛰️ Wofür
- Das [HobbyRadioPortal](https://github.com/dhartmann1979/HobbyRadioPortal) 0.5.0 bringt damit den kompletten Tab **📡 APRS** ins
  Portal: APRS-Server, Uplink & Downlink (APRS-IS, CB-APRS, manuell), **DAPRS** (Erkennen im DMR-Server und Weitergabe an APRS,
  SSID/Symbol/Kommentar je ID), Repeater-/Hotspot-Objekte, Karte, APRS-Domains, verbundene Clients, Neustart, Passcode.

### 🧪 Tests
- `tests/test_api_tokens.py`: anlegen/benutzen/widerrufen, ungültige Namen, erlaubte und verbotene Pfade, gesperrte Einstellungen,
  Protokolleintrag mit Portal-Benutzer, CSRF auch mit Token, ohne Token bei privatem Dashboard 401.

### 📖 Doku
- [Adminbereich → Sessions](docs/de/adminbereich.md#-sessions--log--system) mit neuem Screenshot, [Sicherheit → API-Token](docs/de/sicherheit.md#api-token-für-das-hobbyradioportal),
  [Betrieb → Im HobbyRadioPortal](docs/de/betrieb.md#im-hobbyradioportal), [APRS → Im HobbyRadioPortal](docs/de/aprs.md#im-hobbyradioportal).

## [1.6.2] – 2026-11-24

### 🔌 Für das HobbyRadioPortal
- Neuer Endpunkt **`GET /api/last-heard`**: dieselbe Liste wie *Last Heard* im Dashboard (Rufzeichen, DMR-ID, Talkgroup, Zeitschlitz,
  Quelle, FRID, aktiv), bisher nur über den WebSocket zu haben. Wie alle Live-Daten gehen IP-Adressen nur an Admins (`view_for`).
  Das Plugin `dmr` im [HobbyRadioPortal](https://github.com/dhartmann1979/HobbyRadioPortal) füllt damit „Zuletzt gehört“.
- Doku: [Betrieb → Im HobbyRadioPortal](docs/de/betrieb.md#im-hobbyradioportal) listet alle Schnittstellen, die das Portal liest.
- Test: der Endpunkt gibt die Liste nur über `view_for` heraus.

## [1.6.1] – 2026-11-24

**Live-Ansicht aufgeräumt: „🔌 Verbundene Systeme“ – ein gemeinsames Raster, eine schlanke Karte für alles**

Bisher standen OpenBridge, Repeater, Hotspots, Apps, Netzwerke und Outbound-Links in eigenen Bereichen, die auf breiten
Bildschirmen in zwei bzw. drei Spalten (`column-count`) ungleich übereinander rutschten. Jede Art hatte ihren eigenen Kartenaufbau
(OpenBridge mit Chips, Stationen mit zweispaltiger Textliste, Badge in eigener Zeile). Das ist jetzt einheitlich.

### 🧱 Ein Raster für alle verbundenen Systeme
- Ein Abschnitt **🔌 Verbundene Systeme** mit Gesamtzahl ersetzt die sieben Einzelbereiche. Alle Karten stehen in **einem Raster**
  mit gleich breiten Spalten (mind. 300 px): am großen Monitor 4–6 nebeneinander, am Tablet 2, am Smartphone 1.
- Karten einer Reihe sind **gleich hoch**; die Zeitschlitz-Zeile sitzt immer unten.
- Reihenfolge: OpenBridge → Repeater → Hotspots → Apps → Netzwerk eingehend → Unbekannte Geräte → Netzwerk ausgehend,
  innerhalb einer Art steht oben, wer gerade spricht.
- **Filter-Pillen** über dem Raster: *Alle 7 · ↔️ OpenBridge 1 · 📶 Repeater 2 · …* – Zählung und Filter in einem. Die Auswahl
  merkt sich der Browser. Gibt es nur eine Art, entfällt die Leiste.
- Ist nichts verbunden, steht *Keine Systeme verbunden*.

### 🪪 Die schlanke Karte (gleich für Repeater, Hotspot, App, Netzwerk, Outbound und OpenBridge)
- **Kopf:** Avatar mit kleinem Art-Symbol unten rechts (📶 📱 📲 🔗 ❔) · Rufzeichen + ID · darunter Login-Art als kleines Etikett
  (**✓ FRID** grün, **👤 Gast** gelb, 🔀 Anzahl Übersetzungen) und Standort · rechts der Zustand als Pille:
  **ON AIR**/**LIVE** (grün, pulsierend), *online*, *n verpasst* (gelb), *wartet*/*offline* (rot).
- **Farbe pro Art** als Streifen links: OpenBridge orange, Repeater grün, Hotspot hellblau, App violett, Netzwerk cyan, Unbekannt gelb.
- **Eine Kennzahlen-Zeile mit vier gleich breiten Feldern:**
  Stationen: *Online · TX MHz · TS1 · TS2* (RX-Frequenz im Tooltip), Outbound: *Online · Server · TS1 · TS2*,
  OpenBridge: *Online · Server · Talkgroups · Heute ↓ empfangen ↑ gesendet*. Am Smartphone 2 × 2.
- Talkgroups als kleine Chips, höchstens zwei sichtbar, der Rest als **+N** (Liste im Tooltip). *Alle* (keine Konfiguration) grün.
- Unten wie bisher die Zeitschlitze (`TS1 IDLE · TS2 IDLE` bzw. RX/TX/HANG mit Sprecher); bei OpenBridge jedes laufende Gespräch als Zeile.
- Ein Klick auf den Kopf öffnet wie bisher die Detailansicht bzw. bei OpenBridge den Tab OpenBridge.
- Der Hinweistext bei unbekannten Geräten steht nicht mehr über dem Raster; die gemeldete Software steht direkt auf der Karte
  (*Minden · OpenGD77-Net · v4.2*), der Weg zur Geräteerkennung weiterhin in der Detailansicht.

### 🐞 Behoben
- **Outbound-Karte zeigte rohes HTML** (`<span class="hidden-ip" …>`), wenn die Adresse für Gäste verborgen ist – der Statustext
  wurde samt Adress-HTML escaped. Jetzt wird nur der Fehlertext escaped, die Adresse erscheint als 🔒.
- Name und ID im Outbound- und OpenBridge-Kopf laufen jetzt über `escapeHtml`. Der OpenBridge-Klick übergibt den Namen über
  ein `data-`Attribut statt als JavaScript-String (Namen mit Apostroph brachen den Klick).
- Gast-Karten färbten durch die Klasse `auth-guest` den ganzen Karteninhalt gelb – entfernt.

### 🌐 Sprache
- Neue Texte deutsch und englisch: *Verbundene Systeme, Keine Systeme verbunden, Unbekanntes Gerät, Netzwerk ein-/ausgehend,
  Ausgehende Verbindung, n verpasst, wartet, kein Verkehr …*

### 📖 Doku
- [Dashboard → Verbundene Systeme](docs/de/dashboard.md#-verbundene-systeme) neu beschrieben; neue Screenshots
  `connected-systems.png`, `connected-systems-filter.png`, `connected-systems-en.png`, aktualisiert `dashboard-desktop.png`,
  `dashboard-mobile.png`, `dashboard-stations.png`, `dashboard-freeradioid-card.png`, `dashboard-guest-card.png`,
  `openbridge-card.png`, `device-type-app.png`, `device-type-unknown.png`.

## [1.6.0] – 2026-11-24

**Vollständige Backups, Wiederherstellung (auch beim Initial Setup) und verschlüsseltes AutoBackup** – Beitrag von SA7BNT
(Pull Request #2), eingebaut auf den Stand 1.5.0 mit Sicherheits-Headern, N8 Kit und Update-Rollback.

### 🔗 Einbau in 1.5.0 (N8 Kit, Sicherheit, Update-Guard)
- **Update und Backup schließen sich aus:** *Update jetzt installieren* wartet nicht auf eine laufende Sicherung/Wiederherstellung,
  sondern lehnt mit Hinweis ab; umgekehrt starten Backup, AutoBackup und Wiederherstellung nicht während eines Updates.
- **Kein geklonter Update-Zustand:** `update.pending`/`update.result` des N8 update guard kommen nicht ins Backup. Sonst würde ein Klon
  nach dem Einspielen eine fremde Update-Prüfung oder gar einen Rollback anstoßen.
- **Sicherheits-Header bleiben:** Backup-Download, Schlüssel-Export und Uploads laufen über den eigenen Server; die
  Content-Security-Policy musste dafür nicht gelockert werden. Die Backup-Routen erscheinen nirgends öffentlich (API-Doku bleibt aus).
- **Sprache:** Die Backup-Oberfläche ist deutsch; mit **EN** erscheint sie auf Englisch (`i18n-dashboard.js`). Der Menüpunkt heißt
  *💾 Backup* / *💾 Backup*, die Kacheln nutzen das N8-Design der APRS-Übersicht (`ap-card`).
- **N8 Kit 1.0.1:** Absätze, die im Quelltext über mehrere Zeilen gehen, werden als Ganzes übersetzt (vorher Zeile für Zeile, deshalb blieben sie stehen).
- **Doku:** Screenshots *Admin → Backup* (deutsch und englisch); Querverweise zwischen [Backup](docs/de/backup.md), [AutoBackup](docs/de/autobackup.md) und [Sicherheit & N8 Kit](docs/de/sicherheit.md).

### Wiederherstellung mit unterschiedlichem Python

- Der Initial Restore und die Archivprüfung im Dashboard lehnen Backups nicht mehr pauschal wegen einer anderen Python-Unterversion ab. Quelle und Ziel benötigen Python ab 3.9.
- Bei einem Versionswechsel prüft der Diensthelfer vor dem Stoppen vorhandener Dienste den Programmcode und baut/installiert die gesicherten Anwendungspakete in einer Testumgebung. Inkompatibilitäten brechen vor dem Ersetzen ab; vorbereitete Pakete werden für die endgültige Umgebung wiederverwendet.
- Die Anwendungspakete behalten ihre Versionen. pip/setuptools/wheel werden für Ziel-Python vorbereitet; Quell- und Zielversion sowie die zusätzliche Prüfung erscheinen in der Vorschau. Rücknahme und Wiederherstellungsbackup bleiben erhalten.

### Gespeicherte Backups löschen

- Admin → Backup bietet für jede gespeicherte Sicherung eine Löschschaltfläche mit Bestätigung.
- Löschen betrifft nur lokale Archive; SFTP-/Drive-Kopien bleiben erhalten. Nur Superadmins dürfen löschen, laufende Sicherungen, Wiederherstellungen und Updates sind geschützt.

### Verschlüsseltes AutoBackup

- Admin → Backup: tägliche/wöchentliche vollständige Sicherungen mit Zeitzone, Aufbewahrung, Verlauf und manuellem Start; Ziele SFTP und Google Drive.
- age verschlüsselt Archive und gespeicherte Zugangsdaten. Exportierbarer Wiederherstellungsschlüssel außerhalb des Backups; SFTP mit SSH-Hostschlüsselprüfung, Drive mit eigenem OAuth-Client und erneuerten Tokens.
- Inhaltsprüfung vor dem Upload und vollständiges Rücklesen danach. Bereinigung nur katalogisierter AutoBackups nach Erfolg auf allen aktivierten Zielen; Wiederholungen bei Fehlern.
- Verschlüsselte Archive im Adminbereich und beim Initial Setup wiederherstellbar. Klone können übernommene Zugangsdaten mit dem alten Schlüssel entsperren und den Zeitplan bewusst neu aktivieren.
- Vorbereitung mit `sudo ./scripts/install_autobackup.sh`; Anleitung: [AutoBackup](docs/de/autobackup.md).

### Backup beim Initial Setup wiederherstellen

- Neue Auswahl zu Beginn von `scripts/setup.sh`: neu einrichten oder eine vorhandene vollständige Sicherung übernehmen.
- Archivprüfung und Vorschau vor Konfigurations-/Datenänderungen; Bestätigung mit `RESTORE`, Anmeldung nachher mit dem Quellkonto.
- Frische Ziele bekommen Python-Umgebung, zunächst gestoppte Dienste und den vorhandenen Wiederherstellungshelfer automatisch eingerichtet. HTTPS übernimmt bei Bedarf die certbot-Voraussetzung.
- Vorhandene Installationen behalten ihr Dienstkonto und die automatische Rücknahme; ein fehlgeschlagener Erstaufbau bleibt gestoppt und deaktiviert. Der Wiederherstellungsdienst läuft unabhängig von der Setup-Konsole.

### 💾 Vollständige Backups und Wiederherstellung

- Neuer Menüpunkt **Admin → Backup** für den Superadmin: vollständiges Archiv erstellen, herunterladen und vor der Wiederherstellung prüfen.
- Enthalten sind Programmcode, lokale Änderungen, Git-Versionsstand, Konfigurationen, Benutzer und Zugangsdaten, SQLite-Datenbanken einschließlich WAL-Inhalten, APRS-Daten, Statistiken, Bilder, Zertifikate und eigene Dateien. Python-Paketversionen und installierte systemd-Dienste werden dokumentiert.
- Wiederherstellung auf einer vorbereiteten Linux/systemd-Installation mit Python ab 3.9 und Kompatibilitätsprüfung bei abweichender Unterversion. Installationspfade werden angepasst; Zielserver-Dienstkonto und systemd-Einrichtung bleiben erhalten. Die Python-Umgebung wird mit den gesicherten Anwendungspaketversionen neu erstellt.
- Separater, einmalig installierter Diensthelfer stoppt beide Dienste, erstellt ein automatisches Wiederherstellungsbackup und startet die geklonte Installation. Fehler beim Einspielen oder Dienststart führen zur Rücknahme einschließlich der ursprünglichen Python-Umgebung.
- Archivprüfung mit SHA-256, Größenlimits, SQLite-Prüfung und Schutz vor fremden Dateipfaden, Links und doppelten Einträgen. Wiederherstellen erfordert Archivvorschau, erneute Passwortbestätigung und `RESTORE`; importierte Sitzungen werden beendet.
- Anleitung: [Backup und Klonen](docs/de/backup.md). Betriebssystem, Firewall, DNS und externe Dienste sind nicht Bestandteil eines HBlink4-Klons.

## [1.5.0] – 2026-11-24

Sicherheit, Sprache und ein Update-System, das in **HBlink4-FreeRadioID, adn-frn-server, N8-HotSpot und N8 Crosslink** gleich aussieht und gleich funktioniert (**N8 Kit**). Ausführlich: [docs/de/sicherheit.md](docs/de/sicherheit.md).

### 🔐 Sicherheit
- **API-Beschreibung aus:** `/docs`, `/redoc` und `/openapi.json` antworten mit 404 (vorher lagen dort alle Routen samt Admin-Endpunkten und Schemas offen). Zum Entwickeln: `N8_API_DOCS=1`.
- **Neue Header bei jeder Antwort:** `Content-Security-Policy` (nur eigene Skripte/Styles/Schriften, Verbindungen nur zum eigenen Server, `object-src 'none'`, `base-uri`, `form-action`, `frame-ancestors`), `Strict-Transport-Security` über HTTPS (auch hinter einem Proxy mit `X-Forwarded-Proto`), `Permissions-Policy`, `Cross-Origin-Opener-Policy`/`-Resource-Policy`. Der Header `server: uvicorn` entfällt.
- **XSS geschlossen:** Alle Render-Funktionen geprüft. Ungeescapt waren Rufzeichen und Standort auf der Repeater-Karte, das Rufzeichen im Slot, die Ereignisliste (*Recent Events*), Status und Name der Outbound-Links, der OpenBridge-Status und der Tooltip übersetzter Talkgroups – jetzt alle über `escapeHtml`.
- **Eingaben vom Gerät bereinigt:** HBlink4 entfernt aus den Textfeldern der Anmeldung (Rufzeichen, Standort, Beschreibung, URL, Software, Paket) HTML-Zeichen und Steuerzeichen, bevor sie irgendwohin gehen.
- Doku mit Beispielen für **Caddy** und **nginx** als Reverse-Proxy.

### 🌐 Sprache DE | EN
- Umschalter **DE | EN** in der Kopfzeile (Dashboard und APRS-Karte), **Standard Deutsch**. Umschalten ohne Neuladen; die Wahl gilt per Cookie für alle N8schicht-Oberflächen auf dem Server. `?lang=en` für Links.
- Deutsche Texte für Menü, Statusleiste, Live-Ansicht, Statistik, OpenBridge, Talkgroups, Configuration-Tab, Adminbereich (alle Settings-Abschnitte, Aussehen, Links, OpenBridge-Editor, Import, APRS, System) und APRS-Karte (`dashboard/static/i18n-dashboard.js`).
- Statusleiste: Kurz- und Langtext getrennt (*Live-Daten* / *Live*), damit sie sich übersetzen lassen.

### ⬆️ Updates wie in N8 Crosslink
- Hinweis unter der Statusleiste im N8-Kit-Stil: *Update verfügbar: alt → neu* mit **Was ist neu?**, **Jetzt aktualisieren**, **Details**, **Später** (einen Tag).
- **Jetzt aktualisieren** öffnet ein Fenster mit Neuerungen und Passwortabfrage, danach drei Schritte mit Fortschritt (*geladen und eingespielt → Dienst startet neu → Weboberfläche wird geprüft*); die Seite lädt danach neu. Ein falsches Passwort lässt das Fenster offen.
- **Admin → System → ⬆️ Updates**: gleiche Kachel wie in den anderen Projekten (installiert, GitHub, zuletzt geprüft, automatische Prüfung, letztes Update, Branch, Neustart, Berechtigung).
- **Rollback:** Vor dem Neustart wird der alte Stand gemerkt; die neue Version prüft ihre eigene Weboberfläche. Antwortet sie nicht, setzt `scripts/n8-update-guard.sh` (`ExecStartPre` in `hblink4-dash.service`) nach drei Starts auf den alten Commit zurück. Ergebnis unter *Letztes Update*. Bestehende Installationen: einmal `sudo ./scripts/install_services.sh`.

### 🧪 Tests
- `tests/test_security.py`: API-Doku aus, alle Header, HSTS hinter Proxy, kein `server`-Header, Bereinigung der Gerätefelder, Rollback nach drei Starts, Bestätigung nach erfolgreichem Start, Kit-Dateien eingebunden.

## [1.4.0] – 2026-11-24

### 📻 Talker Alias
- HBlink4 liest den **DMR Talker Alias** aus (den Namen, den das Funkgerät mitsendet, z. B. „DL1ABC Hans“). Quellen sind der Sprachrahmen (Embedded LC, FLCO 4–7) und **DMRA**-Pakete von MMDVMHost/DMRGateway. Unterstützt werden alle vier Formate (7-Bit, ISO-8859-1, UTF-8, UTF-16) bis 31 Zeichen.
- Das gilt für alle Eingänge: Repeater/Hotspots, Outbound-Links und OpenBridge. Der Alias erscheint schon nach dem ersten Block (etwa 1 s) und vervollständigt sich während des Gesprächs. Jede neue Übertragung beginnt leer.
- Neues Ereignis `talker_alias` zum Dashboard; `stream_end` trägt den Alias mit. Im Log steht jeder vollständige Alias einmal mit `📻`.
- Bisher wurden DMRA-Pakete nur bestätigt; jetzt werden sie ausgewertet. Format: Quell-ID, Blocktyp, 7 Datenbytes.

### 🎙️ Dashboard
- **Der Talker Alias ersetzt den Namen** aus der Rufzeichen-Datenbank: in Last Heard, in den Slots der Repeater-/Hotspot-Karten, in der Slot-Detailansicht und bei OpenBridge/Outbound. Er ist mit **TA** markiert; der Tooltip zeigt das Rufzeichen aus der Datenbank.
- **📈 Statistics:** neue Rangliste **📻 Talker Alias**, getrennt von den DMR-IDs: Gespräche, Sprechzeit, sendende IDs/Rufzeichen, Talkgroups, letztes Gespräch. Gleiche Namen in anderer Schreibweise werden zusammengefasst. In der Talkgroup-Tabelle zeigt *Most active* den TA der aktivsten Station.
- Die Datenbank bekommt die Spalte `talker_alias` in `tg_calls` (wird beim Start automatisch ergänzt, alte Gespräche bleiben leer).
- Demo (`?demo`) mit Talker-Alias-Beispielen.

### 🧪 Tests
- `tests/test_talker_alias.py`: 7-Bit, Latin-1 mit Umlauten, 4 Blöcke mit Teilergebnis, DMRA-Blöcke, neue Übertragung setzt zurück, Müll wird ignoriert (Vektoren aus einem unabhängigen MMDVMHost-Port).
- `tests/test_tgstats.py`: Rangliste und Zusammenfassen gleicher Namen. Ende-zu-Ende geprüft mit echtem Sprachstrom von N8 Crosslink: erst „DL1ABC“, dann vollständig „DL1ABC Hans“.

## [1.3.0] – 2026-11-22

Neue Kopfzeile mit **einem Menü** und einer schmalen **Statusleiste** darunter (gleicher Aufbau wie in frn_adn und N8-HotSpot),
eine aufgeräumte **APRS-Übersicht** im Adminbereich und eine Anleitung zum **Senden von DAPRS-Positionen** im Tab Configuration.

### 🧭 Ein Menü in der Kopfzeile
- Die Kopfzeile enthält nur noch Logo/Titel, die Reiter und rechts 🔗 Links und Anmeldung. Status-Chips stehen nicht mehr darin.
- **⚙️ Admin** ist nach dem Login ein eigener, gestrichelt umrandeter Menüpunkt; das Aufklappmenü unter dem Namen entfällt.
- **🔐 Login** steht ganz rechts. Angemeldet zeigt der Platz Avatar + Namen (Klick = Passwort ändern) und **⏻ Abmelden** daneben.

### 🟢 Statusleiste unter dem Menü
- Neue, 22 px niedrige Leiste direkt unter der Kopfzeile, kleiner als das Menü: **Live data**, **DMR server** und – bei eingeschaltetem APRS –
  **APRS online · n stations** (alle 60 s aus `/api/aprs/status`); rechts **🔇/🔊 Notifications**.
- Zustand als farbiger Punkt (grün, gelb, rot), Texte kurz und ohne ✓/✕: *Offline – click to reconnect*, *DMR server offline*.
  Ein Klick auf *Live data* verbindet weiterhin neu.
- Am Smartphone eine Zeile mit kurzen Texten (*Live*, *DMR*, *APRS*); die Statuspunkte in der Kopfzeile entfallen.

### 🗺️ APRS-Karte
- Die Kopfzeile der Karte folgt demselben Muster: Menü mit **🗺️ APRS map** und **📊 Dashboard**, darunter die Statusleiste mit Live,
  APRS-IS/CB-APRS und rechts Stationen und DMR-Stationen. Panel und Kartenknöpfe sitzen automatisch unter der Leiste (`--below-head`);
  in der eingebetteten Ansicht (Dashboard-Tab) entfällt die Leiste.

### 📡 APRS-Übersicht im Adminbereich
- Neu aufgebaut: oben fünf **Kennzahlen** (Stationen der letzten Stunde, DMR-Positionen, Clients, Pakete rein mit verworfenen Duplikaten,
  gesendet), darunter ein Raster aus Karten: **Server** (Status, Server-ID, Passcode, Ports, Version), **Uplink & downlink** (jede
  Verbindung mit Zustand, Richtung, ↓/↑-Zählern, Login, Gegenstelle, seit wann), **Stations by source** (Balken DMR/Repeater/Clients/
  APRS-IS), **DAPRS** (Positionen, gesendet, IDs ohne Rufzeichen, Repeater-Objekte), **Domains** mit Zertifikatsstatus und
  **Passcode**-Rechner; Clients und letzte Probleme als eigene Karten, die Knöpfe als Leiste darunter.

### 📍 DAPRS im Tab Configuration
- Neue Karte **📍 APRS – show your position on the map (DAPRS)**, nur wenn APRS, DAPRS und die Dekodierung im DMR-Server an sind.
- Sie richtet sich nach *DAPRS decoding*: **A · GPS im Sprachruf** (Embedded GPS) nur bei *Decode embedded GPS*; **B · GPS-Report als
  Datenruf** nur bei *Decode GPS data calls*, mit Ziel-ID aus *Accept GPS data sent to* (z. B. `900999`, Kopier-Knopf; weitere erlaubte
  Ziele werden aufgelistet), *Private call*, NMEA/LRRP unbestätigt Rate ½ und Mindestintervall.
- Dazu: wie du auf der Karte erscheinst (Rufzeichen-SSID, Symbol, Link zur Karte), ob die Position ins APRS-Netz geht, dass Gäste nur
  lokal erscheinen, und ein Hinweis für Hotspots mit DMRGateway.
- `/api/connect` liefert dafür das neue Feld `daprs` (oder `null`).

### 📚 Doku
- *Dashboard*: Abschnitt **Kopfzeile mit Menü und Statusleiste** neu (Menü- und Statustabelle, Screenshots `header-desktop`, `header-login`,
  `header-mobile`) und neuer Abschnitt **📍 DAPRS: so sendest du deine Position** mit `config-daprs.png`.
- *APRS*: Anleitung im Tab Configuration, neue Beschreibung der Übersicht und der Kartenkopfzeile; alle Karten-Screenshots neu.
- *Adminbereich*, *Anleitungen*, *Betrieb*: Login, ⚙️ Admin und Statusleiste statt Benutzermenü und ✓-Chips. `user-menu.png` entfällt.
- Screenshots neu: Dashboard (Desktop/Smartphone), Statistik, Talkgroups, OpenBridge, Configuration, APRS-Übersicht.

## [1.2.1] – 2026-11-22

Eigenes **Logo und Icon für die APRS-Karte** im N8schicht-Design und eine aufgeräumtere Karte – besonders am Smartphone
und auf hellen Kartenstilen (z. B. Topographisch).

### 🎨 Logo und Icon
- **N8schicht-APRS-Logo** (`dashboard/static/n8schicht-aprs-logo.svg`): Nachthimmel mit Mond wie beim DMR-Logo, grüner
  Karten-Pin mit Funkwellen, gepunktete APRS-Spur, „N8“ und Plakette **APRS**. Es steht in der Kopfzeile der Karte, wenn für
  die Domain kein eigenes Logo hochgeladen ist (bisher: Logo des Dashboards).
- **APRS-Icon** ohne Schrift (`n8schicht-aprs-icon.svg`, `n8schicht-aprs-icon-192.png`), bis 16 px lesbar: Favicon,
  Browser-Tab und Homescreen-Symbol der Karte.
- Im Adminbereich heißt der Knopf bei den Domain-Logos **↺ Default** und stellt das APRS-Logo wieder her.

### 🗺️ Karte
- **Smartphone:** Die Stationsliste ist jetzt eine Leiste mit Griff und Zählern („📍 224 stations · 📻 4 DMR“); antippen klappt
  sie auf und zu. Zugeklappt verdeckt sie nur noch einen schmalen Streifen der Karte (vorher wurde die Liste mitten in den
  Filtern abgeschnitten). Der ☰-Knopf in der Kopfzeile entfällt.
- **Filter** stehen in einer Zeile und lassen sich seitlich wischen, statt über drei Zeilen umzubrechen.
- **Panel und Popups deckender** (Glas mit 86 % statt 72 %): auf hellen und bunten Karten (OpenStreetMap, Topographisch) gut lesbar.
- **Kartennachweis kürzer:** Der Hinweis auf die APRS-Symbole steht jetzt unten in der Stationsliste; am Smartphone ist der
  Kachel-Nachweis kleiner und braucht nur noch eine Zeile.

### Doku
- [docs/de/aprs.md](docs/de/aprs.md): neuer Abschnitt *Logo und Icon*, Screenshots der Karte neu.

## [1.2.0] – 2026-11-22

**APRS für DMR Die N8schicht:** ein APRS-Server in Python, Uplink & Downlink wahlweise zu APRS-IS, CB-APRS oder eigenen
Servern, **DAPRS** (GPS-Positionen von DMR-Funkgeräten werden APRS-Positionen) und eine Live-Karte im N8schicht-Design –
auch unter bis zu drei eigenen Domains mit Let's-Encrypt-Zertifikat. Alles im Adminbereich unter **📡 APRS**.
**APRS ist nach dem Update ausgeschaltet**; es ändert sich nichts, bis du es einschaltest. Anleitung: [docs/de/aprs.md](docs/de/aprs.md).

### 🛰️ DAPRS – GPS aus dem DMR-Verkehr (DMR-Server)
- **Embedded GPS:** Funkgeräte, die ihre Position während eines Sprachrufs senden („GPS Info“-LC in den Bursts B–E),
  werden erkannt. Jeder Block wird vollständig geprüft (Hamming, Spaltenparität, Prüfsumme); fehlerhafte werden verworfen.
- **GPS-Datenrufe:** Datenkopf + Rate-½-Blöcke mit **NMEA** (`$GPRMC`/`$GNRMC`/`$GPGGA`/`$GNGGA`, auch als UTF-16-SMS
  und in IP/UDP) und **Motorola LRRP** (UDP 4001), z. B. „Digital APRS“ als Privatruf an `900999`. Rate ¾ und Rate 1
  werden nicht geraten, sondern gezählt.
- Ziele einschränkbar (*Accept GPS data sent to*), Wiederholungen derselben Station innerhalb von 10 s werden unterdrückt.
- Kostet im Hot Path nur einen Vergleich pro Burst; neue Logzeile `📍 DAPRS … position from …`; neues Ereignis
  `gps_position` an das Dashboard. Neue DMR-Einstellungen `dmr.daprs.*` (folgen dem APRS-Schalter).

### 📡 APRS-Server (Dashboard)
- APRS-IS-kompatibel: Port **14580** mit Filtern (`r/ a/ p/ b/ o/ t/ s/ d/ e/ g/ u/ m/ f/`, Ausschluss mit `-`,
  `#filter` im Betrieb) und **10152** Full Feed; Login mit Passcode, `logresp`, Keep-alive, q-Konstrukt (`qAC`, `qAR`, `qAO`),
  Schleifen- und Duplikatschutz (30 s), Flutschutz, Verbindungsgrenzen pro IP, langsame Clients werden getrennt.
- Nachrichten erreichen ihren Empfänger auch außerhalb seines Filters; Clients ohne gültigen Passcode dürfen nur empfangen.
- Ports nur nach Einschalten (*Open the APRS-IS ports*) und nur mit gesetzter **Server-ID** (Rufzeichen).

### 🌍 Uplink & Downlink – wählbar
- **APRS-IS** (Vorgabe `euro.aprs2.net:14580`), **CB-APRS** (`eu.cbaprs.net:27235`, eigenes Login und Passcode oder `-1`)
  oder **manuell**: beliebig viele eigene Server, jeder mit Login, Passcode, Downlink-Filter und Richtung
  (⇅ hoch & runter, ↑ nur hoch, ↓ nur runter).
- Gesendet wird nur über verifizierte Verbindungen; was aus einem Netz kommt, geht nie in ein anderes zurück.
- Änderungen wirken sofort: Server und Verbindungen starten von selbst neu.

### 📍 DMR → APRS
- Rufzeichen aus der ID-Liste (FreeRadioID.net/radioid.net), **SSID** (Vorgabe 7), **Symbol**, **Kommentar** mit
  Platzhaltern (`{tg}`, `{repeater}`, `{dmrid}`, `{slot}`, `{server}`), Tabelle **pro DMR-ID** (eigenes Rufzeichen, SSID,
  Symbol, Kommentar oder abschalten).
- Höchstens eine Position pro Station und Minute ins Netz (einstellbar); **Gäste** (FreeRadioID-Gastzugang) nur auf der lokalen Karte.
- **Repeater als APRS-Objekte** aus den Login-Daten (Frequenz, Ablage, Colour Code); Hotspots möglich, aber aus
  (Wohnadressen); Objekte verlassener Repeater werden gelöscht gemeldet.

### 🗺️ APRS-Karte
- Leaflet-Karte im N8-Design (folgt dem Farbprofil, dunkle Karte bei dunklen Profilen) mit Stationsliste, Suche,
  Filtern (DMR, Repeater, Clients, APRS-IS/CB-APRS, Wetter), APRS-Symbolen, Detailfenster (QTH-Locator, DMR-ID,
  Talkgroup, Hotspot/Repeater, Art der GPS-Meldung, Avatar, Wetter, Rohpakete), Spuren und Live-Paketliste per WebSocket.
- Unter `/aprs`, als Tab **🗺️ APRS** im Dashboard und unter **bis zu drei eigenen Domains** – jede mit eigenem Titel,
  Untertitel und Logo; dort steht unter `/` die Karte, das Dashboard unter `/dashboard`. Am Smartphone als Bottom-Sheet.
- Öffentlich oder nur mit Login – unabhängig vom Dashboard. Kartenstile: automatisch, dunkel, OpenStreetMap, OpenTopoMap, eigener Kachelserver.

### 🔒 Let's Encrypt für die APRS-Domains
- Domains mit *HTTPS* kommen als zusätzliche Namen in das Zertifikat des Dashboards – nur wenn sie per DNS auf diesen
  Server zeigen (sonst eine Logzeile statt eines kaputten Zertifikats). Fehlende Namen werden im Hintergrund nachgeholt
  und ohne Neustart geladen; HTTP leitet auf HTTPS derselben Domain um. Die Übersicht zeigt den Status jeder Domain.

### 💾 Speicherung
- Eigene SQLite-Datenbank `dashboard/data/aprs.db` (Stationen, Spuren, Rohpakete), Schreiben gebündelt im Hintergrund,
  **höchstens 90 Tage** (Vorgabe: Stationen/Spuren 30 Tage, Rohpakete 7 Tage), stündliche Bereinigung.

### ⚙️ Adminbereich und Installation
- Neuer Bereich **📡 APRS**: Übersicht (Ports, Server-ID mit Passcode, jede Verbindung mit Zustand und Zählern, DAPRS,
  Stationen, Zertifikatsstatus, Passcode-Rechner, Clients mit **Disconnect**), Server, Uplink & Downlink, DAPRS-Erkennung,
  DMR → APRS, Karte, Domains.
- `scripts/setup.sh` hat einen neuen Schritt **APRS** (Vorgabe aus): Server-ID, Karten-Domains, Ports, Netz; öffnet bei
  Bedarf TCP 14580/10152 in ufw. `scripts/check.sh` zeigt die APRS-Ports.

### Technik
- Neue Dateien: `hblink4/daprs.py`, `dashboard/aprs/` (`packet.py`, `filters.py`, `store.py`, `service.py`),
  `dashboard/static/aprs.html`, Leaflet 1.9.4 (`dashboard/static/vendor/leaflet/`, BSD-2) und die APRS-Symbole von
  hessu/aprs-symbols (`dashboard/static/aprs-symbols/`, Lizenzen in `COPYRIGHT.md`), `scripts/e2e_daprs.py`.
- Keine neuen Python-Abhängigkeiten. Neue Tests: `tests/test_daprs.py`, `tests/test_aprs.py`; insgesamt 323.

### Wichtig beim Update
- Nichts zu tun: APRS bleibt aus. Zum Einschalten: Adminbereich → **📡 APRS** oder `sudo ./scripts/setup.sh` erneut ausführen.
- Für APRS-Apps die Ports TCP 14580 (und 10152) in der Firewall öffnen; für eigene Karten-Domains DNS-Einträge anlegen.

## [1.1.1] – 2026-11-22

- Link-Site-Icons werden um Mitternacht neu geladen; im Admin-Linkmenü gibt es zusätzlich **Refresh site icons now**.
- Der automatische GitHub-Updatecheck läuft zu vollen Stunden (bei Intervallen über einer Stunde an den passenden vollen Stunden).

## [1.1.0] – 2026-11-22

Frei einstellbare Farben mit hellem Profil und Favicons im Link-Menü. Das Farbsystem (**N8 Theme**) ist jetzt in allen
N8-Oberflächen gleich: diesem Dashboard, der [FRN-Weboberfläche](https://github.com/dhartmann1979/adn-frn-server) und dem
[N8-Hotspot](https://github.com/dhartmann1979/N8-HotSpot).

### 🎨 Aussehen (Adminbereich → Appearance)
- **Neues Farbprofil ☀️ Daylight** – hell, für Tageslicht. Alle Bereiche (Live, Statistik, OpenBridge, Talkgroups, Dialoge,
  Adminbereich) haben dafür eine eigene helle Darstellung (`dashboard/static/n8-light.css`).
- **Jede Farbe frei wählbar:** zusätzlich zu Akzent und Hintergrund jetzt *Accent 2* (Verlauf von Knöpfen und Titel),
  die drei Leuchtfarben des Hintergrunds, *Text* und *Card tint*. „from profile“ zeigt, welche Farbe noch aus dem Profil kommt; ↺ setzt sie zurück.
- **Neuer Regler Roundness** (Ecken von Karten und Knöpfen, 0–28 px).
- **Lesbarkeitsprüfung:** warnt, wenn Text auf dem gewählten Hintergrund schlecht lesbar ist (Kontrast unter 4,5 : 1).
- Farbcodes werden auf dem Server geprüft (`dashboard/n8theme.py`); ungültige Werte werden abgelehnt statt gespeichert.
- Neue Einstellungen: `theme.accent2`, `theme.glow1`–`glow3`, `theme.text`, `theme.panel`, `theme.radius`. Bestehende Einstellungen bleiben gültig.

### 🔗 Link-Menü mit Site-Icons
- Web-Links zeigen das **Favicon der verlinkten Seite** statt des Emojis. Das Dashboard holt es beim Start und nach dem Speichern
  der Links, prüft es und speichert es in SQLite (`link_icons`, 30 Tage; fehlende werden stündlich neu versucht).
  Besucher laden das Bild vom Dashboard (`/api/link-icon/…`), nicht von der fremden Seite.
- Neuer Schalter **site icon** je Link (Vorgabe an); für `mailto:`, `/pfad` und `#tab` ausgegraut.
- Sicherheit: nur öffentliche Adressen (Schutz gegen SSRF, auch über Weiterleitungen), max. 256 KB, nur echte Bilder,
  SVG ohne Skripte und externe Verweise, Auslieferung mit strenger Content-Security-Policy.

### Technik
- Neue Dateien: `dashboard/static/n8-theme.js`, `n8-theme.css`, `n8-light.css`, `dashboard/n8theme.py`, `dashboard/siteicons.py`.
- Neue Tests: `tests/test_n8theme.py`, `tests/test_siteicons.py` (Netz gemockt); insgesamt 282.

## [1.0.0] – 2026-11-21

Erste Version mit Versionsnummer. Sie fasst alles zusammen, was diese Ausgabe gegenüber dem
originalen HBlink4 (Stand 4.8.0) mitbringt. Ab hier steht jede Änderung mit eigener Nummer in dieser Datei.

### Neu im Dashboard
- **Live-Ansicht für Desktop und Smartphone:** feste Kopfzeile mit Menü (Live, Statistics, OpenBridge,
  Talkgroups, Configuration). Am Handy ist die Kopfzeile nur noch eine Zeile plus Tabs; Live und DMR sind dort zwei Statuspunkte.
- **Statistik-Kacheln:** Verbindungen, laufende Gespräche, Gespräche und Sprechzeit heute, OpenBridge,
  FreeRadioID. Am Handy als 3×2-Raster statt sechs Zeilen.
- **Last Heard neu gebaut:** kompakte Zeilen statt breiter Tabelle. Am Desktop eine Zeile pro Eintrag,
  Talkgroup-Name direkt hinter der Nummer; am Handy zwei kurze Zeilen, nichts wird abgeschnitten.
  Es stehen die ersten 8 (Handy: 5) Einträge da, **Show all** zeigt alle. Wer gerade spricht, steht immer oben.
- **Stationen als Raster:** Repeater, Hotspots, Apps, Netzwerke, Outbound-Links und OpenBridge stehen als schmale Karten
  nebeneinander; am breiten Bildschirm stehen die Bereiche zusätzlich in zwei Spalten. Die Zeitschlitze sind kurze Zeilen
  (frei: eine Zeile; aktiv: RX/TX, Sprecher, Talkgroup mit Name, Dauer).
- **Stationsinfo zu jeder DMR-ID:** Klick auf einen Sprecher (Last Heard, Zeitschlitze, OpenBridge) öffnet die Daten von
  FreeRadioID.net (Name, Ort, Registrierung, Profil) und das letzte Gespräch auf diesem Server.
- **Gerätearten:** eigene Bereiche für 📶 Repeater, 📱 Hotspots, 📲 Apps (Z3DMR, DroidStar, BlueDV, …) und 🔗 Netzwerke.
  Unbekannte Geräte heißen „❔ Unknown device type“ und zeigen den gemeldeten Paketnamen.
- **OpenBridge-Tab** mit allen Details eines Trunks: Zustand, Gegenstelle, Talkgroups, Verkehr heute bis 30 Tage, Gespräche.
- **Talkgroup-Verzeichnis und Talkgroup-Statistik**, **Configuration-Tab** mit der Anleitung zum Verbinden.
- **Fußzeile** mit © Die N8schicht, Version, Commit und Datum.
- **Datenschutz:** IP-Adressen und Ports von Stationen, Links und Trunks sieht nur, wer als Admin eingeloggt ist –
  der Server entfernt sie vorher.

### Neu im Adminbereich
- **Aufgeräumt in Tabs:** Users, Settings, Appearance, Links, OpenBridge, Import, Sessions, Log, System; gleich große Fenster,
  am Handy als Auswahlliste.
- **Alle Einstellungen in der Datenbank** statt in Dateien, mit Schaltern, Auswahllisten und Hilfetexten; Erweitertes unter *Advanced*.
- **Appearance:** Farbprofile, eigene Farben, Logo und Favicon hochladen (mit Vorschau), Titel und Untertitel, Logo-Größe.
- **Link-Menü** mit eigenen Links, als Menü oder Leiste.
- **OpenBridge-Editor:** Trunks Schritt für Schritt einrichten, Protokoll Classic oder FreeDMR v5, Talkgroups aus der Liste wählen
  oder ohne Filter; fertiger, editierbarer Abschnitt für die `hblink.cfg` der Gegenstelle; Abschnitte aus einer `hblink.cfg`
  lassen sich einfügen.
- **Import:** Konfigurationen von HBlink3, FreeDMR, ADN und HBlink4 übernehmen (Server, Talkgroups, Trunks, Links, Blacklist).
- **Geräteerkennung:** Listen, an denen Repeater, Hotspots, Apps und Netzwerke erkannt werden, im Adminbereich änderbar.
- **Updates:** Der Server fragt jede Stunde bei GitHub nach einer neuen Version. Admins sehen einen Hinweis mit der neuen
  Versionsnummer und diesen Änderungstexten. **⬇️ Update now** installiert mit Passwort-Bestätigung und startet neu –
  nur vorwärts, nur die angezeigte Version, nur vom eingerichteten Git-Remote. Neustart ohne sudo über systemd oder mit
  einer genau begrenzten sudo-Regel.

### Neu im DMR-Server
- **FreeRadioID.net Secure Login:** Stationen melden sich mit ihrem persönlichen FreeRadioID-Passwort an und bekommen volle
  Rechte; das Standard-Passwort ist der Gastzugang mit eigenen Gast-Talkgroups.
- **OpenBridge zu FreeDMR:** FreeDMR-Protokoll v5 (DMRE, Keep-alives, Versionsabgleich, Source Quench, wechselnde Adressen).
- **OpenBridge parallel:** Jede Talkgroup läuft über alle Trunks, deren Filter sie durchlässt, gleichzeitig; beliebig viele
  Trunks ohne Filter. Gespräche können zwischen Trunks weitergereicht werden (schaltbar), mit Echo-Schutz und Hop-Zähler gegen Schleifen.
- **Apps hören OpenBridge:** Gespräche aus OpenBridge gehen mit 55 Bytes an die Stationen; Apps wie Z3DMR haben die
  kürzeren Pakete vorher verworfen.
- **Geräteart „App“** für Handy- und PC-Apps ohne Funkgerät.

### Dokumentation
- Deutsche Anleitungen mit Screenshots: Installation, Dashboard, Adminbereich, Konfiguration, Betrieb, FreeRadioID,
  Schritt-für-Schritt-Anleitungen, Versionen.
- `scripts/e2e_openbridge.py` prüft OpenBridge von Ende zu Ende auf dem eigenen Rechner.
