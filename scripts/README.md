# HBlink4 Scripts

## setup.sh / setup_restore.py

`sudo ./scripts/setup.sh` starts with the choice between a new configuration and
restoring an existing full backup. The restore path validates the archive and
asks for `RESTORE` before preparing the target. On a fresh target it installs
stopped units and the isolated restore helper; after success the worker starts
and enables the cloned services. Existing installations keep their service
account and use the normal recovery backup/rollback. A failed fresh restore
leaves its bootstrap stopped and disabled.

Encrypted `.tar.gz.age` archives are accepted too; setup asks for the separate
recovery key before validating or changing the target. With `SKIP_APT=1`, install `age` first.
Different Python minors (3.9+) are supported: before stopping services, the worker
compiles the restored program and builds/installs the saved application pins in a
test environment. Bootstrap tools use target-compatible versions. Prepared wheels
are reused for the final venv; incompatible code/packages abort before replacement.

See **[Initial setup](../docs/de/installation.md#vorhandenes-backup-beim-initial-setup-einspielen)**.
The archive should be outside the checkout. `SKIP_SERVICES=1` is incompatible
with restore; `SKIP_APT=1` requires Python/venv/git and any needed certbot already installed.

## setup_migrate.py – taking over HBlink3 / FreeDMR / ADN

Step 4 of `setup.sh` calls `setup_migrate.py scan` to find old HBlink3, FreeDMR and ADN installations
(config, `rules.py`, systemd units, Docker containers), shows a German preview (`show`) and, after the
summary, `finish` writes the remaining settings into the settings database, keeps a copy of the old
files under `dashboard/data/migration/` and, with `--autostart-off`, stops and disables the old units
(nothing is deleted). Bridges/peers with fixed IDs become patterns with FreeRadioID off, so they do not
end up as FreeRadioID guests. Later, `sudo ./scripts/setup.sh --cleanup` removes the old installation
after confirmation (`ENTFERNEN`) and a tar.gz of its configuration; `--migration-status` shows what is left.
See **[Installation](../docs/de/installation.md#vorhandene-hblink3--freedmr--oder-adn-installation-übernehmen-seit-1320)**.

## install_autobackup.sh

`sudo ./scripts/install_autobackup.sh` prepares age/rclone, refreshes the isolated
restore helper and creates a private identity outside the installation/data tree.
It preserves existing keys, does not restart HBlink4 and does not contact a destination.
With `SKIP_APT=1`, age/age-keygen/rclone must already be installed.
Then export the recovery key and configure SFTP/Google Drive under Admin → Backup.
See **[AutoBackup](../docs/de/autobackup.md)** for OAuth, SSH host keys and recovery.

## install_services.sh

Installs the systemd unit files with your user, group and paths filled in.

```bash
sudo ./scripts/install_services.sh
```

Documented in **[SYSTEMD.md](../SYSTEMD.md)**, which is the reference for
systemd deployment.

`ENABLE_SERVICES=0 START_SERVICES=0` installs the units without enabling or
starting them. Initial setup uses these switches while preparing a fresh restore.

## e2e_openbridge.py, e2e_daprs.py

End-to-end checks against a real HBlink4 on localhost (no network needed):

```bash
python3 scripts/e2e_openbridge.py   # OpenBridge trunks, transit, echo guard
python3 scripts/e2e_daprs.py        # DAPRS: GPS in a voice call and as an NMEA data call reach the dashboard
```
