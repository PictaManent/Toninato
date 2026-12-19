#!/usr/bin/env python3
"""
Deploy del tema Toninato via FTP.

    python deploy.py                 # pubblica il tema sullo stage
    python deploy.py --dry-run       # mostra cosa cambierebbe, senza toccare niente
    python deploy.py --full          # ricarica tutti i file, non solo quelli cambiati

    python deploy.py produzione --dry-run   # le stesse opzioni valgono per il sito online
    python deploy.py produzione             # chiede di scrivere "produzione" per confermare
    python deploy.py produzione -y          # pubblica online senza chiedere conferma

Senza destinazione pubblica sempre sullo stage. In produzione si ferma se il tema ha modifiche
non committate (--non-committate per pubblicarle lo stesso).

Carica SOLO la cartella theme/ dentro la cartella del tema sul server e non
tocca nient'altro. Carica solo i file modificati: l'elenco di quelli già
pubblicati sta nel file .deploy-manifest.json nella cartella remota del tema.

Credenziali FTP, in ordine di priorità:
  1. variabili DEPLOY_<TARGET>_FTP_HOST / _FTP_USER / _FTP_PASS (anche nel file .env)
  2. il sito di FileZilla indicato da DEPLOY_<TARGET>_FTP_SITE
"""

import argparse
import base64
import ftplib
import hashlib
import io
import json
import os
import posixpath
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THEME_DIR = ROOT / "theme"
MANIFEST = ".deploy-manifest.json"
IGNORE = {".DS_Store", "Thumbs.db", "desktop.ini", MANIFEST}

# Destinazioni. "allowed_base" è il recinto: il percorso remoto DEVE stare qui dentro.
TARGETS = {
    "stage": {
        "label": "Stage (demosocialone.it/toninato4)",
        "url": "https://www.demosocialone.it/toninato4/",
        "remote_path": "/www.demosocialone.it/toninato4/wp-content/themes/toninato",
        "allowed_base": "/www.demosocialone.it/toninato4/wp-content/themes/",
        "ftp_site": "Demosocialone.it",
    },
    "produzione": {
        "label": "PRODUZIONE - sito online (avvocatostefaniatoninato.it)",
        "url": "https://www.avvocatostefaniatoninato.it/",
        "remote_path": "/www.avvocatostefaniatoninato.it/wp-content/themes/toninato",
        "allowed_base": "/www.avvocatostefaniatoninato.it/wp-content/themes/",
        "ftp_site": "Demosocialone.it",  # stesso accesso FTP dello stage
        "live": True,
    },
}


# --------------------------------------------------------------------------- #
# Utilità
# --------------------------------------------------------------------------- #

def die(msg):
    print(f"\n✖ {msg}")
    sys.exit(1)


def load_env():
    env = {}
    path = ROOT / ".env"
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k.startswith("DEPLOY_")})
    return env


def filezilla_site(name):
    appdata = os.environ.get("APPDATA") or str(Path.home() / ".config")
    xml = Path(appdata) / "FileZilla" / "sitemanager.xml"
    if not xml.is_file():
        return None
    for s in ET.parse(xml).iter("Server"):
        if (s.findtext("Name") or "").strip().lower() == name.lower():
            p = s.find("Pass")
            pw = p.text if p is not None else ""
            if p is not None and p.get("encoding") == "base64":
                pw = base64.b64decode(pw).decode("utf-8")
            if (s.findtext("Protocol") or "0") != "0":
                die(f"Il sito FileZilla '{name}' non usa FTP semplice: non supportato.")
            return {
                "host": s.findtext("Host"),
                "port": int(s.findtext("Port") or 21),
                "user": s.findtext("User"),
                "pass": pw,
            }
    return None


def credentials(target_name, target, env):
    key = f"DEPLOY_{target_name.upper()}_"
    if env.get(key + "FTP_HOST"):
        return {
            "host": env[key + "FTP_HOST"],
            "port": int(env.get(key + "FTP_PORT", 21)),
            "user": env.get(key + "FTP_USER", ""),
            "pass": env.get(key + "FTP_PASS", ""),
        }
    site = env.get(key + "FTP_SITE", target["ftp_site"])
    creds = filezilla_site(site)
    if not creds:
        die(
            f"Credenziali FTP non trovate: né {key}FTP_HOST nel .env, "
            f"né il sito '{site}' in FileZilla."
        )
    return creds


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def local_files():
    files = {}
    for p in sorted(THEME_DIR.rglob("*")):
        if p.is_file() and p.name not in IGNORE:
            rel = p.relative_to(THEME_DIR).as_posix()
            files[rel] = sha1(p)
    return files


def theme_version():
    for line in (THEME_DIR / "style.css").read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("version:"):
            return line.split(":", 1)[1].strip()
    return "?"


def git_dirty():
    try:
        out = subprocess.run(
            ["git", "status", "--porcelain", "--", "theme"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        return out
    except (OSError, subprocess.CalledProcessError):
        return ""


def check_site(url):
    """Dopo il deploy: True se la home risponde 200 senza errori di WordPress."""
    req = urllib.request.Request(f"{url}?nc={int(time.time())}", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=40) as res:
            body = res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        print(f"\n✖ ATTENZIONE: {url} risponde {e.code}. Controllare subito il sito.")
        return False
    except OSError as e:
        print(f"\n✖ ATTENZIONE: {url} non risponde ({e}). Controllare subito il sito.")
        return False
    if "Fatal error" in body or "errore critico" in body:
        print(f"\n✖ ATTENZIONE: {url} mostra un errore di WordPress. Controllare subito il sito.")
        return False
    print("✔ La home risponde correttamente.")
    return True


# --------------------------------------------------------------------------- #
# FTP
# --------------------------------------------------------------------------- #

class Remote:
    def __init__(self, creds, base, allowed_base, dry_run):
        self.base = base.rstrip("/")
        self.allowed = allowed_base.rstrip("/") + "/"
        self.dry = dry_run
        self.made = set()
        if not (self.base + "/").startswith(self.allowed) or ".." in self.base:
            die(f"Percorso remoto {self.base} fuori dal recinto {self.allowed}")
        self.ftp = ftplib.FTP()
        self.ftp.connect(creds["host"], creds["port"], timeout=60)
        self.ftp.login(creds["user"], creds["pass"])
        self.ftp.set_pasv(True)

    def path(self, rel):
        full = posixpath.normpath(posixpath.join(self.base, rel))
        if not full.startswith(self.base + "/"):
            die(f"Percorso non consentito: {full}")
        return full

    def exists_dir(self, path):
        cur = self.ftp.pwd()
        try:
            self.ftp.cwd(path)
            return True
        except ftplib.error_perm:
            return False
        finally:
            self.ftp.cwd(cur)

    def ensure_dir(self, path):
        if path in self.made:
            return
        inside = (path + "/").startswith(self.allowed) and (path + "/") != self.allowed
        if not inside:
            # sopra il recinto non si crea niente: la cartella deve esistere già
            if not self.exists_dir(path):
                die(f"La cartella {path} non esiste sul server.")
        elif not self.exists_dir(path):
            self.ensure_dir(posixpath.dirname(path))
            if not self.dry:
                self.ftp.mkd(path)
        self.made.add(path)

    def list_files(self, sub=""):
        """Elenco (percorsi relativi) di tutti i file presenti nella cartella remota del tema."""
        found = []
        folder = posixpath.join(self.base, sub) if sub else self.base
        try:
            entries = list(self.ftp.mlsd(folder, facts=["type"]))
        except ftplib.error_perm:
            return None  # server senza MLSD: controllo non disponibile
        for name, facts in entries:
            if name in (".", ".."):
                continue
            rel = posixpath.join(sub, name) if sub else name
            kind = facts.get("type", "")
            if kind == "dir":
                inner = self.list_files(rel)
                if inner is None:
                    return None
                found += inner
            elif kind == "file":
                found.append(rel)
        return found

    def read_manifest(self):
        buf = io.BytesIO()
        try:
            self.ftp.retrbinary("RETR " + self.path(MANIFEST), buf.write)
            return json.loads(buf.getvalue().decode("utf-8"))
        except (ftplib.error_perm, ValueError):
            return {}

    def write_manifest(self, data):
        if self.dry:
            return
        payload = json.dumps(data, indent=1, sort_keys=True).encode("utf-8")
        self.ftp.storbinary("STOR " + self.path(MANIFEST), io.BytesIO(payload))

    def upload(self, rel):
        target = self.path(rel)
        self.ensure_dir(posixpath.dirname(target))
        if not self.dry:
            with open(THEME_DIR / rel, "rb") as fh:
                self.ftp.storbinary("STOR " + target, fh)

    def delete(self, rel):
        if not self.dry:
            try:
                self.ftp.delete(self.path(rel))
            except ftplib.error_perm:
                pass

    def close(self):
        try:
            self.ftp.quit()
        except Exception:
            self.ftp.close()


# --------------------------------------------------------------------------- #

def main():
    ap = argparse.ArgumentParser(description="Deploy del tema Toninato via FTP.")
    ap.add_argument("target", nargs="?", default="stage", choices=sorted(TARGETS))
    ap.add_argument("--dry-run", action="store_true", help="mostra le modifiche senza caricare niente")
    ap.add_argument("--full", action="store_true", help="ricarica tutti i file")
    ap.add_argument("-y", "--yes", action="store_true", help="non chiedere conferma")
    ap.add_argument("--non-committate", action="store_true", help="in produzione, pubblica anche modifiche non committate")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    target = TARGETS[args.target]
    env = load_env()
    remote_path = env.get(f"DEPLOY_{args.target.upper()}_PATH", target["remote_path"])

    print(f"→ Destinazione: {target['label']}")
    print(f"  Cartella remota: {remote_path}")
    print(f"  Versione tema: {theme_version()}")
    if args.dry_run:
        print("  Modalità prova: non verrà caricato niente.")

    dirty = git_dirty()
    if dirty:
        print("\n⚠ Ci sono modifiche al tema non ancora committate:")
        print("  " + dirty.replace("\n", "\n  "))
        if target.get("live") and not args.dry_run and not args.non_committate:
            die("In produzione si pubblica solo ciò che è committato. Fai il commit, oppure aggiungi --non-committate.")

    files = local_files()
    remote = Remote(credentials(args.target, target, env), remote_path, target["allowed_base"], args.dry_run)

    try:
        if not remote.exists_dir(remote.base):
            print("\nLa cartella del tema non esiste ancora sul server: verrà creata.")

        old = {} if args.full else remote.read_manifest()
        changed = [f for f, h in files.items() if old.get(f) != h]
        removed = [f for f in old if f not in files]

        print(f"\nFile locali: {len(files)} · da caricare: {len(changed)} · da eliminare: {len(removed)}")
        for f in changed:
            print(f"  + {f}")
        for f in removed:
            print(f"  - {f}")

        # File sul server che non esistono in locale e che il deploy non conosce
        # (per esempio caricati prima che esistesse il manifest): non vengono mai
        # cancellati in automatico, ma possono sostituire i template del tema.
        on_server = remote.list_files() if remote.exists_dir(remote.base) else []
        if on_server is None:
            print("\n(il server non supporta MLSD: controllo dei file estranei saltato)")
        else:
            extra = sorted(f for f in on_server if f not in files and f not in removed and f != MANIFEST)
            if extra:
                print(f"\n⚠ File sul server che non esistono in locale ({len(extra)}), non toccati dal deploy:")
                for f in extra:
                    print(f"  ? {f}")
                print("  Se non servono vanno cancellati a mano: WordPress potrebbe usarli al posto dei template del tema.")

        if not changed and not removed:
            print(f"\n✔ Niente da pubblicare: {args.target} è già aggiornato.")
            return

        if args.dry_run:
            print("\n(prova terminata, nessuna modifica fatta)")
            return

        if not args.yes:
            if target.get("live"):
                ok = input('\nStai per modificare il SITO ONLINE. Scrivi "produzione" per continuare: ').strip().lower() == "produzione"
            else:
                ok = input("\nProcedo con il deploy? [s/N] ").strip().lower() in ("s", "si", "sì", "y", "yes")
            if not ok:
                print("Annullato.")
                return

        for i, f in enumerate(changed, 1):
            print(f"  [{i}/{len(changed)}] {f}")
            remote.upload(f)
        for f in removed:
            print(f"  eliminato {f}")
            remote.delete(f)

        remote.write_manifest(files)
        print(f"\n✔ Deploy completato: {target['url']}")
        if not check_site(target["url"]):
            sys.exit(1)
    finally:
        remote.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrotto.")
        sys.exit(130)
    except (ftplib.all_errors) as e:
        die(f"Errore FTP: {e}")
