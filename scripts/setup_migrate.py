#!/usr/bin/env python3
"""
Migration from HBlink3 / FreeDMR / ADN DMR Peer Server -- helper for scripts/setup.sh.

    setup_migrate.py scan     <repo>                       find old installations, JSON to stdout
    setup_migrate.py list     <scan.json>                  numbered list (German) for the installer
    setup_migrate.py show     <scan.json> <n>              preview of everything that would be taken over
    setup_migrate.py defaults <scan.json> <n>              JSON with the answers setup.sh asks (port, password, TGs)
    setup_migrate.py finish   <repo> <scan.json> <n> [--autostart-off]
                                                           take the settings over (settings database), keep a copy of
                                                           the old files, take the old services out of the autostart
    setup_migrate.py status   <repo>                       what was migrated and what of the old installation is left
    setup_migrate.py cleanup  <repo> [--yes] [--force]     remove the old installation for good ("Altlasten bereinigen")

Nothing of the old installation is changed by scan/show/finish except its autostart: finish --autostart-off
stops and disables the old systemd units (and Docker containers: restart policy "no"), files stay where they are.
Only cleanup deletes -- after an explicit confirmation, with a tar.gz of the old configuration first.

Test hooks (environment): N8_MIGRATE_ROOTS, N8_MIGRATE_UNIT_DIRS (colon separated), N8_MIGRATE_NO_SYSTEMCTL=1,
N8_MIGRATE_NO_DOCKER=1.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from dashboard.converter import ConvertError, analyze, detect, merge_list  # noqa: E402

DEFAULT_ROOTS = ["/opt", "/srv", "/usr/local", "/etc", "/home", "/root", "/var/lib"]
DEFAULT_UNIT_DIRS = ["/etc/systemd/system", "/lib/systemd/system", "/usr/lib/systemd/system"]
MAX_DEPTH = 5
MAX_FILE = 512 * 1024
HINT = re.compile(r"hblink|adn|freedmr|fdmr|dmr", re.I)
UNIT_HINT = re.compile(r"hblink|adn[-_ ]?(dmr|server|proxy|parrot|bridge|systems)|freedmr|fdmr|bridge_master\.py|"
                       r"hotspot_proxy|bridge\.py|parrot\.py|playback\.py", re.I)
SKIP_DIRS = {"venv", ".venv", "node_modules", ".git", "__pycache__", "site-packages", "dist-packages", "proc",
             "sys", "dev", "run", "tmp", "cache", ".cache", "log", "logs", "docker", "containerd", "snapd",
             "tests", "test", "fixtures", "docs", "doc", "examples", "samples", "backup", "backups"}
CONFIG_SUFFIX = (".cfg", ".yaml", ".yml")
PROGRAMS = ("hblink.py", "bridge.py", "bridge_master.py", "bridge_all.py", "hotspot_proxy_v2.py", "parrot.py",
            "playback.py", "adn_server.py", "adn.py", "freedmr.py")
FLAVOR_DE = {"hblink3": "HBlink3", "freedmr": "FreeDMR / FDMR+", "adn": "ADN DMR Peer Server"}
# Asked by setup.sh itself (the migrated values become the defaults of these questions)
ASKED = {"dmr.global.port_ipv4": "dmr_port", "dmr.repeater_configurations.default.passphrase": "passphrase",
         "dmr.repeater_configurations.default.slot1_talkgroups": "ts1",
         "dmr.repeater_configurations.default.slot2_talkgroups": "ts2"}
# Never removed by cleanup, whatever a record says
PROTECTED = {"/", "/etc", "/opt", "/srv", "/usr", "/usr/local", "/home", "/root", "/var", "/var/lib", "/boot",
             "/bin", "/sbin", "/lib", "/lib64", "/usr/lib", "/usr/bin", "/etc/systemd", "/etc/systemd/system",
             "/lib/systemd", "/lib/systemd/system", "/usr/lib/systemd/system", "/tmp", "/mnt", "/media"}
RECORD = Path("dashboard") / "data" / "migration" / "migration.json"

KEY_DE = {
    "dmr.global.port_ipv4": "DMR-Port (UDP)",
    "dmr.global.max_missed": "Verpasste Pings bis zur Trennung",
    "dmr.global.stream_hang_time": "Talkgroup-Haltezeit (s)",
    "dmr.global.timeout_duration": "Ping-Timeout",
    "dmr.global.stream_timeout": "Stream-Timeout",
    "dmr.repeater_configurations.default.passphrase": "Standard-Passwort (Repeater & Hotspots)",
    "dmr.repeater_configurations.default.slot1_talkgroups": "Talkgroups Zeitschlitz 1",
    "dmr.repeater_configurations.default.slot2_talkgroups": "Talkgroups Zeitschlitz 2",
    "dmr.repeater_configurations.default.trust": "Talkgroups vom Gerät übernehmen (RPTO)",
    "dmr.repeater_configurations.patterns": "Muster (eigene Regeln je ID)",
    "dmr.blacklist.patterns": "Sperrliste",
    "dmr.openbridge_connections": "OpenBridge",
    "dmr.outbound_connections": "Link zu anderem Server",
    "dmr.freeradioid.enabled": "FreeRadioID-Login",
    "dmr.freeradioid.guest_talkgroups": "Gast-Talkgroups",
}
GROUP_DE = {"🛰️ DMR server": "🛰️ DMR-Server", "🔑 Access": "🔑 Zugang", "🧩 Patterns": "🧩 Muster",
            "🚫 Blacklist": "🚫 Sperrliste", "↔️ OpenBridge": "↔️ OpenBridge",
            "🔗 Links to other servers": "🔗 Links zu anderen Servern", "🛡️ FreeRadioID": "🛡️ FreeRadioID"}
# Messages of dashboard/converter.py (English, shown in the admin area) -> German for the installer
WARN_DE = [
    (r"^Hotspots must then use this port instead of 62031\.", "Hotspots müssen dann diesen Port statt 62031 nutzen."),
    (r"^With the FreeRadioID login on, this becomes the guest password\.",
     "Mit FreeRadioID-Login ist das der Gastzugang: wer sich damit anmeldet, darf nur auf die Gast-Talkgroups senden."),
    (r"^The ACL is a large range", "Die ACL ist ein großer Bereich – übernommen als „alle Talkgroups“."),
    (r"^DENY lists cannot be taken over; the trunk", "DENY-Listen gibt es in HBlink4 nicht – der Trunk führt alle Talkgroups."),
    (r"^DENY lists cannot be taken over", "DENY-Listen gibt es in HBlink4 nicht – übernommen als „alle Talkgroups“."),
    (r"^FreeDMR hotspots choose their talkgroups", "FreeDMR-Hotspots wählen ihre Talkgroups selbst (Dial-a-TG); "
                                                   "dafür in HBlink4 „Talkgroups vom Gerät übernehmen“ einschalten."),
    (r"^FreeDMR sends its SERVER_ID \((\d+)\)", r"FreeDMR sendet seine SERVER_ID (\1) als Netz-ID."),
    (r"^No network ID found", "Keine Netz-ID gefunden – bitte die mit der Gegenstelle vereinbarte eintragen."),
    (r"^TARGET_IP is empty", "TARGET_IP ist leer (die Gegenstelle verbindet sich zu uns) – bitte ihre Adresse eintragen."),
    (r"^No passphrase in the file", "Kein Passwort in der Datei – bitte eintragen."),
    (r"^Talkgroups from rules\.py \((\d+)\)", r"Talkgroups aus rules.py (\1), alle auf Zeitschlitz 2 – bei Bedarf anpassen."),
    (r"^XLX link \(module ([^)]*)\)", r"XLX-Link (Modul \1): HBlink4 verbindet sich wie ein Hotspot – Modul danach auf der XLX-Seite wählen."),
    (r"^RADIO_ID missing", "RADIO_ID fehlt – bitte eintragen."),
    (r"^These IDs were the only ones allowed", "Nur diese IDs durften sich am alten Master anmelden. Das Muster schaltet "
                                               "für sie den FreeRadioID-Login ab – sie behalten mit dem alten Passwort "
                                               "volle Rechte, statt Gast zu werden."),
    (r"^HBlink4 has one DMR port for all stations: \[([^\]]+)\] must now connect to port (\d+) instead of (\S+)\.",
     r"HBlink4 hat einen DMR-Port für alle: [\1] verbindet sich künftig auf Port \2 statt \3."),
    (r"^Without this pattern the station would log in as a FreeRadioID GUEST",
     "⚠️ Ohne dieses Muster wäre die Gegenstelle ein FreeRadioID-GAST (nur Server-Passwort) und HBlink4 würde "
     "alles verwerfen, was sie außerhalb der Gast-Talkgroups sendet („Inbound routing denied“)."),
]
SKIP_DE = [
    (r"^Reporting socket", "Bericht-Schnittstelle für HBmonitor – HBlink4 hat sein eigenes Dashboard."),
    (r"^Logging", "Protokoll – HBlink4 schreibt ins systemd-Journal."),
    (r"^ID/talkgroup lists", "ID-/Talkgroup-Listen – das Dashboard lädt sie selbst."),
    (r"^MySQL login|^Database login", "Datenbank-Zugang – HBlink4 nutzt SQLite."),
    (r"^AllStar", "AllStar-Steuerung – nicht Teil von HBlink4."),
    (r"^Hotspot proxy", "Hotspot-Proxy – HBlink4 nimmt Hotspots direkt auf seinem DMR-Port an."),
    (r"^OBP proxy", "OBP-Proxy – nicht nötig, jeder Trunk hat seinen eigenen Port."),
    (r"^Self-service passwords", "Selbstbedienungs-Passwörter – dafür gibt es den FreeRadioID-Login."),
    (r"^Local helper", "Lokaler Helfer (Echo/Papagei über 127.0.0.1) – braucht HBlink4 nicht."),
    (r"^Additional MASTER \(port ([^)]*)\)", r"Weiterer MASTER (Port \1) ohne feste IDs (REG_ACL) – nicht unterscheidbar. "
                                            r"Im Adminbereich ein Muster mit ID, Passwort und FreeRadioID aus anlegen, "
                                            r"sonst meldet sich die Station als Gast an."),
    (r"^Not used by HBlink4", "Wird von HBlink4 nicht gebraucht."),
]


def _de(text: str, table) -> str:
    for pat, repl in table:
        if re.search(pat, text):
            return re.sub(pat + r".*$", repl, text, flags=re.S)
    return text


# ------------------------------------------------------------------ helpers
def _env_list(name: str, default: List[str]) -> List[str]:
    v = os.environ.get(name)
    return [p for p in v.split(":") if p] if v else list(default)


def _run(cmd: List[str], timeout: int = 20) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


def _have_systemctl() -> bool:
    return os.environ.get("N8_MIGRATE_NO_SYSTEMCTL") != "1" and shutil.which("systemctl") is not None


def _have_docker() -> bool:
    return os.environ.get("N8_MIGRATE_NO_DOCKER") != "1" and shutil.which("docker") is not None


def _read(path: Path) -> str:
    try:
        if path.stat().st_size > MAX_FILE:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _install_dir(cfg: Path, root_limits: List[Path]) -> Path:
    """Nearest directory above the config that holds the program (hblink.py, bridge.py, .git ...)."""
    d = cfg.parent
    for cand in [d, *d.parents]:
        if any(cand == r for r in root_limits) or str(cand) in PROTECTED:
            break
        if any((cand / p).exists() for p in PROGRAMS) or (cand / ".git").exists():
            return cand
    # /etc/hblink3/hblink.cfg, /opt/ADN/config/adn.yaml without a program next to it
    return d.parent if d.name.lower() in ("config", "conf", "cfg") and str(d.parent) not in PROTECTED else d


# ------------------------------------------------------------------ scan
def _find_configs(roots: List[Path], repo: Path) -> List[Path]:
    found: List[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        base = len(root.parts)
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            p = Path(dirpath)
            # our own checkout and every other HBlink4 checkout (its test fixtures are no installation)
            if _inside(p, repo) or len(p.parts) - base >= MAX_DEPTH or (p / "run_hblink.py").exists():
                dirnames[:] = []
                continue
            dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIRS and not d.startswith(".")]
            for fn in filenames:
                low = fn.lower()
                if not low.endswith(CONFIG_SUFFIX) or any(x in low for x in ("sample", "example", "dist", "template")):
                    continue
                f = p / fn
                if not HINT.search(str(f)) or f.is_symlink():
                    continue
                text = _read(f)
                if not text:
                    continue
                try:
                    flavor = detect(text)
                except ConvertError:
                    continue
                if flavor in FLAVOR_DE and re.search(r"MODE\s*:\s*(MASTER|OPENBRIDGE|PEER)", text, re.I):
                    found.append(f)
    return sorted(set(found))


def _units(unit_dirs: List[Path]) -> List[Dict[str, Any]]:
    out = []
    seen = set()
    for d in unit_dirs:
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.service")):
            if f.name in seen or f.name.startswith("hblink4") or f.is_symlink():
                continue
            text = _read(f)
            m = re.search(r"^ExecStart\s*=\s*(.+)$", text, re.M)
            if not m or not (UNIT_HINT.search(f.name) or UNIT_HINT.search(m.group(1))):
                continue
            if "hblink4" in m.group(1).lower() or "HBlink4" in text:
                continue
            seen.add(f.name)
            wd = re.search(r"^WorkingDirectory\s*=\s*-?(\S+)", text, re.M)
            out.append({"name": f.name, "path": str(f), "exec": m.group(1).strip(),
                        "workdir": wd.group(1) if wd else ""})
    return out


def _unit_state(name: str) -> Dict[str, str]:
    if not _have_systemctl():
        return {"active": "unknown", "enabled": "unknown"}
    a = _run(["systemctl", "is-active", name]).stdout.strip() or "unknown"
    e = _run(["systemctl", "is-enabled", name]).stdout.strip() or "unknown"
    return {"active": a, "enabled": e}


def _containers() -> List[Dict[str, str]]:
    if not _have_docker():
        return []
    r = _run(["docker", "ps", "-a", "--format", "{{.Names}}\t{{.Image}}\t{{.State}}\t{{.Mounts}}"])
    out = []
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 3 and re.search(r"hblink3|freedmr|fdmr|adn", parts[0] + " " + parts[1], re.I) \
                and "hblink4" not in (parts[0] + parts[1]).lower():
            out.append({"name": parts[0], "image": parts[1], "state": parts[2],
                        "mounts": parts[3] if len(parts) > 3 else ""})
    return out


def scan(repo: Path) -> Dict[str, Any]:
    roots = [Path(p) for p in _env_list("N8_MIGRATE_ROOTS", DEFAULT_ROOTS)]
    unit_dirs = [Path(p) for p in _env_list("N8_MIGRATE_UNIT_DIRS", DEFAULT_UNIT_DIRS)]
    units = _units(unit_dirs)
    containers = _containers()
    installs: List[Dict[str, Any]] = []
    for cfg in _find_configs(roots, repo):
        text = _read(cfg)
        idir = _install_dir(cfg, roots)
        rules = next((r for r in (cfg.parent / "rules.py", idir / "rules.py", idir / "config" / "rules.py")
                      if r.is_file()), None)
        try:
            res = analyze(text, "auto", _read(rules) if rules else "")
        except ConvertError as e:
            res = {"format": detect(text), "items": [], "skipped": [], "notes": [str(e)], "bridges": 0, "error": str(e)}
        mine = []
        for u in units:
            hay = " ".join((u["exec"], u["workdir"]))
            if str(idir) in hay or str(cfg) in hay or str(cfg.parent) in hay:
                mine.append({**u, **_unit_state(u["name"])})
        flavor = res.get("format", "hblink3")
        word = {"hblink3": r"hblink", "freedmr": r"freedmr|fdmr", "adn": r"adn"}.get(flavor, "hblink")
        cont = [c for c in containers if str(idir) in c["mounts"] or str(cfg.parent) in c["mounts"]
                or re.search(word, c["name"] + c["image"], re.I)]
        installs.append({
            "flavor": flavor, "label": FLAVOR_DE.get(flavor, flavor), "dir": str(idir), "config": str(cfg),
            "rules": str(rules) if rules else "", "units": mine, "containers": cont, "analysis": res,
        })
    # an installation whose config also appears below another one's directory (config/ and a copy) once only
    uniq: Dict[str, Dict[str, Any]] = {}
    for i in installs:
        key = i["dir"]
        if key not in uniq or (not uniq[key]["rules"] and i["rules"]) or \
                (len(i["analysis"].get("items", [])) > len(uniq[key]["analysis"].get("items", []))):
            uniq[key] = i
    attached = {u["name"] for i in uniq.values() for u in i["units"]}
    loose = [{**u, **_unit_state(u["name"])} for u in units if u["name"] not in attached]
    return {"installations": list(uniq.values()), "loose_units": loose, "scanned": [str(r) for r in roots],
            "time": int(time.time())}


# ------------------------------------------------------------------ preview
def _short(v: Any) -> str:
    if v is None:
        return "alle"
    if isinstance(v, bool):
        return "ja" if v else "nein"
    if isinstance(v, list):
        return "keine" if not v else ", ".join(str(x) for x in v)
    return str(v)


def _entry_line(key: str, e: Dict[str, Any]) -> str:
    if key == "dmr.openbridge_connections":
        tgs = "alle TGs" if e.get("all_talkgroups") else f"{len(e.get('talkgroup_slots') or {})} TGs"
        proto = f"FreeDMR v{e.get('proto_ver')}" if (e.get("proto_ver") or 1) > 1 else "klassisch"
        return (f"{e['name']}: {e.get('target_address')}:{e.get('target_port')} · unser Port {e.get('local_port')} · "
                f"Netz-ID {e.get('network_id')} · {proto} · {tgs}{'' if e.get('enabled') else ' · aus'}")
    if key == "dmr.outbound_connections":
        return (f"{e['name']}: {e.get('address')}:{e.get('port')} als {e.get('callsign') or e.get('radio_id')}"
                f"{' · ' + e['options'] if e.get('options') else ''}{'' if e.get('enabled') else ' · aus'}")
    if key == "dmr.repeater_configurations.patterns":
        m = e.get("match") or {}
        who = ", ".join([str(i) for i in m.get("ids", [])] + [f"{a}–{b}" for a, b in m.get("id_ranges", [])])
        c = e.get("config") or {}
        frid = "FreeRadioID aus" if c.get("freeradioid") is False else "FreeRadioID an"
        return (f"{e['name']}: IDs {who} · eigenes Passwort · {frid} · TS1 {_short(c.get('slot1_talkgroups'))} · "
                f"TS2 {_short(c.get('slot2_talkgroups'))}{' · TGs vom Gerät' if c.get('trust') else ''}")
    if key == "dmr.blacklist.patterns":
        m = e.get("match") or {}
        who = ", ".join([str(i) for i in m.get("ids", [])] + [f"{a}–{b}" for a, b in m.get("id_ranges", [])])
        return f"{e['name']}: {who}"
    return json.dumps(e, ensure_ascii=False)


def _inst(data: Dict[str, Any], n: int) -> Dict[str, Any]:
    inst = data.get("installations") or []
    if not 1 <= n <= len(inst):
        raise SystemExit(f"✗ Installation {n} gibt es nicht (1–{len(inst)}).")
    return inst[n - 1]


def render_list(data: Dict[str, Any]) -> str:
    lines = []
    for n, i in enumerate(data.get("installations") or [], 1):
        a = i["analysis"]
        trunks = sum(len(x["value"]) for x in a.get("items", []) if x["key"] == "dmr.openbridge_connections")
        links = sum(len(x["value"]) for x in a.get("items", []) if x["key"] == "dmr.outbound_connections")
        run = [u["name"] for u in i["units"] if u.get("active") == "active"]
        lines.append(f"{n}) {i['label']} in {i['dir']}")
        lines.append(f"     Konfiguration: {i['config']}" + (f" + {Path(i['rules']).name}" if i["rules"] else ""))
        lines.append(f"     {trunks} OpenBridge · {links} Links · {a.get('bridges', 0)} Konferenz-Brücken (rules.py)")
        if i["units"]:
            lines.append("     Dienste: " + ", ".join(
                f"{u['name']} ({'läuft' if u.get('active') == 'active' else u.get('active')}, "
                f"Autostart {'an' if u.get('enabled') == 'enabled' else u.get('enabled')})" for u in i["units"]))
        if i["containers"]:
            lines.append("     Docker: " + ", ".join(f"{c['name']} ({c['state']})" for c in i["containers"]))
        if run:
            lines.append("     ⚠️ läuft gerade – belegt vermutlich den DMR-Port")
    for u in data.get("loose_units") or []:
        lines.append(f"   · Dienst ohne gefundene Konfiguration: {u['name']} ({u.get('active')}) – {u['exec'][:80]}")
    return "\n".join(lines)


def render_preview(inst: Dict[str, Any]) -> str:
    a = inst["analysis"]
    out = [f"Quelle: {inst['label']} – {inst['config']}" + (f" + {inst['rules']}" if inst["rules"] else "")]
    if a.get("error"):
        out.append(f"✗ {a['error']}")
    groups: Dict[str, List[str]] = {}
    for it in a.get("items", []):
        mark = "✓" if it.get("selected", True) else "○"
        key = it["key"]
        label = KEY_DE.get(key, key)
        if it.get("merge"):
            rows = [f"{mark} {label} – {_entry_line(key, e)}" for e in it["value"]]
        else:
            show = it.get("show")
            if key.endswith("passphrase"):
                show = "•••••••• (aus der alten Konfiguration)"
            elif it["value"] is None or isinstance(it["value"], (list, bool)):
                show = _short(it["value"])
            asked = " (Vorgabe für die nächste Frage)" if key in ASKED else ""
            rows = [f"{mark} {label}: {show}{asked}"]
        rows += [f"      ! {_de(w, WARN_DE)}" for w in it.get("warnings") or []]
        groups.setdefault(GROUP_DE.get(it["group"], it["group"]), []).extend(rows)
    for g, rows in groups.items():
        out.append(f"\n  {g}")
        out += [f"    {r}" for r in rows]
    if a.get("skipped"):
        out.append("\n  ⏭️ Nicht übernommen")
        out += [f"    – [{s['section']}] {_de(s['reason'], SKIP_DE)}" for s in a["skipped"]]
    for n in a.get("notes") or []:
        if n.startswith("rules.py:"):
            n = (f"rules.py: {a.get('bridges', 0)} Konferenz-Brücken gelesen. HBlink4 kennt keine Konferenz-Brücken; "
                 "ihre Talkgroups werden zu den Talkgroup-Listen von Master, Trunks und Links.")
        elif n.startswith("The old server allowed hotspots without password"):
            n = "Der alte Server ließ Hotspots ohne Passwort zu; HBlink4 braucht ein Passwort."
        elif n.startswith("All MASTER sections are disabled"):
            n = "Alle MASTER-Abschnitte sind ausgeschaltet; Port und Passwort wurden nicht übernommen."
        elif n.startswith("Nothing found"):
            n = "Nichts gefunden, was HBlink4 übernehmen kann."
        out.append(f"\n  ℹ️ {n}")
    out.append("\n  ✓ = wird übernommen, ○ = nur zur Info (im Adminbereich einschaltbar)")
    return "\n".join(out)


def defaults(inst: Dict[str, Any]) -> Dict[str, Any]:
    """Answers for the setup.sh questions taken from the old configuration."""
    out: Dict[str, Any] = {}
    for it in inst["analysis"].get("items", []):
        k = ASKED.get(it["key"])
        if not k or not it.get("selected", True):
            continue
        v = it["value"]
        if k in ("ts1", "ts2"):
            v = "all" if v is None else ("none" if v == [] else ", ".join(str(x) for x in v))
        out[k] = v
    return out


# ------------------------------------------------------------------ finish
def _settings_store(repo: Path):
    from types import SimpleNamespace
    from dashboard.settings import SettingsStore
    from hblink4.settings_db import SettingsDB, resolve_db_path
    try:
        cfg = json.loads((repo / "config" / "config.json").read_text())
    except (OSError, ValueError):
        cfg = {}
    db = SettingsDB.open(resolve_db_path(repo, (cfg.get("global") or {}).get("settings_db")))
    return SettingsStore(SimpleNamespace(_q=db._q, _x=db._x), cfg)


def apply_settings(repo: Path, inst: Dict[str, Any]) -> List[str]:
    """Selected items except the ones setup.sh asked itself -> settings database (full HBlink4 validation)."""
    store = _settings_store(repo)
    current = store.dmr_values()
    changes: Dict[str, Any] = {}
    for it in inst["analysis"].get("items", []):
        if not it.get("selected", True) or it["key"] in ASKED:
            continue
        if it.get("merge"):
            changes[it["key"]] = merge_list(changes.get(it["key"], current.get(it["key"]) or []), it["value"])
        else:
            changes[it["key"]] = it["value"]
    if not changes:
        return []
    store.update({}, changes, "setup.sh (Migration)")
    return sorted(changes)


def _record_path(repo: Path) -> Path:
    return repo / RECORD


def load_record(repo: Path) -> Dict[str, Any]:
    try:
        return json.loads(_record_path(repo).read_text())
    except (OSError, ValueError):
        return {"migrations": []}


def _save_record(repo: Path, rec: Dict[str, Any]) -> None:
    p = _record_path(repo)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    os.chmod(p, 0o600)


def _keep_copy(repo: Path, inst: Dict[str, Any], stamp: str) -> str:
    """Copy of the old configuration (and unit files) next to the record -- for reference, nothing is moved."""
    dest = _record_path(repo).parent / f"{stamp}-{inst['flavor']}"
    dest.mkdir(parents=True, exist_ok=True)
    for f in [inst["config"], inst["rules"], *[u["path"] for u in inst["units"]]]:
        if f and Path(f).is_file():
            shutil.copy2(f, dest / Path(f).name)
    for f in dest.iterdir():
        os.chmod(f, 0o600)
    return str(dest)


def autostart_off(inst: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Stop the old services and take them out of the autostart. Deletes nothing."""
    done = []
    for u in inst["units"]:
        res = {"unit": u["name"], "stopped": False, "disabled": False}
        if _have_systemctl():
            res["stopped"] = _run(["systemctl", "stop", u["name"]], timeout=60).returncode == 0
            res["disabled"] = _run(["systemctl", "disable", u["name"]], timeout=60).returncode == 0
        done.append(res)
    for c in inst["containers"]:
        res = {"container": c["name"], "stopped": False, "disabled": False}
        if _have_docker():
            res["disabled"] = _run(["docker", "update", "--restart=no", c["name"]]).returncode == 0
            res["stopped"] = _run(["docker", "stop", c["name"]], timeout=60).returncode == 0
        done.append(res)
    return done


def finish(repo: Path, inst: Dict[str, Any], off: bool) -> Dict[str, Any]:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    applied = apply_settings(repo, inst)
    copy = _keep_copy(repo, inst, stamp)
    autostart = autostart_off(inst) if off else []
    rec = load_record(repo)
    entry = {"time": int(time.time()), "stamp": stamp, "flavor": inst["flavor"], "label": inst["label"],
             "dir": inst["dir"], "config": inst["config"], "rules": inst["rules"],
             "units": [{"name": u["name"], "path": u["path"]} for u in inst["units"]],
             "containers": [c["name"] for c in inst["containers"]], "applied": applied, "copy": copy,
             "autostart_off": autostart, "cleaned": None}
    rec.setdefault("migrations", []).append(entry)
    _save_record(repo, rec)
    return entry


# ------------------------------------------------------------------ status / cleanup
def _removable_dir(d: str, repo: Path) -> bool:
    if not d:
        return False
    p = Path(d)
    if not p.is_absolute() or str(p) in PROTECTED or len(p.parts) < 3 or p.is_symlink():
        return False
    if _inside(repo, p) or _inside(p, repo):
        return False
    if re.fullmatch(r"/home/[^/]+", str(p)):
        return False
    return bool(HINT.search(p.name))


def leftovers(repo: Path, m: Dict[str, Any]) -> Dict[str, Any]:
    """What of one migrated installation is still on the disk."""
    d = m.get("dir", "")
    files = [f for f in (m.get("config"), m.get("rules")) if f and Path(f).exists()]
    units = [u for u in m.get("units") or [] if Path(u["path"]).exists()]
    whole = _removable_dir(d, repo) and Path(d).exists()
    return {"dir": d if whole else "", "files": [] if whole else files, "units": units,
            "containers": list(m.get("containers") or [])}


def render_status(repo: Path) -> str:
    rec = load_record(repo)
    if not rec.get("migrations"):
        return "Keine Migration aufgezeichnet."
    out = []
    for m in rec["migrations"]:
        when = time.strftime("%d.%m.%Y %H:%M", time.localtime(m["time"]))
        out.append(f"{m['label']} aus {m['dir']} – übernommen am {when}")
        out.append(f"  Kopie der alten Konfiguration: {m['copy']}")
        if m.get("cleaned"):
            out.append(f"  🧹 bereinigt am {time.strftime('%d.%m.%Y %H:%M', time.localtime(m['cleaned']))}, "
                       f"Archiv: {m.get('archive', '')}")
            continue
        left = leftovers(repo, m)
        if left["dir"]:
            out.append(f"  Altlast: Verzeichnis {left['dir']}")
        for f in left["files"]:
            out.append(f"  Altlast: Datei {f}")
        for u in left["units"]:
            out.append(f"  Altlast: Dienst {u['name']} ({u['path']})")
        for c in left["containers"]:
            out.append(f"  Altlast: Docker-Container {c}")
        if not any(left.values()):
            out.append("  nichts mehr übrig")
    return "\n".join(out)


def _hblink4_running() -> bool:
    if not _have_systemctl():
        return True
    return _run(["systemctl", "is-active", "hblink4.service"]).stdout.strip() == "active"


def _say(*parts: Any) -> None:
    text = " ".join(str(p) for p in parts)
    print("\n".join(("   " + line) if line else line for line in text.split("\n")))


def cleanup(repo: Path, yes: bool = False, force: bool = False, inp=input) -> int:
    rec = load_record(repo)
    todo = [m for m in rec.get("migrations") or [] if not m.get("cleaned")]
    if not todo:
        _say("Nichts zu bereinigen: keine offene Migration aufgezeichnet.")
        return 0
    if not force and not _hblink4_running():
        _say("✗ HBlink4 läuft nicht (systemctl is-active hblink4). Erst bereinigen, wenn alles läuft – "
              "oder bewusst mit --force.")
        return 1
    _say("Folgendes wird ENDGÜLTIG entfernt:")
    plans = []
    for m in todo:
        left = leftovers(repo, m)
        plans.append((m, left))
        _say(f"\n  {m['label']} aus {m['dir']}")
        if left["dir"]:
            _say(f"    Verzeichnis {left['dir']} (samt Inhalt)")
        for f in left["files"]:
            _say(f"    Datei {f}")
        for u in left["units"]:
            _say(f"    systemd-Dienst {u['name']} ({u['path']})")
        for c in left["containers"]:
            _say(f"    Docker-Container {c} (das Image bleibt)")
        if not any(left.values()):
            _say("    – nichts mehr da –")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    archive = _record_path(repo).parent / f"altlasten-{stamp}.tar.gz"
    _say(f"\nVorher wird die alte Konfiguration gesichert: {archive}")
    if not yes:
        a = inp("   Zum Entfernen ENTFERNEN eingeben (Enter bricht ab): ").strip()
        if a != "ENTFERNEN":
            _say("Abgebrochen, nichts geändert.")
            return 1
    archive.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "w:gz") as tar:
        for m, left in plans:
            for f in [m.get("config"), m.get("rules"), *[u["path"] for u in left["units"]]]:
                if f and Path(f).is_file():
                    tar.add(f, arcname=f"{m['stamp']}-{m['flavor']}{f}")
    os.chmod(archive, 0o600)
    reload_needed = False
    for m, left in plans:
        for u in left["units"]:
            if _have_systemctl():
                _run(["systemctl", "disable", "--now", u["name"]], timeout=60)
            try:
                Path(u["path"]).unlink()
                reload_needed = True
                _say(f"  ✓ Dienst {u['name']} entfernt")
            except OSError as e:
                _say(f"  ! {u['path']}: {e}")
        for c in left["containers"]:
            if _have_docker():
                r = _run(["docker", "rm", "-f", c], timeout=60)
                _say(f"  {'✓' if r.returncode == 0 else '!'} Docker-Container {c} {'entfernt' if r.returncode == 0 else r.stderr.strip()}")
        if left["dir"]:
            try:
                shutil.rmtree(left["dir"])
                _say(f"  ✓ {left['dir']} entfernt")
            except OSError as e:
                _say(f"  ! {left['dir']}: {e}")
        for f in left["files"]:
            try:
                Path(f).unlink()
                _say(f"  ✓ {f} entfernt")
            except OSError as e:
                _say(f"  ! {f}: {e}")
        m["cleaned"] = int(time.time())
        m["archive"] = str(archive)
    if reload_needed and _have_systemctl():
        _run(["systemctl", "daemon-reload"])
        _run(["systemctl", "reset-failed"])
    _save_record(repo, rec)
    _say(f"\n🧹 Bereinigt. Die alte Konfiguration liegt noch in {archive}.")
    return 0


# ------------------------------------------------------------------ CLI
def main(argv: List[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd = argv[0]
    if cmd == "scan":
        print(json.dumps(scan(Path(argv[1]).resolve()), ensure_ascii=False))
    elif cmd == "list":
        print(render_list(json.loads(Path(argv[1]).read_text())))
    elif cmd == "count":
        print(len(json.loads(Path(argv[1]).read_text()).get("installations") or []))
    elif cmd == "show":
        print(render_preview(_inst(json.loads(Path(argv[1]).read_text()), int(argv[2]))))
    elif cmd == "defaults":
        print(json.dumps(defaults(_inst(json.loads(Path(argv[1]).read_text()), int(argv[2]))), ensure_ascii=False))
    elif cmd == "finish":
        repo = Path(argv[1]).resolve()
        inst = _inst(json.loads(Path(argv[2]).read_text()), int(argv[3]))
        try:
            e = finish(repo, inst, "--autostart-off" in argv)
        except Exception as ex:  # SettingsError and friends: user-facing
            print(f"✗ Übernahme fehlgeschlagen: {ex}", file=sys.stderr)
            return 2
        print(f"übernommen: {len(e['applied'])} weitere Einstellungen ({', '.join(KEY_DE.get(k, k) for k in e['applied']) or '–'})")
        print(f"Kopie der alten Konfiguration: {e['copy']}")
        for a in e["autostart_off"]:
            what = a.get("unit") or f"Docker {a.get('container')}"
            print(f"Autostart aus: {what} – {'gestoppt' if a['stopped'] else 'nicht gestoppt'}, "
                  f"{'deaktiviert' if a['disabled'] else 'nicht deaktiviert'}")
    elif cmd == "status":
        print(render_status(Path(argv[1]).resolve()))
    elif cmd == "cleanup":
        return cleanup(Path(argv[1]).resolve(), yes="--yes" in argv, force="--force" in argv)
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
