<!-- n8logo -->
<p align="center"><img src="../../images/n8logos/hblink4-logo.png" alt="HBlink4 DMR" width="340"></p>
<!-- /n8logo -->

# 📘 HBlink4-FreeRadioID – Schritt für Schritt

<sub>Sprache: **🇩🇪 Deutsch** · [🇬🇧 English](../en/README.md) · [🇫🇷 Français](../fr/README.md) · [🇧🇪 Français (Belgique)](../fr-BE/README.md) · [🇭🇺 Magyar](../hu/README.md) · [🇸🇪 Svenska](../sv/README.md) · [🇳🇱 Nederlands](../nl/README.md) · [🇮🇹 Italiano](../it/README.md) · [🇪🇸 Español](../es/README.md)</sub>

HBlink4-FreeRadioID ist ein DMR-Server mit FreeRadioID-Anmeldung, Dashboard, OpenBridge und APRS. Diese Anleitung führt durch die ersten Schritte.

> 💡 Die gelben Ziffern im Bild gehören zu den Ziffern im Text.

## Inhalt

1. [Installieren](#1-installieren)
2. [Anmelden](#2-anmelden)
3. [Sprache wählen](#3-sprache-wählen)
4. [DMR-Server einstellen](#4-dmr-server-einstellen)
5. [Zugang und FreeRadioID](#5-zugang-und-freeradioid)
6. [APRS einschalten](#6-aprs-einschalten)
7. [Eigene Domain mit HTTPS](#7-eigene-domain-mit-https)
8. [Benutzer anlegen](#8-benutzer-anlegen)
9. [Aktualisieren](#9-aktualisieren)
10. [Verbindungen verschlüsseln](#10-verbindungen-verschlüsseln)
11. [Live-Ansicht einstellen](#11-live-ansicht-einstellen)
12. [Von HBlink3, FreeDMR oder ADN umziehen](#12-von-hblink3-freedmr-oder-adn-umziehen)

## 1. Installieren

Auf einem Debian- oder Ubuntu-Server mit sudo-Rechten:

```bash
git clone https://github.com/dhartmann1979/HBlink4-FreeRadioID /opt/HBlink4
sudo /opt/HBlink4/scripts/setup.sh
```

Das Setup fragt Servername, Ports, Superadmin und FreeRadioID-Anmeldung ab und richtet die Dienste ein.
Läuft auf dem Server schon HBlink3, FreeDMR oder ein ADN-Server, findet das Setup ihn, zeigt eine Vorschau und übernimmt
seine Konfiguration; die alten Dienste kommen aus dem Autostart, gelöscht wird nichts. Wenn alles läuft, räumt
`sudo /opt/HBlink4/scripts/setup.sh --cleanup` die Altlasten weg ([Details](../../de/installation.md#vorhandene-hblink3--freedmr--oder-adn-installation-übernehmen-seit-1320)). Danach ist das Dashboard unter `http://<server>:8080` erreichbar.

## 2. Anmelden

<p align="center"><img src="../img/de/login.webp" alt="Anmelden" width="70%"></p>

Oben rechts auf **🔐 Anmelden** klicken. Im Anmeldefenster ① Benutzername und Passwort eingeben; 👁 zeigt das Passwort, „Angemeldet bleiben“ spart die Anmeldung beim nächsten Mal. Nach fünf falschen Versuchen ist der Name für 15 Minuten gesperrt. Angemeldet erscheinen Avatar und Name ▾ mit Konto, Adminbereich und Abmelden.

## 3. Sprache wählen

<p align="center"><img src="../img/de/lang.webp" alt="Sprache wählen" width="70%"></p>

Oben rechts öffnet **🌐 DE ▾** ① das Sprachmenü ② mit neun Sprachen. Die Wahl gilt sofort und für alle N8-Oberflächen auf diesem Server. Beim ersten Besuch gilt die Sprache des Browsers.

## 4. DMR-Server einstellen

<p align="center"><img src="../img/de/dmr.webp" alt="DMR-Server einstellen" width="100%"></p>

Im Adminbereich unter **📡 Betrieb → 🛰️ DMR-Server** ① stehen Port (Standard 62031), Zeiten und Verbindungen zu anderen Servern ②. Repeater und Hotspots verbinden sich auf diesen Port; Änderungen gelten nach einem Neustart des DMR-Servers.

## 5. Zugang und FreeRadioID

<p align="center"><img src="../img/de/access.webp" alt="Zugang und FreeRadioID" width="100%"></p>

Unter **⚙️ Einstellungen** ① legst du fest, wer das Dashboard sieht, und den Zugang für Repeater und Hotspots ②: Passphrase, Talkgroups und die **FreeRadioID-Anmeldung**. Mit FreeRadioID meldet sich jede Station mit ihrem persönlichen Passwort an; die Passphrase wird zum Gastzugang mit eigenen Talkgroups.

## 6. APRS einschalten

<p align="center"><img src="../img/de/aprs.webp" alt="APRS einschalten" width="100%"></p>

Unter **📡 APRS** ① schaltest du den APRS-Server mit Karte ein ②: Server-ID (dein Rufzeichen mit SSID), offene Ports für APRS-Apps und iGates sowie der Uplink zu APRS-IS. GPS-Positionen aus dem DMR-Verkehr erscheinen dann auf der Karte.

## 7. Eigene Domain mit HTTPS

<p align="center"><img src="../img/de/domains.webp" alt="Eigene Domain mit HTTPS" width="100%"></p>

Unter **🌐 Netz, Ports & Domains → 🔒 Domains & HTTPS** ① trägst du eine Domain ein, die per DNS auf den Server zeigt, dazu eine E-Mail-Adresse für Let’s Encrypt ②. Das Zertifikat wird geholt und automatisch erneuert. Ports 80 und 443 müssen aus dem Internet erreichbar sein.

## 8. Benutzer anlegen

<p align="center"><img src="../img/de/users.webp" alt="Benutzer anlegen" width="100%"></p>

Unter **👥 Benutzer & Zugang → Benutzer** ① legst du weitere Konten an und vergibst die Rolle ②. Admins sehen IP-Adressen und ändern Einstellungen, Benutzer sehen nur das Dashboard. Unter **Sitzungen** beendest du Anmeldungen, das **Protokoll** zeigt jede Änderung.

## 9. Aktualisieren

<p align="center"><img src="../img/de/update.webp" alt="Aktualisieren" width="100%"></p>

Unter **🖥️ System → ⬆️ Update** ① siehst du die installierte Version und ob GitHub eine neuere hat ②. **⬆️ Update jetzt installieren** lädt sie, prüft danach die Weboberfläche und stellt bei einem Fehler automatisch die vorherige Version wieder her. Ein Passwort ist dafür nicht nötig.

## 10. Verbindungen verschlüsseln

<p align="center"><img src="../img/de/crypto.webp" alt="Verbindungen verschlüsseln" width="100%"></p>

Unter **🌐 Netz, Ports & Domains → 🔐 Verschlüsselung** ① siehst du auf einen Blick, welche Verbindungen verschlüsselt sind. Der Schalter **Nur verschlüsselte N8-Verbindungen** ② ist ab Werk an: Verbindungen zum N8-Portal und zu den anderen N8-Systemen laufen nur über HTTPS mit geprüftem Zertifikat, `http://` wird abgelehnt. Die Liste ③ zeigt jede Verbindung mit Richtung und Ampel; der Portal-Feed ist zusätzlich mit dem Sync-Schlüssel Ende-zu-Ende verschlüsselt. HomeBrew, OpenBridge und APRS-IS bleiben unverändert, damit Repeater und Fremdnetze verbunden bleiben.

## 11. Live-Ansicht einstellen

<p align="center"><img src="../../images/admin-liveview.png" alt="Live-Ansicht einstellen" width="100%"></p>

Unter **🎨 Darstellung → 🧩 Live-Ansicht** wählst du oben das Gerät (Desktop, Tablet, Handy hochkant, Handy quer). Unter **Vorlagen** nimmst du eine fertige Anordnung, zum Beispiel *Hotspot* oder *Cockpit*. Blöcke ziehst du an eine andere Stelle, auf einen anderen Block gezogen tauschen sie die Plätze, mit dem Griff unten rechts änderst du die Größe. Ein Klick auf einen Block öffnet sein Menü. Darunter wählst du Design und Anzeige des Funkgeräts. **Live-Ansicht speichern** übernimmt alles sofort.

<p align="center"><img src="../../images/admin-liveview-ziehen.png" alt="Block ziehen" width="100%"></p>

## 12. Von HBlink3, FreeDMR oder ADN umziehen

Läuft auf dem Server noch ein alter DMR-Server, klonst du HBlink4 einfach daneben und startest das Setup wie in [Schritt 1](#1-installieren).

<p align="center"><img src="../../images/setup-migration-1.png" alt="Setup findet die alte Installation" width="100%"></p>

1. **Schritt 4** des Setups zeigt, was es gefunden hat: Ordner, Konfiguration, `rules.py` und die Dienste (läuft / Autostart an).
2. Mit **J** siehst du die **Vorschau**: ✓ wird übernommen, ○ ist nur ein Hinweis. Passwörter stehen dort nur als `••••••••`.
3. **So übernehmen?** mit **J** bestätigen. Port, Passwort und Talkgroups stehen in den nächsten Fragen als Vorgabe – Enter übernimmt sie.
4. **Alte Dienste stoppen und aus dem Autostart nehmen?** mit **J** bestätigen. Die alte Installation ruht dann; gelöscht wird nichts.

<p align="center"><img src="../../images/setup-migration-2.png" alt="Hinweis zu Gästen und Übernahme" width="100%"></p>

5. Beim FreeRadioID-Login weist das Setup darauf hin: Wer nur das alte Server-Passwort nutzt, ist **Gast**. Bridges und andere Server mit fester ID bekommen deshalb automatisch ein **Muster** mit eigenem Passwort und **FreeRadioID aus**.
6. Nach der Zusammenfassung übernimmt das Setup den Rest. Im Adminbereich unter **📡 Betrieb → 🛰️ DMR-Server → 🧩 Muster, Sperrliste & Links** siehst du das übernommene Muster, unter **↔️ OpenBridge** die Trunks.

<p align="center"><img src="../../images/admin-migration-muster.png" alt="Übernommenes Muster im Adminbereich" width="100%"></p>

7. Läuft alles ein paar Tage sauber, räumst du auf: `sudo /opt/HBlink4/scripts/setup.sh --cleanup`. Das Skript zeigt, was verschwindet, sichert die alte Konfiguration als `.tar.gz` und löscht erst nach der Eingabe **ENTFERNEN**. Was noch da ist, zeigt `--migration-status`.

<p align="center"><img src="../../images/setup-migration-cleanup.png" alt="Altlasten bereinigen" width="100%"></p>

---

📖 Ausführliche Beschreibung (Deutsch): [docs/de/installation.md](../../../docs/de/installation.md)

<!-- n8family -->
---
<p align="center"><sub>Teil der <b>N8schicht</b>-Familie</sub><br>
<a href="https://github.com/dhartmann1979/adn-frn-server"><img src="../../images/n8logos/frn-mini.svg" width="34" alt="ADN-FRN-Server" title="ADN-FRN-Server"></a> <a href="https://github.com/dhartmann1979/HBlink4-FreeRadioID"><img src="../../images/n8logos/hblink4-mini.svg" width="34" alt="HBlink4 DMR" title="HBlink4 DMR"></a> <a href="https://github.com/dhartmann1979/N8Crosslink"><img src="../../images/n8logos/crosslink-mini.svg" width="34" alt="N8 Crosslink" title="N8 Crosslink"></a> <a href="https://github.com/dhartmann1979/N8-HotSpot"><img src="../../images/n8logos/hotspot-mini.svg" width="34" alt="N8 Hotspot" title="N8 Hotspot"></a> <a href="https://github.com/dhartmann1979/N8-Client"><img src="../../images/n8logos/client-mini.svg" width="34" alt="N8 Client" title="N8 Client"></a>
</p>
<!-- /n8family -->
