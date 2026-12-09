<!-- n8logo -->
<p align="center"><img src="../../images/n8logos/hblink4-logo.png" alt="HBlink4 DMR" width="340"></p>
<!-- /n8logo -->

# 📘 HBlink4-FreeRadioID – Step by step

<sub>Language: [🇩🇪 Deutsch](../de/README.md) · **🇬🇧 English** · [🇫🇷 Français](../fr/README.md) · [🇧🇪 Français (Belgique)](../fr-BE/README.md) · [🇭🇺 Magyar](../hu/README.md) · [🇸🇪 Svenska](../sv/README.md) · [🇳🇱 Nederlands](../nl/README.md) · [🇮🇹 Italiano](../it/README.md) · [🇪🇸 Español](../es/README.md)</sub>

HBlink4-FreeRadioID is a DMR server with FreeRadioID login, dashboard, OpenBridge and APRS. This guide takes you through the first steps.

> 💡 The yellow numbers in the pictures belong to the numbers in the text.

## Contents

1. [Install](#1-install)
2. [Log in](#2-log-in)
3. [Choose the language](#3-choose-the-language)
4. [Set up the DMR server](#4-set-up-the-dmr-server)
5. [Access and FreeRadioID](#5-access-and-freeradioid)
6. [Switch on APRS](#6-switch-on-aprs)
7. [Own domain with HTTPS](#7-own-domain-with-https)
8. [Add users](#8-add-users)
9. [Update](#9-update)
10. [Encrypt connections](#10-encrypt-connections)
11. [Move from HBlink3, FreeDMR or ADN](#11-move-from-hblink3-freedmr-or-adn)

## 1. Install

On a Debian or Ubuntu server with sudo rights:

```bash
git clone https://github.com/dhartmann1979/HBlink4-FreeRadioID /opt/HBlink4
sudo /opt/HBlink4/scripts/setup.sh
```

The setup asks for server name, ports, superadmin and FreeRadioID login and sets up the services. Afterwards the dashboard is at `http://<server>:8080`.

## 2. Log in

<p align="center"><img src="../img/en/login.webp" alt="Log in" width="70%"></p>

Click **🔐 Log in** at the top right. In the login window ① enter username and password; 👁 shows the password, “Stay logged in” saves the login next time. After five wrong attempts the name is locked for 15 minutes. Once logged in, avatar and name ▾ appear with account, admin area and log out.

## 3. Choose the language

<p align="center"><img src="../img/en/lang.webp" alt="Choose the language" width="70%"></p>

At the top right, **🌐 EN ▾** ① opens the language menu ② with nine languages. The choice applies at once and to all N8 interfaces on this server. On the first visit the language of the browser is used.

## 4. Set up the DMR server

<p align="center"><img src="../img/en/dmr.webp" alt="Set up the DMR server" width="100%"></p>

In the admin area under **📡 Operation → 🛰️ DMR server** ① you find port (default 62031), timings and links to other servers ②. Repeaters and hotspots connect to this port; changes apply after a restart of the DMR server.

## 5. Access and FreeRadioID

<p align="center"><img src="../img/en/access.webp" alt="Access and FreeRadioID" width="100%"></p>

Under **⚙️ Settings** ① decide who sees the dashboard and set the access for repeaters and hotspots ②: passphrase, talkgroups and the **FreeRadioID login**. With FreeRadioID every station logs in with its personal password; the passphrase becomes the guest access with its own talkgroups.

## 6. Switch on APRS

<p align="center"><img src="../img/en/aprs.webp" alt="Switch on APRS" width="100%"></p>

Under **📡 APRS** ① switch on the APRS server with map ②: server ID (your callsign with SSID), open ports for APRS apps and iGates and the uplink to APRS-IS. GPS positions from the DMR traffic then appear on the map.

## 7. Own domain with HTTPS

<p align="center"><img src="../img/en/domains.webp" alt="Own domain with HTTPS" width="100%"></p>

Under **🌐 Network, ports & domains → 🔒 Domains & HTTPS** ① enter a domain that points to the server by DNS, plus an e-mail address for Let’s Encrypt ②. The certificate is fetched and renewed automatically. Ports 80 and 443 must be reachable from the internet.

## 8. Add users

<p align="center"><img src="../img/en/users.webp" alt="Add users" width="100%"></p>

Under **👥 Users & access → Users** ① add further accounts and give them a role ②. Admins see IP addresses and change settings, users only see the dashboard. Under **Sessions** you end logins, the **Log** shows every change.

## 9. Update

<p align="center"><img src="../img/en/update.webp" alt="Update" width="100%"></p>

Under **🖥️ System → ⬆️ Update** ① you see the installed version and whether GitHub has a newer one ②. **⬆️ Install update now** downloads it, then checks the web interface and restores the previous version automatically if something goes wrong. No password is needed for this.

## 10. Encrypt connections

<p align="center"><img src="../img/en/crypto.webp" alt="Encrypt connections" width="100%"></p>

Under **🌐 Network, ports & domains → 🔐 Encryption** ① you see at a glance which connections are encrypted. The switch **Encrypted N8 connections only** ② is on by default: connections to the N8 portal and the other N8 systems run only over HTTPS with a checked certificate, `http://` is refused. The list ③ shows every connection with its direction and a traffic light; the portal feed is additionally end-to-end encrypted with the sync key. HomeBrew, OpenBridge and APRS-IS stay unchanged so repeaters and other networks stay connected.

## 11. Move from HBlink3, FreeDMR or ADN

Is an old DMR server still running on the machine? Clone HBlink4 next to it and start the setup as in [step 1](#1-install).

<p align="center"><img src="../../images/setup-migration-1.png" alt="Setup finds the old installation" width="100%"></p>

1. **Step 4** of the setup lists what it found: folder, configuration, `rules.py` and the services (running / autostart).
2. Answer **J** (yes) to see the **preview**: ✓ is taken over, ○ is only a hint. Passwords are shown as `••••••••`.
3. Confirm with **J**. Port, password and talkgroups become the defaults of the next questions.
4. **Stop the old services and take them out of the autostart?** – **J**. The old installation rests; nothing is deleted.
5. With the FreeRadioID login, anyone who only uses the old server password is a **guest**. Bridges and other servers with a fixed ID therefore get a **pattern** with their own password and **FreeRadioID off**.

<p align="center"><img src="../../images/admin-migration-muster.png" alt="Migrated pattern in the admin area" width="100%"></p>

6. Once everything runs fine, clean up: `sudo /opt/HBlink4/scripts/setup.sh --cleanup`. It shows what goes, saves the old configuration as `.tar.gz` and deletes only after you type **ENTFERNEN**. `--migration-status` shows what is left.

---

📖 Detailed description (German): [docs/de/installation.md](../../../docs/de/installation.md)

<!-- n8family -->
---
<p align="center"><sub>Part of the <b>N8schicht</b> family</sub><br>
<a href="https://github.com/dhartmann1979/adn-frn-server"><img src="../../images/n8logos/frn-mini.svg" width="34" alt="ADN-FRN-Server" title="ADN-FRN-Server"></a> <a href="https://github.com/dhartmann1979/HBlink4-FreeRadioID"><img src="../../images/n8logos/hblink4-mini.svg" width="34" alt="HBlink4 DMR" title="HBlink4 DMR"></a> <a href="https://github.com/dhartmann1979/N8Crosslink"><img src="../../images/n8logos/crosslink-mini.svg" width="34" alt="N8 Crosslink" title="N8 Crosslink"></a> <a href="https://github.com/dhartmann1979/N8-HotSpot"><img src="../../images/n8logos/hotspot-mini.svg" width="34" alt="N8 Hotspot" title="N8 Hotspot"></a> <a href="https://github.com/dhartmann1979/N8-Client"><img src="../../images/n8logos/client-mini.svg" width="34" alt="N8 Client" title="N8 Client"></a>
</p>
<!-- /n8family -->
