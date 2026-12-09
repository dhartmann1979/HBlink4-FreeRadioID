"""Migration aus HBlink3 / FreeDMR / ADN im Initial-Installer (scripts/setup_migrate.py, setup.sh Schritt 4)."""
import importlib.util
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FX = ROOT / "tests" / "fixtures"
SETUP = ROOT / "scripts" / "setup.sh"

spec = importlib.util.spec_from_file_location("setup_migrate", ROOT / "scripts" / "setup_migrate.py")
sm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sm)

from dashboard.converter import analyze  # noqa: E402

BRIDGE = """
[BRIDGE-DL]
MODE: MASTER
ENABLED: True
REPEAT: True
MAX_PEERS: 1
EXPORT_AMBE: False
IP:
PORT: 54001
PASSPHRASE: bridge-geheim
GROUP_HANGTIME: 5
USE_ACL: True
REG_ACL: PERMIT:2629001,2629100-2629109
SUB_ACL: DENY:1
TGID_TS1_ACL: PERMIT:ALL
TGID_TS2_ACL: PERMIT:262,26500
"""


def _hblink3(tmp: Path, name="HBlink3", extra=BRIDGE, unit=True) -> Path:
    d = tmp / "root" / "opt" / name
    d.mkdir(parents=True)
    (d / "hblink.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text() + extra)
    (d / "rules.py").write_text((FX / "hblink3_lz5pn_rules.py").read_text())
    (d / "bridge.py").write_text("# program\n")
    units = tmp / "units"
    units.mkdir(exist_ok=True)
    if unit:
        (units / f"{name.lower()}.service").write_text(
            f"[Unit]\nDescription=old\n[Service]\nWorkingDirectory={d}\n"
            f"ExecStart=/usr/bin/python3 {d}/bridge.py -c hblink.cfg\n[Install]\nWantedBy=multi-user.target\n")
    return d


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("N8_MIGRATE_ROOTS", str(tmp_path / "root"))
    monkeypatch.setenv("N8_MIGRATE_UNIT_DIRS", str(tmp_path / "units"))
    monkeypatch.setenv("N8_MIGRATE_NO_SYSTEMCTL", "1")
    monkeypatch.setenv("N8_MIGRATE_NO_DOCKER", "1")
    repo = tmp_path / "repo"
    (repo / "config").mkdir(parents=True)
    (repo / "config" / "config.json").write_text(json.dumps({"global": {"settings_db": "dashboard/data/dashboard.db"}}))
    (tmp_path / "root").mkdir()
    return tmp_path, repo


def _items(res, key):
    return [i for i in res["items"] if i["key"] == key]


# ------------------------------------------------------------------ converter: GUEST trap
def test_bridge_master_becomes_pattern_without_freeradioid():
    cfg = (FX / "hblink3_lz5pn.cfg").read_text() + BRIDGE
    res = analyze(cfg)
    pats = _items(res, "dmr.repeater_configurations.patterns")
    assert len(pats) == 1
    p = pats[0]["value"][0]
    assert p["name"] == "Migrated: BRIDGE-DL"
    assert p["match"] == {"ids": [2629001], "id_ranges": [[2629100, 2629109]]}
    assert p["config"]["passphrase"] == "bridge-geheim"
    assert p["config"]["freeradioid"] is False
    assert p["config"]["slot2_talkgroups"] == [262, 26500]
    assert p["config"]["slot1_talkgroups"] is None
    assert any("GUEST" in w for w in pats[0]["warnings"])
    assert not any(s["section"] == "BRIDGE-DL" for s in res["skipped"])


def test_bridge_pattern_is_not_a_guest_login():
    """Pattern wins over default; FreeRadioID does not apply -> local login with the bridge password, full TGs."""
    from hblink4.access_control import RepeaterMatcher
    from hblink4.freeradioid import FreeRadioIDAuth
    import logging
    p = _items(analyze((FX / "hblink3_lz5pn.cfg").read_text() + BRIDGE), "dmr.repeater_configurations.patterns")[0]["value"]
    m = RepeaterMatcher({"repeater_configurations": {"patterns": p, "default": {"passphrase": "s3cr37w0rd"}},
                         "blacklist": {"patterns": []}})
    frid = FreeRadioIDAuth({"enabled": True}, logging.getLogger("t"))
    bridge = m.get_repeater_config(2629001)
    assert bridge.passphrase == "bridge-geheim" and frid.applies(bridge) is False
    assert frid.applies(m.get_repeater_config(2629105)) is False
    hotspot = m.get_repeater_config(2621234)
    assert hotspot.passphrase == "s3cr37w0rd" and frid.applies(hotspot) is True


def test_bridge_without_fixed_ids_is_skipped_with_guest_hint():
    res = analyze((FX / "hblink3_lz5pn.cfg").read_text() + BRIDGE.replace("PERMIT:2629001,2629100-2629109", "PERMIT:ALL"))
    assert not _items(res, "dmr.repeater_configurations.patterns")
    sk = next(s for s in res["skipped"] if s["section"] == "BRIDGE-DL")
    assert "guest" in sk["reason"]


def test_bridge_with_huge_reg_acl_is_not_a_pattern():
    res = analyze((FX / "hblink3_lz5pn.cfg").read_text() + BRIDGE.replace("PERMIT:2629001,2629100-2629109", "PERMIT:1-999999"))
    assert not _items(res, "dmr.repeater_configurations.patterns")


def test_primary_master_with_fixed_ids_keeps_full_access():
    cfg = (FX / "hblink3_lz5pn.cfg").read_text().replace("REG_ACL: DENY:1\nSUB_ACL: DENY:1\nTGID_TS1_ACL: PERMIT:ALL",
                                                         "REG_ACL: PERMIT:3120001,3120002\nSUB_ACL: DENY:1\nTGID_TS1_ACL: PERMIT:ALL", 1)
    res = analyze(cfg, "auto", (FX / "hblink3_lz5pn_rules.py").read_text())
    p = _items(res, "dmr.repeater_configurations.patterns")[0]["value"][0]
    assert p["name"] == "Migrated: MASTER-1" and p["match"]["ids"] == [3120001, 3120002]
    assert p["config"]["freeradioid"] is False and p["config"]["passphrase"] == "s3cr37w0rd"
    assert p["config"]["slot2_talkgroups"] == [11, 9999]


def test_bridge_without_tg_lists_trusts_the_device():
    cfg = (FX / "hblink3_lz5pn.cfg").read_text() + BRIDGE.replace("PERMIT:262,26500", "PERMIT:ALL")
    p = _items(analyze(cfg), "dmr.repeater_configurations.patterns")[0]["value"][0]
    assert p["config"]["trust"] is True


def test_disabled_bridge_master_not_preselected():
    cfg = (FX / "hblink3_lz5pn.cfg").read_text() + BRIDGE.replace("ENABLED: True", "ENABLED: False")
    assert _items(analyze(cfg), "dmr.repeater_configurations.patterns")[0]["selected"] is False


# ------------------------------------------------------------------ scan
def test_scan_finds_hblink3_with_rules_and_unit(env):
    tmp, repo = env
    d = _hblink3(tmp)
    data = sm.scan(repo)
    assert len(data["installations"]) == 1
    i = data["installations"][0]
    assert i["flavor"] == "hblink3" and i["dir"] == str(d)
    assert i["rules"].endswith("rules.py") and i["analysis"]["bridges"] == 2
    assert [u["name"] for u in i["units"]] == ["hblink3.service"]
    assert data["loose_units"] == []


def test_scan_finds_adn_yaml(env):
    tmp, repo = env
    d = tmp / "root" / "opt" / "ADN-DMR-Peer-Server" / "config"
    d.mkdir(parents=True)
    (d / "adn.yaml").write_text((FX / "adn_sample.yaml").read_text())
    i = sm.scan(repo)["installations"][0]
    assert i["flavor"] == "adn" and i["label"] == "ADN DMR Peer Server"
    assert i["dir"].endswith("ADN-DMR-Peer-Server")


def test_scan_finds_freedmr_in_etc(env):
    tmp, repo = env
    d = tmp / "root" / "etc" / "freedmr"
    d.mkdir(parents=True)
    (d / "freedmr.cfg").write_text((FX / "freedmr_sample.cfg").read_text())
    i = sm.scan(repo)["installations"][0]
    assert i["flavor"] == "freedmr" and i["dir"] == str(d)


def test_scan_ignores_samples_unrelated_files_and_own_repo(env):
    tmp, repo = env
    d = tmp / "root" / "opt" / "HBlink3"
    d.mkdir(parents=True)
    (d / "hblink-SAMPLE.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text())
    (d / "other.cfg").write_text("[GLOBAL]\nFOO: 1\n")                   # no systems
    (tmp / "root" / "opt" / "nginx").mkdir()
    (tmp / "root" / "opt" / "nginx" / "site.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text())  # no hint in path
    assert sm.scan(repo)["installations"] == []


def test_scan_skips_repo_itself(env, monkeypatch):
    tmp, repo = env
    inside = tmp / "root" / "opt" / "hblink4"
    inside.mkdir(parents=True)
    (inside / "hblink.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text())
    assert sm.scan(inside)["installations"] == []


def test_scan_lists_loose_units(env):
    tmp, repo = env
    (tmp / "units").mkdir()
    (tmp / "units" / "adn_server.service").write_text("[Service]\nExecStart=/usr/bin/python3 /srv/x/adn_server.py\n")
    (tmp / "units" / "hblink4.service").write_text("[Service]\nExecStart=/opt/HBlink4/venv/bin/python run_hblink.py\n")
    (tmp / "units" / "nginx.service").write_text("[Service]\nExecStart=/usr/sbin/nginx\n")
    data = sm.scan(repo)
    assert [u["name"] for u in data["loose_units"]] == ["adn_server.service"]


def test_scan_two_installations_numbered(env, tmp_path):
    tmp, repo = env
    _hblink3(tmp, "HBlink3")
    _hblink3(tmp, "hblink3-test", unit=False)
    data = sm.scan(repo)
    assert len(data["installations"]) == 2
    txt = sm.render_list(data)
    assert "1) HBlink3" in txt and "2) HBlink3" in txt


# ------------------------------------------------------------------ preview / defaults
def test_preview_is_german_and_hides_passwords(env):
    tmp, repo = env
    _hblink3(tmp)
    txt = sm.render_preview(sm.scan(repo)["installations"][0])
    assert "s3cr37w0rd" not in txt and "bridge-geheim" not in txt
    assert "🔑 Zugang" in txt and "🧩 Muster" in txt and "⏭️ Nicht übernommen" in txt
    assert "FreeRadioID-GAST" in txt and "FreeRadioID aus" in txt
    assert "Talkgroups Zeitschlitz 2: 11, 9999" in txt
    assert "Konferenz-Brücken" in txt
    assert "Reporting socket" not in txt


def test_defaults_for_setup_questions(env):
    tmp, repo = env
    _hblink3(tmp)
    d = sm.defaults(sm.scan(repo)["installations"][0])
    assert d == {"dmr_port": 54000, "passphrase": "s3cr37w0rd", "ts1": "all", "ts2": "11, 9999"}


def test_warn_translation_falls_back_to_original():
    assert sm._de("something new", sm.WARN_DE) == "something new"
    assert sm._de("RADIO_ID missing – please enter it.", sm.WARN_DE) == "RADIO_ID fehlt – bitte eintragen."


# ------------------------------------------------------------------ finish
def _stored(repo):
    import sqlite3
    c = sqlite3.connect(str(repo / "dashboard" / "data" / "dashboard.db"))
    return {k: (json.loads(v), by) for k, v, by in c.execute("SELECT key, value, updated_by FROM settings")}


def test_finish_writes_settings_copy_and_record(env):
    tmp, repo = env
    d = _hblink3(tmp)
    inst = sm.scan(repo)["installations"][0]
    e = sm.finish(repo, inst, off=True)
    st = _stored(repo)
    assert st["dmr.repeater_configurations.patterns"][0][0]["name"] == "Migrated: BRIDGE-DL"
    assert st["dmr.repeater_configurations.patterns"][1] == "setup.sh (Migration)"
    assert st["dmr.openbridge_connections"][0][0]["name"] == "OBP-1"
    assert st["dmr.global.stream_hang_time"][0] == 5.0
    # asked by setup.sh itself -> not written here
    assert "dmr.global.port_ipv4" not in st and "dmr.repeater_configurations.default.passphrase" not in st
    copy = Path(e["copy"])
    assert (copy / "hblink.cfg").exists() and (copy / "rules.py").exists() and (copy / "hblink3.service").exists()
    assert stat.S_IMODE((copy / "hblink.cfg").stat().st_mode) == 0o600
    rec = sm.load_record(repo)
    assert rec["migrations"][0]["dir"] == str(d) and rec["migrations"][0]["cleaned"] is None
    assert stat.S_IMODE((repo / sm.RECORD).stat().st_mode) == 0o600
    # nothing of the old installation was touched
    assert (d / "hblink.cfg").exists() and (tmp / "units" / "hblink3.service").exists()


def test_finish_merges_with_existing_patterns(env):
    tmp, repo = env
    _hblink3(tmp)
    store = sm._settings_store(repo)
    store.update({}, {"dmr.repeater_configurations.patterns": [
        {"name": "Own", "match": {"ids": [1234567]}, "config": {"passphrase": "x"}}]}, "test")
    sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    names = [p["name"] for p in _stored(repo)["dmr.repeater_configurations.patterns"][0]]
    assert names == ["Own", "Migrated: BRIDGE-DL"]


def test_finish_twice_replaces_by_name(env):
    tmp, repo = env
    _hblink3(tmp)
    inst = sm.scan(repo)["installations"][0]
    sm.finish(repo, inst, off=False)
    sm.finish(repo, inst, off=False)
    assert len(_stored(repo)["dmr.repeater_configurations.patterns"][0]) == 1
    assert len(sm.load_record(repo)["migrations"]) == 2


def _fake_bin(tmp: Path, name: str) -> Path:
    b = tmp / "bin"
    b.mkdir(exist_ok=True)
    log = tmp / f"{name}.log"
    (b / name).write_text(f"#!/bin/sh\necho \"$@\" >> {log}\n"
                          "case \"$1\" in is-active) echo active;; is-enabled) echo enabled;; esac\nexit 0\n")
    (b / name).chmod(0o755)
    return log


def test_autostart_off_stops_and_disables_but_deletes_nothing(env, monkeypatch):
    tmp, repo = env
    d = _hblink3(tmp)
    log = _fake_bin(tmp, "systemctl")
    dlog = _fake_bin(tmp, "docker")
    monkeypatch.setenv("PATH", f"{tmp / 'bin'}:{os.environ['PATH']}")
    monkeypatch.delenv("N8_MIGRATE_NO_SYSTEMCTL")
    inst = sm.scan(repo)["installations"][0]
    assert inst["units"][0]["active"] == "active" and inst["units"][0]["enabled"] == "enabled"
    inst["containers"] = [{"name": "hblink3-old", "image": "x", "state": "running", "mounts": ""}]
    monkeypatch.delenv("N8_MIGRATE_NO_DOCKER")
    res = sm.autostart_off(inst)
    calls = log.read_text().splitlines()
    assert "stop hblink3.service" in calls and "disable hblink3.service" in calls
    assert not any(c.startswith(("mask", "rm")) for c in calls)
    assert "update --restart=no hblink3-old" in dlog.read_text() and "stop hblink3-old" in dlog.read_text()
    assert "rm" not in dlog.read_text().split()
    assert res[0] == {"unit": "hblink3.service", "stopped": True, "disabled": True}
    assert (d / "hblink.cfg").exists() and (tmp / "units" / "hblink3.service").exists()


def test_finish_without_autostart_off_leaves_units(env, monkeypatch):
    tmp, repo = env
    _hblink3(tmp)
    log = _fake_bin(tmp, "systemctl")
    monkeypatch.setenv("PATH", f"{tmp / 'bin'}:{os.environ['PATH']}")
    monkeypatch.delenv("N8_MIGRATE_NO_SYSTEMCTL")
    e = sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    assert e["autostart_off"] == []
    assert not any(c.startswith(("stop", "disable")) for c in log.read_text().splitlines())


def test_finish_rejects_invalid_import(env):
    tmp, repo = env
    _hblink3(tmp)
    inst = sm.scan(repo)["installations"][0]
    for it in inst["analysis"]["items"]:
        if it["key"] == "dmr.repeater_configurations.patterns":
            it["value"][0]["match"] = {}
    from hblink4.settings_db import SettingsError
    with pytest.raises(SettingsError):
        sm.finish(repo, inst, off=False)
    assert not (repo / sm.RECORD).exists()


# ------------------------------------------------------------------ status / cleanup
def test_status_lists_leftovers(env):
    tmp, repo = env
    d = _hblink3(tmp)
    assert sm.render_status(repo) == "Keine Migration aufgezeichnet."
    sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    txt = sm.render_status(repo)
    assert f"Altlast: Verzeichnis {d}" in txt and "Altlast: Dienst hblink3.service" in txt


def test_cleanup_needs_confirmation(env):
    tmp, repo = env
    d = _hblink3(tmp)
    sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    assert sm.cleanup(repo, inp=lambda _: "") == 1
    assert sm.cleanup(repo, inp=lambda _: "ja") == 1
    assert d.exists() and (tmp / "units" / "hblink3.service").exists()


def test_cleanup_removes_dir_and_unit_after_archive(env, capsys):
    tmp, repo = env
    d = _hblink3(tmp)
    sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    assert sm.cleanup(repo, inp=lambda _: "ENTFERNEN") == 0
    assert not d.exists() and not (tmp / "units" / "hblink3.service").exists()
    m = sm.load_record(repo)["migrations"][0]
    assert m["cleaned"] and Path(m["archive"]).exists()
    import tarfile
    names = tarfile.open(m["archive"]).getnames()
    assert any(n.endswith("hblink.cfg") for n in names) and any(n.endswith("hblink3.service") for n in names)
    assert (repo / "config" / "config.json").exists()
    assert "Bereinigt" in capsys.readouterr().out
    assert "bereinigt am" in sm.render_status(repo)
    assert sm.cleanup(repo, yes=True) == 0          # nothing left to do


def test_cleanup_refuses_when_hblink4_not_running(env, monkeypatch, tmp_path):
    tmp, repo = env
    d = _hblink3(tmp)
    sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    b = tmp / "bin2"
    b.mkdir()
    (b / "systemctl").write_text("#!/bin/sh\necho inactive\nexit 3\n")
    (b / "systemctl").chmod(0o755)
    monkeypatch.setenv("PATH", f"{b}:{os.environ['PATH']}")
    monkeypatch.delenv("N8_MIGRATE_NO_SYSTEMCTL")
    assert sm.cleanup(repo, yes=True) == 1
    assert d.exists()


def test_cleanup_force_ignores_running_check(env, monkeypatch):
    tmp, repo = env
    d = _hblink3(tmp, unit=False)
    sm.finish(repo, sm.scan(repo)["installations"][0], off=False)
    b = tmp / "bin3"
    b.mkdir()
    (b / "systemctl").write_text("#!/bin/sh\necho inactive\nexit 3\n")
    (b / "systemctl").chmod(0o755)
    monkeypatch.setenv("PATH", f"{b}:{os.environ['PATH']}")
    monkeypatch.delenv("N8_MIGRATE_NO_SYSTEMCTL")
    assert sm.cleanup(repo, yes=True, force=True) == 0
    assert not d.exists()


@pytest.mark.parametrize("path", ["/", "/etc", "/opt", "/home", "/home/pi", "/usr/local", "/var/lib", "relative/hblink",
                                  "/srv/webseite"])
def test_never_removes_system_dirs(path, tmp_path):
    assert sm._removable_dir(path, tmp_path) is False


def test_never_removes_repo_or_its_parents(tmp_path):
    repo = tmp_path / "opt" / "hblink-all" / "HBlink4"
    repo.mkdir(parents=True)
    assert sm._removable_dir(str(repo.parent), repo) is False
    assert sm._removable_dir(str(repo / "hblink3"), repo) is False
    assert sm._removable_dir(str(tmp_path / "opt" / "HBlink3"), repo) is True


def test_cleanup_only_files_when_dir_is_protected(env, monkeypatch):
    """Config directly in a home directory: only the old files go, never the home directory."""
    tmp, repo = env
    home = tmp / "root" / "home" / "pi"
    (home / "dmr").mkdir(parents=True)
    (home / "dmr" / "hblink.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text())
    inst = sm.scan(repo)["installations"][0]
    sm.finish(repo, inst, off=False)
    rec = sm.load_record(repo)
    rec["migrations"][0]["dir"] = "/home/pi"           # as on a real Pi
    sm._save_record(repo, rec)
    left = sm.leftovers(repo, rec["migrations"][0])
    assert left["dir"] == "" and left["files"] == [str(home / "dmr" / "hblink.cfg")]
    assert sm.cleanup(repo, yes=True) == 0
    assert not (home / "dmr" / "hblink.cfg").exists() and home.exists()


# ------------------------------------------------------------------ CLI / setup.sh
def _cli(*args, env=None):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "setup_migrate.py"), *args],
                          capture_output=True, text=True, timeout=60, env=env)


def test_cli_roundtrip(env):
    tmp, repo = env
    _hblink3(tmp)
    e = dict(os.environ)
    scan = _cli("scan", str(repo), env=e)
    assert scan.returncode == 0
    f = tmp / "scan.json"
    f.write_text(scan.stdout)
    assert _cli("count", str(f), env=e).stdout.strip() == "1"
    assert "1) HBlink3" in _cli("list", str(f), env=e).stdout
    assert "🔑 Zugang" in _cli("show", str(f), "1", env=e).stdout
    assert json.loads(_cli("defaults", str(f), "1", env=e).stdout)["dmr_port"] == 54000
    assert _cli("show", str(f), "2", env=e).returncode != 0
    fin = _cli("finish", str(repo), str(f), "1", "--autostart-off", env=e)
    assert fin.returncode == 0 and "Kopie der alten Konfiguration" in fin.stdout
    assert "Altlast" in _cli("status", str(repo), env=e).stdout
    assert _cli("bogus", env=e).returncode == 2


def test_setup_sh_has_migration_step():
    s = SETUP.read_text()
    assert 'STEPS=11' in s
    assert 'step "Vorhandene HBlink3-/FreeDMR-/ADN-Installationen"' in s
    assert "setup_migrate.py finish" in s and "--autostart-off" in s
    assert '"--cleanup"' in s and '"--migration-status"' in s
    # the old services go out of the autostart BEFORE the new ones start (DMR port)
    assert s.index("setup_migrate.py finish") < s.index("install_services.sh >")
    assert "migrate (false | true" in s
    assert subprocess.run(["bash", "-n", str(SETUP)]).returncode == 0


@pytest.mark.skipif(os.geteuid() != 0 or not (ROOT / "venv" / "bin" / "python").exists() and
                    not Path(sys.executable).parent.joinpath("pip").exists(), reason="needs root and a venv")
def test_setup_sh_unattended_migration_end_to_end(env, tmp_path):
    """setup.sh mit HB4_ANSWERS migrate=true in einer Kopie des Repos: Werte landen in der Datenbank."""
    tmp, _ = env
    _hblink3(tmp)
    target = tmp_path / "hb4"
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True).stdout.split()
    for f in files + ["scripts/setup_migrate.py", "scripts/setup.sh", "dashboard/converter.py"]:
        src = ROOT / f
        if src.is_file():
            (target / f).parent.mkdir(parents=True, exist_ok=True)
            (target / f).write_bytes(src.read_bytes())
            (target / f).chmod(src.stat().st_mode)
    (target / "venv").symlink_to(Path(sys.executable).resolve().parent.parent if not (ROOT / "venv").exists()
                                 else (ROOT / "venv").resolve())
    ans = tmp_path / "a.json"
    ans.write_text(json.dumps({"svc_user": "root", "admin_password": "geheim123", "migrate": True}))
    e = dict(os.environ, SKIP_APT="1", SKIP_SERVICES="1", SKIP_FIREWALL="1", HB4_ANSWERS=str(ans))
    r = subprocess.run([str(target / "scripts" / "setup.sh")], capture_output=True, text=True, timeout=600, env=e,
                       stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    st = _stored(target)
    assert st["dmr.global.port_ipv4"][0] == 54000
    assert st["dmr.repeater_configurations.default.passphrase"][0] == "s3cr37w0rd"
    assert st["dmr.repeater_configurations.default.slot2_talkgroups"][0] == [11, 9999]
    assert st["dmr.repeater_configurations.patterns"][0][0]["config"]["freeradioid"] is False
    assert "Schritt 4/11: Vorhandene HBlink3" in r.stdout


def test_scan_skips_other_hblink4_checkouts_and_test_fixtures(env):
    """Ein HBlink4-Checkout im Home-Verzeichnis (mit tests/fixtures/hblink3_*.cfg) ist keine Altinstallation."""
    tmp, repo = env
    other = tmp / "root" / "home" / "user" / "HBlink4-FreeRadioID"
    (other / "tests" / "fixtures").mkdir(parents=True)
    (other / "run_hblink.py").write_text("")
    (other / "tests" / "fixtures" / "hblink3_lz5pn.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text())
    fx = tmp / "root" / "opt" / "dmr-tools" / "tests"
    fx.mkdir(parents=True)
    (fx / "hblink.cfg").write_text((FX / "hblink3_lz5pn.cfg").read_text())
    assert sm.scan(repo)["installations"] == []
