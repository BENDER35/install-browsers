#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
install_browsers.py
- Pregunta qué navegadores instalar.
- Si se seleccionan, los descarga e instala.
- Si no se selecciona ninguno, pregunta si se quiere instalar la firma digital:
  1) en todos los navegadores detectados
  2) solo en el navegador ya instalado (seleccionable)
  3) seleccionar un archivo de certificado digital para instalar
Funciona en Linux (Debian/Ubuntu). Requiere sudo para instalar paquetes/certificados.
"""

import os
import sys
import shutil
import subprocess
import glob
import getpass

BROWSERS = {
    "chrome": {
        "name": "Google Chrome",
        "check": ["google-chrome", "google-chrome-stable"],
        "deb_url": "https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb",
        "deb_name": "google-chrome.deb",
        "pkg": "google-chrome-stable",
    },
    "firefox": {
        "name": "Mozilla Firefox",
        "check": ["firefox"],
        "apt_pkg": "firefox",
        "snap": "firefox",
    },
    "edge": {
        "name": "Microsoft Edge",
        "check": ["microsoft-edge", "microsoft-edge-stable"],
        "deb_url": "https://packages.microsoft.com/repos/edge/pool/main/m/microsoft-edge-stable/microsoft-edge-stable_125.0.2535.51-1_amd64.deb",
        "deb_name": "microsoft-edge.deb",
        "pkg": "microsoft-edge-stable",
        "fallback_apt": True,
    },
    "brave": {
        "name": "Brave",
        "check": ["brave-browser", "brave-browser-stable"],
        "apt_setup": [
            ["sudo", "apt-get", "install", "-y", "curl"],
            ["sudo", "curl", "-fsSLo", "/usr/share/keyrings/brave-browser-archive-keyring.gpg",
             "https://brave-browser-apt-release.s3.brave.com/brave-browser-archive-keyring.gpg"],
        ],
        "apt_repo": "deb [signed-by=/usr/share/keyrings/brave-browser-archive-keyring.gpg] https://brave-browser-apt-release.s3.brave.com/ stable main",
        "apt_repo_file": "/etc/apt/sources.list.d/brave-browser-release.list",
        "apt_pkg": "brave-browser",
    },
    "chromium": {
        "name": "Chromium",
        "check": ["chromium-browser", "chromium"],
        "apt_pkg": "chromium-browser",
        "snap": "chromium",
    },
}


def run(cmd, check=True, **kw):
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, check=check, **kw)


def which_any(names):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    return None


def detect_browsers():
    found = []
    for key, info in BROWSERS.items():
        path = which_any(info["check"])
        if path:
            found.append((key, info["name"], path))
    # also detect firefox snap/profile presence
    if not any(k == "firefox" for k, _, _ in found):
        if os.path.isdir(os.path.expanduser("~/.mozilla/firefox")) or os.path.isdir("/snap/firefox"):
            found.append(("firefox", "Mozilla Firefox (perfil detectado)", "profile-only"))
    return found


def prompt_browsers():
    print("=" * 60)
    print("  INSTALADOR DE NAVEGADORES / BROWSER INSTALLER")
    print("=" * 60)
    print("Navegadores disponibles / Available browsers:")
    for k, v in BROWSERS.items():
        print(f"  - {k}: {v['name']}")
    print()
    raw = input("¿Qué navegadores quieres instalar? (separados por coma, vacío = ninguno)\n"
                "Which browsers do you want to install? (comma-separated, empty = none): ").strip()
    if not raw:
        return []
    selected = []
    for part in raw.split(","):
        p = part.strip().lower()
        if p in BROWSERS:
            selected.append(p)
        elif p:
            print(f"  [!] Navegador no reconocido / Unknown browser: {p} (se omite / skipped)")
    return selected


def install_browser(key):
    info = BROWSERS[key]
    print(f"\n--- Instalando / Installing: {info['name']} ---")
    existing = which_any(info["check"])
    if existing:
        print(f"  [=] {info['name']} ya está instalado en {existing}. Saltando descarga.")
        return True

    # Brave special repo setup
    if "apt_repo" in info:
        try:
            for cmd in info.get("apt_setup", []):
                run(cmd)
            repo_line = info["apt_repo"]
            repo_file = info["apt_repo_file"]
            run(["sudo", "bash", "-c", f"echo '{repo_line}' > {repo_file}"])
            run(["sudo", "apt-get", "update"])
            run(["sudo", "apt-get", "install", "-y", info["apt_pkg"]])
            return True
        except subprocess.CalledProcessError as e:
            print(f"  [!] Error instalando {info['name']}: {e}")
            return False

    # DEB url install
    if "deb_url" in info:
        deb = f"/tmp/{info['deb_name']}"
        try:
            run(["wget", "-O", deb, info["deb_url"]])
            res = subprocess.run(["sudo", "dpkg", "-i", deb], check=False)
            if res.returncode != 0:
                run(["sudo", "apt-get", "install", "-f", "-y"])
            if os.path.exists(deb):
                os.remove(deb)
            return True
        except subprocess.CalledProcessError as e:
            print(f"  [!] Error instalando {info['name']}: {e}")
            # fallback apt
            if info.get("fallback_apt") and info.get("apt_pkg"):
                try:
                    run(["sudo", "apt-get", "update"])
                    run(["sudo", "apt-get", "install", "-y", info["apt_pkg"]])
                    return True
                except Exception:
                    pass
            return False

    # APT package
    if "apt_pkg" in info:
        try:
            run(["sudo", "apt-get", "update"], check=False)
            run(["sudo", "apt-get", "install", "-y", info["apt_pkg"]])
            return True
        except subprocess.CalledProcessError:
            if "snap" in info and shutil.which("snap"):
                try:
                    run(["sudo", "snap", "install", info["snap"]])
                    return True
                except Exception as e:
                    print(f"  [!] Error instalando {info['name']}: {e}")
                    return False
            return False
    return False


def ensure_certutil():
    if shutil.which("certutil"):
        return True
    print("Instalando libnss3-tools (certutil) para importar certificados en Firefox/Chrome...")
    try:
        run(["sudo", "apt-get", "update"], check=False)
        run(["sudo", "apt-get", "install", "-y", "libnss3-tools"])
        return shutil.which("certutil") is not None
    except Exception as e:
        print(f"  [!] No se pudo instalar certutil: {e}")
        return False


def firefox_profiles():
    base = os.path.expanduser("~/.mozilla/firefox")
    profiles = []
    if os.path.isdir(base):
        for p in glob.glob(os.path.join(base, "*.default*")) + glob.glob(os.path.join(base, "*default-release*")):
            if os.path.isdir(p):
                profiles.append(p)
        # also read profiles.ini
        ini = os.path.join(base, "profiles.ini")
        if os.path.exists(ini):
            with open(ini, "r", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if line.lower().startswith("path="):
                        path = line.split("=", 1)[1].strip()
                        full = path if os.path.isabs(path) else os.path.join(base, path)
                        if os.path.isdir(full) and full not in profiles:
                            profiles.append(full)
    # snap firefox
    snap_base = os.path.expanduser("~/snap/firefox/common/.mozilla/firefox")
    if os.path.isdir(snap_base):
        for p in glob.glob(os.path.join(snap_base, "*.default*")):
            if os.path.isdir(p) and p not in profiles:
                profiles.append(p)
    return profiles


def chrome_nss_dbs():
    dbs = []
    for d in ["~/.pki/nssdb", "~/snap/chromium/current/.pki/nssdb"]:
        p = os.path.expanduser(d)
        if os.path.isdir(p):
            dbs.append(p)
    # ensure default exists
    default = os.path.expanduser("~/.pki/nssdb")
    if not os.path.isdir(default):
        os.makedirs(default, exist_ok=True)
        if shutil.which("certutil"):
            subprocess.run(["certutil", "-d", f"sql:{default}", "-N", "--empty-password"], check=False)
        dbs.append(default)
    return list(dict.fromkeys(dbs))


def import_cert_to_nss_db(cert_path, db_path, name):
    if not shutil.which("certutil"):
        print("  [!] certutil no disponible, no se puede importar en NSS.")
        return False
    ext = os.path.splitext(cert_path)[1].lower()
    try:
        if ext in (".p12", ".pfx"):
            password = getpass.getpass(f"Contraseña del certificado {os.path.basename(cert_path)} (enter si ninguna): ")
            pk12_cmd = ["pk12util", "-d", f"sql:{db_path}", "-i", cert_path]
            # pk12util reads password interactively; use expect-like via env not portable.
            # Use certutil for certs; for p12 prefer pk12util.
            print("  Importando PKCS#12 (puede pedir contraseña)...")
            r = subprocess.run(pk12_cmd, check=False)
            return r.returncode == 0
        else:
            # .cer/.crt/.pem/.der
            run(["certutil", "-d", f"sql:{db_path}", "-A", "-t", "CT,C,C", "-n", name, "-i", cert_path], check=False)
            return True
    except Exception as e:
        print(f"  [!] Error importando en {db_path}: {e}")
        return False


def install_cert_system(cert_path):
    ext = os.path.splitext(cert_path)[1].lower()
    name = os.path.basename(cert_path)
    try:
        if ext in (".crt", ".pem", ".cer"):
            dest = f"/usr/local/share/ca-certificates/{os.path.splitext(name)[0]}.crt"
            run(["sudo", "cp", cert_path, dest])
            run(["sudo", "update-ca-certificates"], check=False)
            print(f"  [+] Certificado instalado en sistema: {dest}")
            return True
        else:
            print("  [i] El certificado no es .crt/.pem; se importará en almacenes NSS de navegadores.")
            return False
    except Exception as e:
        print(f"  [!] No se pudo instalar en sistema: {e}")
        return False


def install_certificate_in_targets(cert_path, targets):
    if not os.path.isfile(cert_path):
        print(f"  [!] Archivo no encontrado: {cert_path}")
        return
    cert_path = os.path.abspath(cert_path)
    name = os.path.splitext(os.path.basename(cert_path))[0]
    print(f"\nInstalando certificado: {cert_path}")
    install_cert_system(cert_path)
    ensure_certutil()

    # Firefox profiles
    if "firefox" in targets or "all" in targets:
        profiles = firefox_profiles()
        if profiles:
            for prof in profiles:
                print(f"  -> Firefox perfil: {prof}")
                import_cert_to_nss_db(cert_path, prof, name)
        else:
            print("  [i] No se detectaron perfiles de Firefox.")

    # Chromium/Chrome/Brave/Edge NSS DB
    chromium_like = {"chrome", "chromium", "brave", "edge", "all"}
    if targets & chromium_like:
        for db in chrome_nss_dbs():
            print(f"  -> NSS DB (Chrome/Chromium/Brave/Edge): {db}")
            import_cert_to_nss_db(cert_path, db, name)

    print("[+] Proceso de instalación de certificado finalizado.")


def prompt_signature_flow():
    detected = detect_browsers()
    print("\n--- Configuración de firma digital / Digital signature setup ---")
    if detected:
        print("Navegadores detectados / Detected browsers:")
        for k, name, path in detected:
            print(f"  - {name} ({k}) [{path}]")
    else:
        print("No se detectaron navegadores instalados / No installed browsers detected.")

    print()
    print("Opciones / Options:")
    print("  1) Instalar la firma digital en TODOS los navegadores detectados")
    print("  2) Instalar la firma digital solo en un navegador ya instalado")
    print("  3) Seleccionar un archivo de certificado digital (e indicar dónde instalarlo)")
    print("  4) Salir / Exit")
    choice = input("Selecciona una opción (1-4): ").strip()

    if choice == "4":
        print("Saliendo sin cambios.")
        return

    cert_path = input("Ruta al archivo de certificado (.p12/.pfx/.cer/.crt/.pem): ").strip()
    cert_path = os.path.expanduser(cert_path.strip('"').strip("'"))
    if not os.path.isfile(cert_path):
        print(f"  [!] No existe el archivo: {cert_path}")
        return

    if choice == "1":
        targets = {"all"}
        if not detected:
            targets = {"all"}  # still try common locations
        install_certificate_in_targets(cert_path, targets)
    elif choice == "2":
        if not detected:
            print("  [!] No hay navegadores detectados. Usa la opción 1 o instala un navegador primero.")
            return
        print("Elige navegador:")
        for i, (k, name, path) in enumerate(detected, 1):
            print(f"  {i}) {name} ({k})")
        sel = input("Número: ").strip()
        try:
            idx = int(sel) - 1
            k = detected[idx][0]
        except Exception:
            print("Selección inválida.")
            return
        targets = {k}
        # map to nss family
        if k in ("chrome", "chromium", "brave", "edge"):
            targets = {k}
        install_certificate_in_targets(cert_path, targets)
    elif choice == "3":
        print("¿Dónde instalar el certificado?")
        print("  a) Todos los navegadores detectados")
        print("  b) Un navegador específico")
        print("  c) Solo almacén del sistema (CA)")
        sub = input("Selecciona (a/b/c): ").strip().lower()
        if sub == "a":
            install_certificate_in_targets(cert_path, {"all"})
        elif sub == "b":
            if not detected:
                print("No hay navegadores detectados.")
                return
            for i, (k, name, path) in enumerate(detected, 1):
                print(f"  {i}) {name} ({k})")
            sel = input("Número: ").strip()
            try:
                k = detected[int(sel) - 1][0]
                install_certificate_in_targets(cert_path, {k})
            except Exception:
                print("Selección inválida.")
        elif sub == "c":
            install_cert_system(cert_path)
        else:
            print("Selección inválida.")
    else:
        print("Opción inválida.")


def main():
    selected = prompt_browsers()
    if selected:
        print(f"\nNavegadores seleccionados: {', '.join(selected)}")
        for b in selected:
            install_browser(b)
        print("\nInstalación de navegadores finalizada.")
        # After installing, still offer cert install
        ans = input("\n¿Quieres configurar ahora una firma digital/certificado? (s/n): ").strip().lower()
        if ans in ("s", "si", "y", "yes"):
            prompt_signature_flow()
    else:
        print("\nNo se seleccionó ningún navegador.")
        prompt_signature_flow()

    print("\nListo. / Done.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelado por el usuario.")
        sys.exit(1)
