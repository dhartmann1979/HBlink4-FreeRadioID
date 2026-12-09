<!-- n8logo -->
<p align="center"><img src="../images/n8logos/hblink4-logo.png" alt="HBlink4 DMR" width="340"></p>
<!-- /n8logo -->

# ⚙️ Adminbereich

[← Übersicht](../../readme.md) · [Installation](installation.md) · [Dashboard](dashboard.md) · **Adminbereich** · [APRS](aprs.md) · [Anleitungen](anleitungen.md) · [Konfiguration](konfiguration.md) · [FreeRadioID](freeradioid.md) · [Betrieb & Fehlersuche](betrieb.md)

---

Im Adminbereich stellst du **Dashboard und DMR-Server** ein, ohne SSH und ohne Config-Dateien. Alles wird in SQLite gespeichert (`dashboard/data/dashboard.db`).

## Anmelden

<p align="center">
  <img src="../images/login.png" alt="Login" width="30%">
  &nbsp;
  <img src="../images/header-login.png" alt="Kopfzeile nach dem Login" width="62%">
</p>

**🔐 Anmelden** ganz rechts in der Kopfzeile. Danach erscheint im Menü der Punkt **⚙️ Admin**; rechts steht **Avatar + Name ▾** mit Passwort ändern, Adminbereich und Abmelden. Mit *Angemeldet bleiben* gilt die Anmeldung 30 Tage, sonst 12 Stunden; beides ist einstellbar. Nach 5 Fehlversuchen ist der Login für 15 Minuten gesperrt.

## Rollen

| Rolle | Darf |
|---|---|
| **Superadmin** | alles, auch Admins anlegen. Er steht **nur** in `dashboard/config.json` und kann im Browser weder gelöscht noch herabgestuft werden. So kannst du dich nie aussperren. |
| **Admin** | sieht **IP-Adressen und Ports**, verwaltet Benutzer, alle Einstellungen, Sitzungen, Protokoll, Neustarts |
| **User** | sieht das Dashboard, auch wenn es nicht öffentlich ist; keine IP-Adressen und Ports |
| nicht angemeldet | sieht das öffentliche Dashboard ohne IP-Adressen und Ports |

**Abzeichen an den Stationen (ab 1.27.0):** Hat ein Konto eine **DMR-ID**, trägt diese Station im Dashboard ein Abzeichen vor dem
Rufzeichen – 👑 *Server owner* (gelb) für den Superadmin, 🛡️ *Admin* (blau) für Admins. Es sind dieselben Abzeichen wie an den
FRN-Stationen im N8-Client und im N8-Portal. Sie erscheinen in Last Heard, in den Zeitschlitzen, bei den verbundenen Repeatern/Hotspots
(auch deren 9-stellige ID mit zwei angehängten Ziffern) und überall, wo eine ID anklickbar ist. Benutzer ohne Admin-Rolle und gesperrte
Konten bekommen keins. Die Liste liefert `GET /api/station-roles` (nur DMR-ID und Abzeichen, keine Kontonamen).

**Nur für Admins:** IP-Adressen und Ports von Repeatern, Hotspots, Outbound-Links und OpenBridge-Trunks, also Gegenstelle, Port der Gegenstelle und unser lokaler Port. Der Server entfernt sie, bevor Daten an Nicht-Admins gehen; sie werden also nicht nur im Browser ausgeblendet. Nicht-Admins sehen an diesen Stellen **🔒 hidden**.

## 👥 Users

<p align="center"><img src="../images/admin-users.png" alt="Benutzer" width="85%"></p>

- **Anlegen**: Benutzername, Anzeigename, DMR-ID (für den Avatar), Passwort (mindestens 8 Zeichen) und Rolle. Admins kann nur der Superadmin anlegen.
- **Bearbeiten**: Name, DMR-ID, Rolle, neues Passwort, sperren. Wer gesperrt wird oder ein neues Passwort bekommt, wird sofort abgemeldet.
- **Löschen**: Zur Sicherheit braucht es zwei Klicks.

## Aufbau

<p align="center"><img src="../images/admin-keepalive.png" alt="Adminbereich mit Baum-Menü" width="95%"></p>

Seit **1.14.1** ist der Adminbereich kein schwebendes Fenster mehr, sondern – wie in N8 Crosslink und allen N8-Systemen – eine **Seite unter der Kopfzeile über die ganze Browser-Breite**; **⚙️ Admin** in der Menüleiste ist dabei hervorgehoben, ein Klick auf einen anderen Menüpunkt (oder Esc) verlässt ihn. Seit **1.13.0** steht links ein **Baum-Menü** – dasselbe wie im ADN-FRN-Server, N8 Hotspot
und N8 Crosslink, mit denselben Gruppen in derselben Reihenfolge:

| Gruppe | Einträge |
|---|---|
| 📡 **Betrieb** | ⚙️ Einstellungen (Zweige: Abschnitte des Dashboards) · 🛰️ DMR-Server (Zweige: Abschnitte für HBlink4) · ↔️ OpenBridge · 📡 APRS (Zweige: Übersicht, Server, Uplink & Downlink, DAPRS, DMR → APRS, Karte, Domains) · 📥 Import |
| 👥 **Benutzer & Zugang** | 👥 Benutzer · 🔑 Sitzungen · 📜 Protokoll |
| 🎨 **Darstellung** | 🎨 Aussehen · 🔗 Links |
| 🌐 **Netz, Ports & Domains** | 🔌 Ports · 🔒 Domains & HTTPS |
| 🖥️ **System** | 🖥️ Server · ⬆️ Update · 🧩 Dienste · 🔐 Berechtigungen & sudo · 💓 Keep-Alive · 💥 Abstürze · 💾 Backup |

Alle Gruppen sind **anfangs zugeklappt** – offen ist nur die Gruppe der gerade gewählten Seite; ein Klick auf eine Gruppe klappt sie auf (gemerkt bis zum Schließen des Browser-Tabs). Am Smartphone steht das Menü über dem Inhalt als aufklappbare
Leiste „☰ *aktueller Bereich*“. Kacheln einer Reihe sind gleich hoch.

## 💾 Backup

Der Superadmin kann die vollständige HBlink4-Installation sichern, herunterladen und auf einer
vorbereiteten anderen Installation wiederherstellen. Archivvorschau, Passwortbestätigung und
ein automatisches Backup vor dem Überschreiben schützen den Zielzustand. Für die Wiederherstellung
wird einmalig `sudo ./scripts/install_backup_helper.sh` auf dem Zielserver ausgeführt.
Siehe [Backup und Klonen](backup.md) für Inhalt, Voraussetzungen und Wiederherstellung.

**AutoBackup** im selben Menü ergänzt verschlüsselte tägliche/wöchentliche Sicherungen
nach SFTP oder Google Drive, Schlüsselexport, Zieltest und Aufbewahrung.
Einrichtung: [Automatische Backups](autobackup.md).

Schritt-für-Schritt-Anleitungen für die häufigsten Aufgaben stehen in [🧭 Anleitungen](anleitungen.md).

Für alle Bereiche gilt:
- **Schalter** für Ja/Nein, **Auswahllisten** statt Texteingaben, wo es feste Möglichkeiten gibt.
- **Nur was gerade zählt, ist sichtbar:** Ist ein Schalter aus, verschwinden die Felder, die davon abhängen. Ohne Ankündigung kein Textfeld für die Ankündigung, ohne HTTPS keine Domain.
- **Seltene Einstellungen** stehen unter **▸ Advanced options**.
- **unsaved** zeigt ungespeicherte Änderungen an; gespeichert wird mit **💾 Save**.

## ⚙️ Settings

<p align="center"><img src="../images/admin-settings-dashboard.png" alt="Einstellungen im Baum-Menü" width="90%"></p>

Seit **1.13.2** hängen die Abschnitte als Zweige im Baum-Menü: unter **⚙️ Einstellungen** die des Dashboards, unter **🛰️ DMR-Server** die für HBlink4 (die frühere Seitenleiste mit „Dashboard · DMR server“ ist entfallen, der Abschnitt hat die volle Breite). Am Smartphone klappt der Baum über dem Inhalt auf. **↺ Defaults from file** holt einen Abschnitt wieder aus der Config-Datei.

### 📊 Dashboard

| Abschnitt | Einstellungen | Wirkt |
|---|---|---|
| 📢 Announcement | Hinweis-Banner an/aus und Text | sofort |
| 🔐 Dashboard access | öffentlich ja/nein, Sitzungsdauer, „angemeldet bleiben“ | sofort |
| 🛡️ FreeRadioID data | Avatare, Profilabfrage, FreeRadioID-ID-Liste | sofort |
| 📘 Callsign database | Quelle (**FreeRadioID.net**, Vorgabe, oder nur radioid.net), Länder, Uhrzeit des Updates, **⟳ Refresh now** | sofort; bei neuer Quelle oder neuen Ländern wird die Liste gleich neu geladen |
| 📈 Talkgroups & statistics | Statistik an/aus, ohne Login sichtbar, Speicherdauer (Vorgabe 30 Tage), **Talkgroup-Liste der N8schicht** an/aus, **eigene Namen** (`26500 = N8schicht Ortsrunde`, eine pro Zeile); die URL der Liste unter *Advanced* | sofort |
| 🛠️ Configuration tab | Tab an/aus, Server-Adresse für Hotspots (leer = Untertitel), Standard-Passwort zeigen ja/nein, **Hinweis für Nutzer** | sofort |
| ⬆️ Updates | Update-Hinweis an/aus, GitHub-Repository, wer **Update now** drücken darf; Branch und Prüfabstand (Standard 1 Stunde) unter *Advanced* | sofort |

<p align="center">
  <img src="../images/admin-settings-tgstats.png" alt="Abschnitt Talkgroups &amp; statistics" width="49%">
</p>

Die **Talkgroup-Namen** gelten für die Statistik, den Tab *Configuration* und den OpenBridge-Editor. Ältere Gespräche als die eingestellte Speicherdauer löscht das Dashboard jede Nacht. Ist die Statistik aus, wird nichts mehr gespeichert und der Tab **📈 Statistics** verschwindet.

<p align="center"><img src="../images/admin-settings-connect.png" alt="Abschnitt Configuration tab" width="72%"></p>

### 📰 Live-Daten für die Portal-Seite des ADN FRN Servers

Ab **1.19.0** kann die Portal-Seite eines [adn-frn-server](https://github.com/dhartmann1979/adn-frn-server/blob/main/docs/de/portal.md#-widgets-am-rand-live-daten-der-anderen-n8-systeme) die Live-Daten dieses Servers als **Widget am Rand** zeigen:
Status, Repeater & Hotspots, wer gerade spricht (TG, Zeitschlitz, Repeater), Durchgänge und Sprechzeit heute und zuletzt gehört.

1. Im adn-frn-server: *📰 Portal → 🧩 Widgets → ＋ HBlink4 DMR*, Adresse dieses Dashboards eintragen, **🎲 Neuer Schlüssel**, kopieren.
2. Hier: *Einstellungen → 🔐 Zugang zum Dashboard* → **Live-Daten für die Portal-Seite** an, **Sync-Schlüssel für die Portal-Seite**
   einfügen, speichern.
3. Im Portal speichern – es ruft sofort ab und meldet „✅ Live-Daten empfangen“.

- Der Abruf (`POST /api/n8/feed`) ist **mit dem Sync-Schlüssel verschlüsselt** (scrypt, SHAKE-256, HMAC-SHA-256; jede Anfrage nur einmal und
  höchstens 5 Minuten gültig) und braucht keine Anmeldung – auch wenn das Dashboard privat ist. Ohne den Schlüssel bekommt niemand etwas.
- Geschickt wird nur, was die öffentliche Seite zeigt – **keine IP-Adressen, keine Ports, keine Konten**.
- Aus = Schalter aus (Standard). Die Datei `dashboard/n8feed.py` ist in allen N8-Systemen gleich.

#### ⚡ Live per Push – das Widget im Portal ohne Verzögerung (seit 1.23.0)

Bisher hat das Portal alle 30 Sekunden gefragt. Jetzt **meldet sich HBlink4-FreeRadioID selbst**, sobald sich etwas ändert (jemand spricht, hört auf,
ein Netz fällt aus):

- Das Portal schickt bei jeder Feed-Anfrage sein **Push-Ziel** mit (`…/api/n8/feed/push`, Widget-Nummer, Takt). HBlink4-FreeRadioID prüft jede
  Sekunde die Zusammenfassung und schickt sie **nur bei einer echten Änderung** (höchstens 1× je Sekunde), sonst alle **5 Minuten ein
  Lebenszeichen**. Das Portal fragt dann nur noch **alle 15 Minuten** – unterm Strich deutlich weniger Verkehr und trotzdem live.
- Verschlüsselt wie der Abruf (**N8PF1** mit dem Sync-Schlüssel, jede Nachricht nur einmal, höchstens 5 min alt).
- Nichts einzustellen: Der Push startet, sobald ein Portal (adn-frn-server ab 2.66.0) fragt, und endet 30 Minuten nach der letzten
  Anfrage. Ist das Portal nicht erreichbar, wartet HBlink4-FreeRadioID länger (5 s bis 5 min); ältere Portale fragen einfach wie bisher.
- Die Zahlen von heute kommen höchstens alle 10 Sekunden aus der Datenbank – der Push belastet HBlink4-FreeRadioID kaum.

#### 🔗 Die anderen N8-Systeme in der Link-Liste (seit 1.20.0)

Wie Master und Backup beim FRN-Server stehen die verbundenen Systeme **über Kreuz oben in der Link-Liste** – mit dem Logo aus dem
N8schicht-Logo-Set –, so dass man schnell hin und her schaltet: das **Portal** (adn-frn-server, bei Master & Backup beide) und alle
anderen Systeme mit Widget auf diesem Portal (N8 Crosslink, N8 Hotspot …).

- Nichts einzustellen: Das Portal schickt die Liste bei jedem Abruf mit (verschlüsselt, nur mit gültigem Sync-Schlüssel), das Dashboard
  hält sie in `data/n8net.json`. Ruft das Portal 24 Stunden nicht mehr ab, verschwinden die Einträge wieder.
- Systeme, die nur im lokalen Netz erreichbar sind (N8 Hotspot, N8 Gateway), sehen nur Besucher aus dem LAN.
- Eigene Links (*Darstellung → 🔗 Links*) stehen darunter; doppelte Adressen erscheinen nur einmal.
- Die Logos liegen unter `dashboard/static/n8logos/` (gleiches Set in allen N8schicht-Projekten).

<p align="center"><img src="../images/links-n8-netz.png" alt="Link-Liste mit den N8-Systemen" width="60%"></p>

### 🛰️ DMR-Server (HBlink4)

<p align="center"><img src="../images/admin-settings-dmr.png" alt="🛰️ DMR-Server im Baum-Menü" width="90%"></p>

| Abschnitt | Einstellungen | Wirkt |
|---|---|---|
| 🛰️ DMR server | DMR-Port, Hang-Time; verpasste Pings, Timeouts und Reconnect-Logging unter *Advanced* | sofort; der **Port** erst nach Neustart des DMR-Servers |
| 🔑 Repeater & hotspot access | Standard-Passwort, Talkgroups TS1/TS2 (`all` = alle, `none` = keine), ob die Talkgroup-Liste des Geräts (RPTO) gilt, Einzelrufe | sofort für neue Anmeldungen; Talkgroups auch für verbundene Stationen ohne eigene Liste |
| 🛡️ FreeRadioID login | Secure Login an/aus, Gast-Talkgroups; API-Timeout unter *Advanced* | sofort |
| 📲 Device detection | Listen, an denen Repeater, Hotspots, **Apps** und Netzwerke erkannt werden (Paketname enthält …, kommagetrennt, Groß/klein egal); Software-Listen unter *Advanced* | sofort, auch für bereits verbundene Stationen |
| 🧩 Patterns, blacklist & links | eigene Regeln pro ID/Rufzeichen, Blacklist, Verbindungen zu anderen Servern, jeweils als JSON | Patterns und Blacklist sofort, Verbindungen nach Neustart |

<p align="center"><img src="../images/admin-device-detection.png" alt="Geräteerkennung" width="72%"></p>

**Geräteerkennung:** Taucht im Dashboard eine Station unter **❔ Unknown device type** auf, steht auf ihrer Karte der gemeldete Paketname (z. B. `📦 OpenGD77-Net`). Trag einen eindeutigen Teil davon (z. B. `opengd77`) in die passende Liste ein und speichere – die Station wandert sofort in den richtigen Bereich. Reihenfolge der Prüfung: Netzwerk → App → Hotspot → Repeater.

OpenBridge-Trunks haben einen eigenen Bereich: [↔️ OpenBridge](#️-openbridge).

**So kommen die Änderungen beim DMR-Server an:** Beim Speichern schickt das Dashboard dem DMR-Server über ihre gemeinsame Verbindung den Befehl *Einstellungen übernehmen*. HBlink4 liest die Datenbank neu und meldet im Log `⚙️ Settings from the admin area applied`.
- **Neustart nötig:** Bei Port, Links oder Trunks erscheint ein Hinweis mit dem Knopf **Restart DMR server**.
- **DMR-Server nicht verbunden:** Läuft er gerade nicht, übernimmt er die Werte beim nächsten Start.

**Patterns und Trunks werden vor dem Speichern geprüft:** HBlink4 muss sie verstehen, sonst werden sie abgelehnt und die alten Werte bleiben. Beispiele stehen in [Konfiguration → Patterns](konfiguration.md#patterns-eigene-regeln-pro-repeater).

## 🎨 Appearance

<p align="center"><img src="../images/admin-appearance.png" alt="Bereich Appearance" width="72%">
&nbsp;
<img src="../images/admin-appearance-mobile.png" alt="Appearance am Smartphone" width="22%"></p>

Rechts zeigt eine **Vorschau** Browser-Tab und Kopfzeile. Gleichzeitig ändert sich das ganze Dashboard sofort mit. Was du nicht speicherst, verschwindet beim Verlassen des Adminbereichs wieder.

| Bereich | Einstellungen |
|---|---|
| 🏷️ **Titles** | **Title** (groß neben dem Logo), **Subtitle** (Zeile darunter), **Description** (im Tab *Configuration*), **Browser tab title** (leer = Title) |
| 🎨 **Colours** | **Farbprofil** per Klick: 🌙 N8 Night (Vorgabe), 🌊 Ocean, 🌌 Aurora, 🔥 Ember, 🔮 Violet, ⚫ Graphite und ☀️ **Daylight** (hell). Danach **jede Farbe einzeln**: *Accent* (Knöpfe, Zahlen, aktive Tabs), *Accent 2* (Verlauf von Knöpfen und Titel), *Background*, die drei Leuchtfarben *Glow top left / top right / bottom*, *Text* und *Card tint*. „from profile“ = Farbe kommt aus dem Profil, **↺** setzt sie zurück. Regler: **Background glow** (0 = flach), **Card brightness**, **Roundness** (Ecken, 0–28 px) und **Glass blur** (aus = schneller auf alten Handys). Unter den Reglern prüft eine **Lesbarkeitsanzeige** den Kontrast von Text zu Hintergrund und warnt unter 4,5 : 1. |
| 🖼️ **Logo & browser icon** | **⬆️ Upload image**: PNG, JPEG, WebP, GIF oder SVG, höchstens 1 MB; das Favicon auch als ICO. Alternativ die Adresse eines Bildes. **↺ N8 logo** stellt das Standard-Logo wieder her – seit 1.21 das **HBlink4-Icon aus dem N8schicht-Logo-Set**. Dazu **Logo size** (24–96 px) und **Logo corners** (0 = wie gezeichnet, 50 = rund). |

<p align="center">
  <img src="../images/admin-appearance-logo.png" alt="Logo hochladen" width="60%">
</p>

<p align="center"><img src="../images/admin-appearance-ember.png" alt="Farbprofil Ember als Vorschau" width="80%"></p>

**☀️ Daylight** ist das helle Profil für Tageslicht und helle Räume. Alle Bereiche – Live, Statistik, OpenBridge, Talkgroups,
Dialoge und der Adminbereich – haben dafür eine eigene helle Darstellung (`dashboard/static/n8-light.css`):

<p align="center">
  <img src="../images/theme-daylight.png" alt="Dashboard im Profil Daylight" width="68%">
  &nbsp;
  <img src="../images/admin-appearance-daylight.png" alt="Appearance im Profil Daylight" width="28%">
</p>

**Dieselbe Farb-Engine in allen N8-Oberflächen.** Das *N8 Theme* (`n8-theme.js`, `n8theme.py`) steckt genauso in der
[FRN-Weboberfläche](https://github.com/dhartmann1979/adn-frn-server) (Admin → Theme) und im
[N8-Hotspot](https://github.com/dhartmann1979/N8-HotSpot) (Admin → Appearance). Ein Farbschema lässt sich dort als JSON
kopieren und hier wieder einsetzen – oder umgekehrt –, dann sehen alle drei gleich aus.

### 🔤 Schrift (N8 Theme 2.1)

Unter *Darstellung → 🎨 Aussehen* gibt es jetzt eine **Schriftauswahl mit Vorschau** – jede Karte zeigt Rufzeichen, TG, Frequenz,
Umlaute und Ziffern in ihrer Schrift; ein Klick wirkt sofort auf der ganzen Seite, gespeichert wird mit dem Aussehen.

| Schrift | Charakter |
|---|---|
| **IBM Plex Sans** (Standard) | technisch, sehr gut lesbar |
| Inter | neutral, am Bildschirm sehr gut lesbar |
| Barlow | wie DIN-Beschilderung, kompakt |
| Exo 2 | technisch mit futuristischem Einschlag |
| Rajdhani | schmal, wie ein Funkgeräte-Display |
| System | Schrift des Geräts (kein Download) |

Zahlen, Anzeigen und Code stehen immer in **JetBrains Mono** (CSS-Variable `--n8-mono`). Alle Schriften liegen im Projekt
(`fonts/` neben `n8-theme.js`, SIL Open Font License 1.1) – es gibt keine Anfrage an Google Fonts oder andere fremde Server.
Gleich in allen N8-Systemen.


**Site-Icons aus dem Logo-Set (seit 1.21).** Ohne eigenes Bild kommen Logo, Favicon und App-Icons aus dem N8schicht-Logo-Set:
`/favicon.ico` (16/32/48) und die Favicons 16/32 aus dem **Mini-Badge** (im Browser-Tab lesbar), Apple-Touch 180, App-Icons 192/512
und `site.webmanifest` aus dem vollen Icon – unter `dashboard/static/n8logos/icons/hblink4/`, für die APRS-Karte unter `…/icons/aprs/`.

<p align="center"><img src="../images/n8-app-icons.png" alt="Site-Icons aus dem N8schicht-Logo-Set" width="90%"></p>

**↺ N8 standard** stellt Farben und Logo-Größe auf das N8-Design zurück. Hochgeladene Bilder liegen in der Datenbank und sind unter `/branding/logo` und `/branding/favicon` erreichbar. SVG-Dateien mit Skripten oder externen Links werden abgelehnt.

## 🧩 Live-Ansicht (seit 1.28.0)

Unter **🎨 Darstellung → 🧩 Live-Ansicht** stellst du ein, welche Blöcke die [Live-Ansicht](dashboard.md#-live-ansicht--wie-der-n8-hotspot-seit-1280)
zeigt und wo sie stehen – genauso wie das Layout im **N8 Client**.

<p align="center"><img src="../images/admin-liveview.png" alt="Editor der Live-Ansicht" width="95%"></p>

**1. Gerät wählen.** Oben die Reiter **🖥️ Desktop**, **📱 Tablet**, **📱 Handy hochkant** und **📱 Handy quer**. Jede
Geräteklasse hat ihre eigene Anordnung; ein Punkt am Reiter zeigt, dass sie vom Standard abweicht.

**2. Vorlage nehmen.** **Vorlagen** zeigt fertige Anordnungen als Miniatur – am Desktop *Hotspot*, *Leitstelle*, *Cockpit*,
*Systeme* und *Klassisch*, am Handy hochkant z. B. *Verbunden* (Funkgerät + verbundene Stationen). Seit 1.30.0 kommen die **Ereignisse** in keiner Vorlage mehr vor; an ihrer Stelle steht der Block **📡 Verbunden**. Wer sie trotzdem möchte, holt sie mit **Block hinzufügen** zurück.

<p align="center"><img src="../images/admin-liveview-vorlagen.png" alt="Vorlagen" width="80%"></p>

**3. Blöcke anordnen.** Im Raster (12 × 24, wie das echte Fenster):

| Aktion | So geht's |
|---|---|
| **Verschieben** | Block anfassen und ziehen; er rastet ein, ein Rahmen zeigt die neue Stelle (rot = geht nicht, weil belegt). |
| **Tauschen** | Block auf einen anderen ziehen – beide tauschen die Plätze. |
| **Größe ändern** | Griff in der unteren rechten Ecke ziehen. Jeder Block hat eine Mindestgröße (das Funkgerät z. B. 4 × 8). |
| **Block-Menü** | Klick auf einen Block: **Tauschen gegen …** (Plätze tauschen), **Nimmt den Platz ein** (ersetzt einen anderen Block) oder **Block entfernen**. |
| **Hinzufügen** | **Block hinzufügen** listet alle Blöcke, die noch fehlen; der neue kommt auf den ersten freien Platz, der groß genug ist. |
| **Standard** | **Standard** setzt die gewählte Geräteklasse auf die Vorlage *Hotspot* zurück. |

<p align="center">
  <img src="../images/admin-liveview-ziehen.png" alt="Block ziehen" width="49%">
  <img src="../images/admin-liveview-block.png" alt="Block-Menü" width="49%">
</p>

**4. Funkgerät & Anzeige.** Darunter wählst du das **Design** des Funkgeräts (sieben Gehäuse wie im N8-HotSpot), die **Anzeige**
(Wasserfall, Aktivität, Talkgroups heute, Letzte Durchgänge), ob **Besucher dürfen Design und Anzeige ändern** (Standard: an)
und welche Teile das Funkgerät zeigt: **LEDs**, Zeile **Zuletzt**, **Infozeile** und Statistik-Leiste **Heute**.

<p align="center">
  <img src="../images/admin-liveview-design.png" alt="Design und Anzeige" width="72%">
  &nbsp;
  <img src="../images/admin-liveview-handy.png" alt="Editor für Smartphone hochkant" width="22%">
</p>

**5. Speichern.** **Live-Ansicht speichern** übernimmt alles sofort für alle Besucher; **Änderungen verwerfen** holt den gespeicherten Stand zurück.
Gespeichert werden nur Geräteklassen, die vom Standard abweichen. Überlappende Blöcke oder Blöcke außerhalb des Rasters lehnt der
Server ab.

Die Einstellungen liegen wie alle anderen in SQLite (`live.layout`, `live.skin`, `live.viz`, `live.visitor_choice`,
`live.radio.*`) und kommen mit ins [💾 Backup](#-backup).

## 🔗 Links

<p align="center"><img src="../images/admin-links.png" alt="Link-Menü bearbeiten" width="72%"></p>

Eigene Links für alle Besucher, auch ohne Login: Webseite, Chat-Gruppe, Wiki, Kontakt.

- **Show the link menu** schaltet das Menü ein.
- **Menu button text**: Beschriftung des Knopfs, Vorgabe „🔗 Links“.
- **Display**: *Button with drop-down menu* (ein Knopf oben rechts mit aufklappender Liste) oder *Row of buttons under the header* (alle Links nebeneinander unter der Kopfzeile).
- **Links**: Emoji, Name, Adresse, ob der Link in einem neuen Tab öffnet und ob das **Site-Icon** der Seite gezeigt wird. Mit **↑ ↓** sortieren, **🗑** löschen, **➕ Add link** oder die Schnellstart-Knöpfe (Website, Chat, E-Mail, Setup-Tab) zum Anlegen. Erlaubt sind `https://…`, `mailto:…`, Pfade wie `/static/…` und Tabs wie `#config`.
- Unter *Advanced* bleibt der frühere einzelne **Network-Info-Knopf**.

<p align="center"><img src="../images/links-menu.png" alt="Link-Menü mit Site-Icons" width="55%"></p>

**🌐 Site-Icons.** Für Web-Links (`https://`, `http://`) holt das Dashboard das Favicon der verlinkten Seite – aus
`<link rel="icon">` der Startseite oder `/favicon.ico` – und legt es in seiner SQLite-Datenbank ab (Tabelle `link_icons`,
30 Tage gültig; fehlt eins, wird es nach einer Stunde neu versucht). Abgerufen wird beim Start, nach jedem Speichern der Links und täglich um Mitternacht. **Refresh site icons now** lädt alle Icons sofort erneut und zeigt, wie viele Treffer es gab.
Der Browser holt das Bild dann vom Dashboard (`/api/link-icon/…`), nicht von der fremden Seite – Besucher hinterlassen dort also
keine Spuren. Gibt es kein Icon oder ist die Seite nicht erreichbar, steht das Emoji da. Für `mailto:`, `/pfad` und `#tab` ist der
Schalter grau.

Sicherheit: Nur öffentliche Adressen werden abgefragt (keine privaten oder lokalen IPs, auch nicht über Weiterleitungen),
höchstens 256 KB, nur echte Bilddateien (PNG, ICO, GIF, JPEG, WebP, SVG); SVG mit Skripten oder externen Verweisen wird verworfen.
Ausgeliefert wird mit strenger Content-Security-Policy und nur für Links, die wirklich eingetragen sind.

## ⚖️ Impressum & Datenschutz

Name, Anschrift und Kontakt des Betreibers sowie die Datenschutzerklärung (Vorlage oder eigener Text) – öffentlich unter `/impressum` und `/datenschutz`, in jeder Fußzeile verlinkt. Einzelheiten: [Impressum & Datenschutz](impressum-datenschutz.md).

## ↔️ OpenBridge

<p align="center"><img src="../images/admin-openbridge.png" alt="OpenBridge-Editor" width="72%">
&nbsp;
<img src="../images/admin-openbridge-mobile.png" alt="OpenBridge-Editor am Smartphone" width="22%"></p>

Trunks zu anderen Netzen richtest du hier in einem Formular ein, ohne JSON. Links stehen die Trunks (grün = aktiv), rechts der gewählte Trunk in fünf Schritten:

| Schritt | Inhalt |
|---|---|
| ① **Basics** | aktiv an/aus, Name, Beschreibung |
| ② **Protocol** | Auswahl **🟢 FreeDMR v5** (FDMR+, FDMR-Secure-Server; Vorgabe) oder **⚪ Classic OpenBridge** (Brandmeister, HBlink3). Bei FreeDMR erscheinen die Schalter *Keep-alives* und *Accept changing address*, bei Classic der Schalter *Send the real repeater ID*. |
| ③ **Connection** | Adresse und Port der Gegenstelle, unser Port, Netzwerk-ID, Passwort (bei FreeDMR mit Warnung ab 21 Zeichen); Bind-Adresse und Source-Server-ID unter *Advanced* |
| ④ **Talkgroups** | **🌐 All talkgroups – no filter** mit Wahl des Zeitschlitzes, oder **☑️ Only selected talkgroups** mit der Liste aller bekannten Talkgroups |
| ⑤ **For the far end** | fertiger Abschnitt für die `hblink.cfg` der Gegenstelle; Ports über Kreuz, Protokoll und TG-Liste passend. **Editierbar** vor dem Kopieren |

<p align="center"><img src="../images/admin-openbridge-protocol.png" alt="Protokoll klassisch: andere Optionen" width="72%"></p>

**Talkgroups auswählen:** Suche nach Nummer oder Name, Filter *All / Selected / Not selected*, Häkchen pro Talkgroup und der Zeitschlitz daneben. **Select all shown** übernimmt alle gerade angezeigten, z. B. alle Treffer für „deutsch“. Talkgroups, die nicht in der Liste stehen, fügst du mit **➕** hinzu. Ausgewählte stehen oben.

<p align="center"><img src="../images/admin-openbridge-tg.png" alt="Talkgroups auswählen" width="80%"></p>

**Ohne Filter** laufen alle Talkgroups über den Trunk, außer den lokalen: 1–79, 4000, 5000 und 9990–9999. Das dürfen beliebig viele Trunks, und dieselbe Talkgroup darf auch in den Listen mehrerer Trunks stehen.

#### Wohin ein Gespräch geht

<p align="center"><img src="../images/admin-openbridge-flow.png" alt="Weiterleiten zwischen Trunks" width="34%"></p>

Jeder Trunk, dessen Filter eine Talkgroup durchlässt, bekommt das Gespräch, **alle gleichzeitig**. Kein Trunk „besitzt“ eine Talkgroup.

| Gespräch kommt von | geht an |
|---|---|
| 📶 einer Station hier (Repeater, Hotspot, App) | die Stationen hier **und alle Trunks**, deren Filter die Talkgroup durchlässt |
| ↔️ einem Trunk | die Stationen hier; mit **🔀 Pass calls between trunks** zusätzlich alle **anderen** Trunks mit dieser Talkgroup. Zurück über den Trunk, von dem es kam, geht es nie |

**🔀 Pass calls between trunks** steht links unter den Trunks, sobald es mehr als einen gibt. Der Schalter ist ab Werk an und wirkt nach dem Speichern sofort, ohne Neustart. Ist er aus, verbindet der Server die Netze nicht untereinander; jedes Netz hört dann nur die Stationen hier. Darunter zeigt **Where a call goes**, was gerade gilt.

Damit beim Weiterleiten keine Schleifen entstehen, sind drei Sicherungen eingebaut:
- **Nie zurück:** Ein Gespräch geht nie über den Trunk zurück, von dem es kam.
- **Echo-Schutz:** Kommt ein Gespräch, das wir schon hinausgeschickt haben, über einen anderen Trunk wieder herein (weil die Netze untereinander verbunden sind), wird es verworfen. Im Log steht dann `own stream … came back`.
- **Hop-Zähler (FreeDMR v5):** Beim Weiterleiten zählt HBlink4 einen Hop mehr und behält den Server, auf dem das Gespräch begann. So erkennen auch die FreeDMR-Server Schleifen; nach 10 Hops ist Schluss.
- **Doppelte Gespräche:** Kommt dasselbe Gespräch über zwei Trunks, spielt der Server das erste. Das zweite findet den Zeitschlitz belegt.

Bei Trunks ohne Filter legt die Talkgroup-Liste nur den Zeitschlitz für einzelne Talkgroups fest.
- Jeder aktive Trunk braucht **seinen eigenen Port** auf unserer Seite (*Our port*); doppelte Ports lehnt das Speichern ab.

<p align="center"><img src="../images/obp-stanza-edit.png" alt="Abschnitt für die Gegenstelle, bearbeitet" width="72%"></p>

**Abschnitt für die Gegenstelle anpassen:** Der Text ist ein normales Eingabefeld. Du kannst Zeilen ändern oder ergänzen (z. B. `TS1_STATIC:` oder eine eigene IP), bevor du ihn verschickst. Sobald du etwas änderst, steht daneben **✏️ edited**; die Formularfelder überschreiben den Text dann nicht mehr. **↺ Reset** holt den erzeugten Text zurück. Gespeichert wird der Text nicht, er ist nur eine Vorlage.
- **⧉ Copy** kopiert in die Zwischenablage, auch ohne HTTPS und auf dem iPhone. Klappt das in einem Browser nicht, zeigt der Knopf *Select and copy by hand*.
- **▣ Select all** markiert den ganzen Text, dann geht Kopieren auch per Hand (lange drücken → Kopieren).

Unter **🧑‍💻 Expert: all trunks as JSON – or paste an hblink.cfg stanza** stehen alle Trunks als JSON. **⤴ Take over into the form** übernimmt den Inhalt ins Formular. Das Feld versteht zwei Formate:

- **JSON:** die Liste aller Trunks, wie sie dort steht (oder ein einzelner Trunk).
- **Abschnitte aus einer `hblink.cfg`** von FreeDMR oder HBlink3, z. B. das, was dir der Sysop der Gegenstelle schickt. Zeilen mit `#` am Anfang werden übersprungen.

<p align="center">
  <img src="../images/obp-paste-stanza.png" alt="Abschnitt aus hblink.cfg einfügen" width="62%">
  <img src="../images/obp-paste-notes.png" alt="Hinweise nach dem Übernehmen" width="36%">
</p>

So wird ein eingefügter Abschnitt einsortiert:
- **Welcher Trunk:** gleicher Name, sonst gleicher eigener Port, sonst gleiche Network-ID. Dann wird dieser Trunk aktualisiert und behält seinen Namen. Passt nichts, entsteht ein neuer Trunk.
- **Blickrichtung:** Steht bei `TARGET_IP` **unser eigener Server** (Untertitel, Adresse aus dem Configuration-Tab oder die Domain), ist es der Abschnitt der Gegenstelle. Dann werden `PORT` und `TARGET_PORT` vertauscht, und die Adresse der Gegenstelle bleibt wie bisher. Bei einem neuen Trunk musst du sie unter ③ eintragen.
- **Übernommen werden:** Network-ID, Passwort, Ports, `TGID_ACL` (`PERMIT:ALL` = alle Talkgroups, `PERMIT:Liste` = diese Talkgroups), `ENHANCED_OBP`, `PROTO_VER`, `RELAX_CHECKS`. `DENY`-Listen kennt HBlink4 nicht; der Trunk führt dann alle Talkgroups außer den lokalen.

Unter dem Feld steht danach, welcher Trunk geändert oder angelegt wurde, und was du noch prüfen solltest. Erst **💾 Save trunks** speichert. **💾 Save trunks** prüft alles mit HBlink4 und speichert. Trunks ändern sich nach einem Neustart des DMR-Servers.

## 📡 APRS

<p align="center"><img src="../images/admin-aprs.png" alt="APRS-Übersicht" width="85%"></p>

APRS-Server, **Uplink & Downlink** (APRS-IS, CB-APRS oder eigene Server), **DAPRS** (GPS-Positionen von DMR-Funkgeräten werden APRS-Positionen), die Karte und bis zu drei eigene Domains mit Let's Encrypt – alles in einem Bereich mit Seitennavigation: **📊 Overview · 📡 Server · 🌍 Uplink & downlink · 🛰️ DAPRS decoding · 📍 DMR → APRS · 🗺️ Map · 🌐 Domains**. APRS ist nach der Installation **aus**.

Die Übersicht beginnt mit fünf Kennzahlen (Stationen, DMR-Positionen, Clients, Pakete rein, gesendet) und ordnet darunter alles in Karten: Server, jede Verbindung ins APRS-Netz mit Zustand und Zählern, Stationen nach Herkunft, DAPRS, Domains mit Zertifikatsstatus, Passcode-Rechner sowie verbundene APRS-Clients (mit **Disconnect**) und letzte Probleme. Änderungen wirken sofort; nur neue Domains brauchen einen Neustart des Dashboards.

➡️ Alles dazu: **[📡 APRS, DAPRS und Karte](aprs.md)**

## 📥 Import

<p align="center"><img src="../images/admin-import.png" alt="Import" width="72%">
&nbsp;
<img src="../images/admin-import-mobile.png" alt="Import am Smartphone" width="22%"></p>

Der **Konfigurations-Konverter** übernimmt die Einstellungen eines anderen DMR-Servers:

| Server software | Datei |
|---|---|
| HBlink3 | `hblink.cfg` (+ optional `rules.py` mit den Konferenz-Brücken) |
| FreeDMR / FDMR+ / FDMR-Secure-Server | `hblink.cfg`, `freedmr.cfg` |
| ADN DMR Peer Server | `adn-server.yaml` |
| HBlink4 | `config/config.json` |

**Auto-detect** erkennt das Format selbst. Datei wählen, auf das Feld ziehen oder einfügen, dann **🔍 Analyse**. **🧪 Load an HBlink3 example** lädt die Beispieldatei aus [lz5pn/HBlink3](https://github.com/lz5pn/HBlink3) zum Ausprobieren.

<p align="center"><img src="../images/admin-import-result.png" alt="Ergebnis" width="80%"></p>

Das Ergebnis ist nach Bereichen sortiert (DMR server, Access, Patterns, OpenBridge, Links, Blacklist). Seit 1.32.0 werden
Bridges/Peers mit festen IDs (`REG_ACL: PERMIT:…`) zu **Patterns** mit eigenem Passwort und FreeRadioID aus, damit sie nicht als
Gast enden. Beim Einrichten mit `setup.sh` passiert dieselbe Übernahme automatisch ([Installation](installation.md#vorhandene-hblink3--freedmr--oder-adn-installation-übernehmen-seit-1320)).

<p align="center"><img src="../images/admin-import-patterns.png" alt="Import – Bridge als Pattern mit eigenem Passwort" width="80%"></p> Jede Zeile zeigt:
- **alt → neu** und woher der Wert stammt, z. B. `[MASTER-1] → PORT: 54000`
- **⚠️ Hinweise** in Gelb, z. B. wenn sich der Hotspot-Port ändert
- **already set**, wenn der Wert schon stimmt (abgewählt)
- bei Trunks und Links **new** oder **replaces existing** (gleicher Name)

**Not taken over** listet die Abschnitte, die HBlink4 nicht braucht, jeweils mit Grund. **③ Apply selected** übernimmt die angehakten Zeilen; HBlink4 prüft sie wie beim normalen Speichern. Die Datei wird nur gelesen, nie ausgeführt.

Die genaue Umsetzung steht in [Anleitungen → Umziehen](anleitungen.md#2-von-hblink3-freedmr-oder-adn-umziehen).

## 🌐 Netz, Ports & Domains

Seit **1.15.0** steht alles zu Netz, HTTPS und Domains **nur noch hier** – wie in N8 Crosslink und allen N8-Systemen (vorher unter
*Einstellungen → HTTPS & web* und *System → Server & HTTPS*).

<img src="../images/admin-ports.png" alt="Ports" width="49%"> <img src="../images/admin-domains.png" alt="Domains & HTTPS" width="49%">

- **🔌 Ports**: alle Ports an einer Stelle – Web-Port, HTTP-/HTTPS-Port, DMR-Port (UDP), APRS-Server und -Uplink – jeweils mit
  *eingehend* (in Firewall/Router freigeben) oder *ausgehend*. **💾 Ports speichern** übernimmt alles; was einen Neustart braucht,
  steht danach unten, **♻️ Dashboard neu starten** erledigt ihn.
- **🔒 Domains & HTTPS**: Domain des Dashboards eintragen → das Dashboard startet neu und holt das Zertifikat von Let's Encrypt selbst
  (certbot im Webroot-Verfahren, ohne nginx). Tabelle mit DNS, Zertifikat (gültig/Test/abgelaufen, bis wann), **🔄 Erneuern**,
  **Entfernen** und dem Schalter *HTTPS mit Let's Encrypt*. Die APRS-Kartendomains stehen mit in der Liste (sie kommen ins selbe
  Zertifikat); Titel und Logo dazu weiter unter *Betrieb → APRS → Domains*.

- **🔐 Verschlüsselung** (seit 1.24.0): welche Verbindungen dieses Servers verschlüsselt sind – auf einen Blick, mit Ampel
  (🟢 verschlüsselt · 🟡 Hinweis · 🔴 wird abgelehnt · ⚪ aus · ℹ️ Funkprotokoll ohne Verschlüsselung). Gruppen: *Verbindungen zu anderen
  N8-Systemen* (Portal-Feed Abruf und Push, Impressum & Datenschutz, News-Ticker, Links des N8-Netzes), *Partner & Downloads*
  (FreeRadioID-Login, ID-Liste, Update-Prüfung), *Auf diesem Server & im Browser* (DMR-Server ↔ Dashboard, HTTPS des Dashboards und der
  APRS-Karte) und *Funkprotokolle* (HomeBrew, OpenBridge, APRS-IS). Oben der Schalter **Nur verschlüsselte N8-Verbindungen** (Standard an).
  Details in [Sicherheit → Verschlüsselte Verbindungen](sicherheit.md#-verschlüsselte-verbindungen-zwischen-den-n8-systemen).

<p align="center"><img src="../images/admin-crypto.png" alt="🔐 Verschlüsselung" width="80%"></p>

## 🔑 Sitzungen, 📜 Protokoll, 🖥️ Server

<p align="center">
  <img src="../images/admin-sessions.png" alt="Sitzungen" width="49%">
  <img src="../images/admin-system.png" alt="Server" width="49%">
</p>

- **Sitzungen**: alle Anmeldungen mit IP, Browser und Ablauf; jede lässt sich beenden.
- **Protokoll**: Anmeldungen, Fehlversuche, Benutzer- und Einstellungsänderungen, Neustarts, jeweils mit Zeit, Person und IP.
- **Server**: HTTPS-Stand mit Verweis auf *🔒 Domains & HTTPS*, Zugriff, Verbindung zum DMR-Server, FreeRadioID-IDs und gespeicherte
  Avatare. Dazu die Knöpfe **Dashboard neu starten** und **DMR-Server neu starten**; sie erscheinen nur, wenn beides als systemd-Dienst läuft.

## ⬆️ Update · 🧩 Dienste · 🔐 Berechtigungen & sudo · 💓 Keep-Alive

<p align="center"><img src="../images/admin-system-update.png" alt="System → Update" width="95%"></p>

Diese vier Einträge unter **System** sind gemeinsame Ansichten des **N8 Kit** und sehen in allen N8-Systemen gleich aus.

- **⬆️ Update**: installiert, Stand auf GitHub, zuletzt geprüft, Branch, Art des Neustarts und ob du installieren darfst;
  **↻ Jetzt prüfen** und **⬆️ Update jetzt installieren**, rechts das **📜 Update-Protokoll** mit dem letzten Ergebnis.
- **🧩 Dienste**: HBlink4, Dashboard und Update-Auslöser mit Zustand, Autostart und Starten · Stoppen · Neu starten.
- **🔐 Berechtigungen & sudo**: zeigt nur, was nicht stimmt; **🛠️ Korrigieren** repariert und prüft erneut.
- **💓 Keep-Alive**: siehe [Betrieb → Keep-Alive](betrieb.md#-keep-alive).
- **💥 Abstürze**: jeder Absturz, Hänger und Notfall-Neustart von DMR-Server und Dashboard mit Teil, Ursache und Protokoll; neue Befunde erscheinen nach der Anmeldung als Hinweisfenster – siehe [Betrieb → Abstürze](betrieb.md#-abstürze-erkennen-und-aufklären).

<p align="center">
  <img src="../images/admin-services.png" alt="Dienste" width="48%">
  <img src="../images/admin-perms.png" alt="Berechtigungen & sudo" width="48%">
</p>

### ⬆️ Update-Hinweis

<p align="center"><img src="../images/update-banner.png" alt="Update-Hinweis" width="90%"></p>

Hinweis, Updates-Kachel und Fortschritt kommen aus dem **N8 Kit** und sehen in **HBlink4-FreeRadioID, adn-frn-server, N8-HotSpot und N8 Crosslink gleich aus** (siehe [Sicherheit & N8 Kit](sicherheit.md)).

Der Server fragt **zu jeder vollen Stunde** bei GitHub nach (bei einem eingestellten Intervall über einer Stunde an den passenden vollen Stunden), auch wenn niemand eingeloggt ist; eine neue Version steht dann auch im Log. Gibt es eine, sehen **eingeloggte Admins** unter der Statusleiste den Hinweis *Update verfügbar: v1.4.0 · … → v1.5.0 · …* mit den Knöpfen **Was ist neu?** (klappt die Änderungen auf), **Jetzt aktualisieren**, **Details** (öffnet Admin → System → Update) und **Später** (blendet den Hinweis für diese Version einen Tag lang aus). Alle anderen Besucher sehen nichts davon.

#### ⬆️ Jetzt aktualisieren

<p align="center">
  <img src="../images/update-dialog.png" alt="Update bestätigen" width="40%">
  <img src="../images/update-dialog-done.png" alt="Update läuft" width="40%">
</p>

Das Fenster zeigt, was neu ist, woher das Update kommt und wie neu gestartet wird. Seit **1.13.0** fragt es **nicht mehr nach dem Passwort** – eine Admin-Sitzung mit dem Sicherheits-Header gegen fremde Seiten genügt, wie in allen N8-Systemen. Danach siehst du drei Schritte: **Update wird geladen und eingespielt → Dienst startet neu → Weboberfläche wird geprüft**. Ist die neue Version da, lädt die Seite von selbst neu.

- **Wer darf:** Standard ist **nur der Superadmin**. Einstellbar unter *Settings → ⬆️ Updates → Who may press “Update now”* (auch „alle Admins“ oder „niemand“).
- **Wie:** Der Knopf legt nur den Auftrag an; installiert wird als root von `scripts/n8-admin.sh` (siehe [Betrieb → Update](betrieb.md#dienste-und-berechtigungen)) – Pakete, Rechte und sudo, Neustart **nur der Dienste, die sich geändert haben**.
- **Nur geänderte Dienste starten neu (seit 1.20.0):** Ändert ein Update nur das Dashboard (`dashboard/`), startet nur `hblink4-dash` neu –
  **der DMR-Server `hblink4` läuft weiter**, alle Repeater, Hotspots und OpenBridges bleiben verbunden. `hblink4` startet nur neu, wenn sich
  `hblink4/`, `run_hblink.py`, `requirements.txt`/`pyproject.toml` oder seine systemd-Unit ändern. Reine Doku-Updates starten gar nichts neu.
  Im Update-Protokoll steht je Dienst „Neustart – Programm geändert: …“ oder „unverändert – läuft weiter“. Vorab ansehen:
  `sudo /opt/hblink4/scripts/n8-admin.sh restart-plan` (vergleicht mit dem neuesten Stand auf GitHub, ändert nichts).
- **Automatisch zurück (Rollback):** Antwortet das Dashboard 90 Sekunden nach dem Neustart nicht, setzt `n8-admin.sh` auf den alten Commit zurück und startet erneut. Das Ergebnis steht unter *Letztes Update* („erfolgreich“ oder „zurückgenommen“), das Protokoll unter *System → ⬆️ Update → 📜 Update-Protokoll*.
- **Neue Python-Pakete:** installiert der Helfer mit.

Was Update now **nicht** tut, mit Absicht:
- Es lädt nur vom Git-Remote `origin`, der **auf dem Server** eingerichtet ist; eine Adresse aus dem Browser wird nie benutzt. Das Repository in den Settings dient nur dem Hinweis.
- Es installiert nur **genau den Commit**, den du gesehen hast. Ist auf GitHub inzwischen etwas Neues dazugekommen, bricht es ab und bittet um eine neue Prüfung.
- Es geht nur **vorwärts** (`git merge --ff-only`). Es bricht ab, wenn Dateien von Hand geändert wurden oder die Installation eigene Commits hat; dann bitte auf der Konsole aktualisieren.
- Es führt keine Git-Hooks aus und benutzt keine Shell. Jeder Versuch steht im **📜 Log** (`update`, `update_failed`).

Einstellungen unter **Settings → ⬆️ Updates**: an/aus, Repository (`owner/name`), wer installieren darf, unter *Advanced* Branch und Prüfabstand (Standard: jede Stunde).
- Das Dashboard fragt dafür die öffentliche GitHub-API ab; es werden keine Daten des Servers übertragen.

<p align="center"><img src="../images/admin-log.png" alt="Protokoll" width="85%"></p>

---

Weiter: [🧭 Anleitungen](anleitungen.md)

<!-- n8family -->
---
<p align="center"><sub>Teil der <b>N8schicht</b>-Familie</sub><br>
<a href="https://github.com/dhartmann1979/adn-frn-server"><img src="../images/n8logos/frn-mini.svg" width="34" alt="ADN-FRN-Server" title="ADN-FRN-Server"></a> <a href="https://github.com/dhartmann1979/HBlink4-FreeRadioID"><img src="../images/n8logos/hblink4-mini.svg" width="34" alt="HBlink4 DMR" title="HBlink4 DMR"></a> <a href="https://github.com/dhartmann1979/N8Crosslink"><img src="../images/n8logos/crosslink-mini.svg" width="34" alt="N8 Crosslink" title="N8 Crosslink"></a> <a href="https://github.com/dhartmann1979/N8-HotSpot"><img src="../images/n8logos/hotspot-mini.svg" width="34" alt="N8 Hotspot" title="N8 Hotspot"></a> <a href="https://github.com/dhartmann1979/N8-Client"><img src="../images/n8logos/client-mini.svg" width="34" alt="N8 Client" title="N8 Client"></a>
</p>
<!-- /n8family -->
