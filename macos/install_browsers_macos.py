#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
install_browsers_macos.py
macOS version: install browsers and import digital certificates.
- Asks which browsers to install (chrome, firefox, edge, brave, chromium).
- Downloads .dmg/.pkg and opens/installs.
- If none selected: asks to install digital certificate in all detected browsers / one / selected file.
"""

import os, sys, shutil, subprocess, glob, getpass, tempfile

BROWSERS = {
    "chrome": {"name":"Google Chrome", "url":"https://dl.google.com/chrome/mac/universal/stable/GGRO/googlechrome.dmg", "app":"/Applications/Google Chrome.app"},
    "firefox": {"name":"Mozilla Firefox", "url":"https://download.mozilla.org/?product=firefox-latest-ssl&os=osx&lang=es-ES", "app":"/Applications/Firefox.app"},
    "edge": {"name":"Microsoft Edge", "url":"https://go.microsoft.com/fwlink/?linkid=2093504", "app":"/Applications/Microsoft Edge.app"},
    "brave": {"name":"Brave", "url":"https://laptop-updates.brave.com/latest/osx", "app":"/Applications/Brave Browser.app"},
    "chromium": {"name":"Chromium", "url":"https://download-chromium.appspot.com/dl/Mac?type=snapshots", "app":"/Applications/Chromium.app"},
}

def run(cmd, check=True, **kw):
    print("$ " + " ".join(cmd))
    return subprocess.run(cmd, check=check, **kw)

def detect_browsers():
    found = []
    for k,v in BROWSERS.items():
        if os.path.isdir(v["app"]):
            found.append((k,v["name"],v["app"]))
    # firefox profile presence
    ff = os.path.expanduser("~/Library/Application Support/Firefox/Profiles")
    if os.path.isdir(ff) and not any(k=='firefox' for k,_,_ in found):
        found.append(("firefox","Mozilla Firefox (perfil detectado)",ff))
    return found

def install_browser(key):
    b=BROWSERS[key]
    print(f"\n--- Instalando {b['name']} ---")
    if os.path.isdir(b["app"]):
        print(f"  [=] Ya instalado: {b['app']}")
        return
    tmp = os.path.join(tempfile.gettempdir(), f"{key}_installer")
    url=b["url"]
    try:
        # download
        if key == "chromium":
            zip_path = tmp + ".zip"
            run(["curl","-L","-o",zip_path,url])
            run(["unzip","-o",zip_path,"-d",tmp])
            # move Chromium.app
            for app in glob.glob(os.path.join(tmp,"**","Chromium.app"), recursive=True):
                run(["cp","-R",app,"/Applications/"])
                break
        else:
            dmg = tmp + ".dmg"
            run(["curl","-L","-o",dmg,url])
            mount = subprocess.run(["hdiutil","attach",dmg,"-nobrowse","-quiet"], capture_output=True, text=True)
            # find .app or .pkg
            vol = None
            for line in (mount.stdout or "").splitlines():
                parts=line.split("\t")
                if len(parts) >= 3 and "/Volumes/" in parts[-1]:
                    vol = parts[-1].strip()
            if not vol:
                # try common
                vols = glob.glob("/Volumes/*")
                vol = vols[-1] if vols else None
            if vol:
                apps = glob.glob(os.path.join(vol,"*.app"))
                pkgs = glob.glob(os.path.join(vol,"*.pkg"))
                if pkgs:
                    run(["sudo","installer","-pkg",pkgs[0],"-target","/"])
                elif apps:
                    run(["cp","-R",apps[0],"/Applications/"])
                run(["hdiutil","detach",vol,"-quiet"], check=False)
            if os.path.exists(dmg): os.remove(dmg)
        print(f"[OK] {b['name']} instalado.")
    except Exception as e:
        print(f"[!] Error instalando {b['name']}: {e}")

def firefox_profiles():
    base = os.path.expanduser("~/Library/Application Support/Firefox/Profiles")
    profs=[]
    if os.path.isdir(base):
        for p in glob.glob(os.path.join(base,"*")):
            if os.path.isdir(p): profs.append(p)
    # also profiles.ini
    ini = os.path.expanduser("~/Library/Application Support/Firefox/profiles.ini")
    if os.path.exists(ini):
        base2 = os.path.dirname(ini)
        for line in open(ini,errors='ignore'):
            line=line.strip()
            if line.lower().startswith('path='):
                path=line.split('=',1)[1].strip()
                full = path if os.path.isabs(path) else os.path.join(base2,path)
                if os.path.isdir(full) and full not in profs: profs.append(full)
    return profs

def ensure_certutil():
    if shutil.which("certutil"): return True
    # try brew
    if shutil.which("brew"):
        try:
            run(["brew","install","nss"], check=False)
            return shutil.which("certutil") is not None
        except Exception: pass
    print("[!] certutil (nss) no encontrado. Instala con: brew install nss")
    return False

def import_cert_macos_keychain(cert_path):
    ext=os.path.splitext(cert_path)[1].lower()
    if ext in ('.p12','.pfx'):
        pwd = getpass.getpass("Contraseña del certificado (enter si ninguna): ")
        cmd=["security","import",cert_path,"-k",os.path.expanduser("~/Library/Keychains/login.keychain-db"),"-A"]
        if pwd: cmd += ["-P", pwd]
        subprocess.run(cmd, check=False)
    else:
        subprocess.run(["security","add-trusted-cert","-r","trustRoot","-k",os.path.expanduser("~/Library/Keychains/login.keychain-db"),cert_path], check=False)
    print("[OK] Certificado importado en llavero de macOS (usado por Chrome/Edge/Brave/Chromium/Safari).")

def import_cert_firefox(cert_path):
    profs=firefox_profiles()
    if not profs:
        print("[i] No se detectaron perfiles de Firefox.")
        return
    if not ensure_certutil():
        print("[i] No se pudo importar en Firefox sin certutil. Importa manualmente desde Firefox.")
        return
    name=os.path.splitext(os.path.basename(cert_path))[0]
    ext=os.path.splitext(cert_path)[1].lower()
    for p in profs:
        print(f" -> Firefox perfil: {p}")
        if ext in ('.p12','.pfx'):
            subprocess.run(["pk12util","-i",cert_path,"-d",f"sql:{p}"], check=False)
        else:
            subprocess.run(["certutil","-A","-d",f"sql:{p}","-t","CT,C,C","-n",name,"-i",cert_path], check=False)

def install_cert(cert_path, target):
    cert_path=os.path.abspath(os.path.expanduser(cert_path.strip('"').strip("'")))
    if not os.path.isfile(cert_path):
        print(f"[!] No existe: {cert_path}"); return
    if target in ('all','system','chrome','edge','brave','chromium'):
        import_cert_macos_keychain(cert_path)
    if target in ('all','firefox'):
        import_cert_firefox(cert_path)
    print("[+] Listo. Reinicia el navegador.")

def main():
    print("="*60)
    print("  INSTALADOR DE NAVEGADORES + CERTIFICADO (macOS)")
    print("="*60)
    print("Navegadores disponibles: chrome, firefox, edge, brave, chromium")
    raw=input("¿Qué navegadores quieres instalar? (coma-separados, vacío=ninguno): ").strip()
    selected=[x.strip().lower() for x in raw.split(',') if x.strip()] if raw else []
    if selected:
        for s in selected:
            if s in BROWSERS: install_browser(s)
            else: print(f"[!] Desconocido: {s}")
        ans=input("¿Configurar certificado ahora? (s/n): ").strip().lower()
        if ans not in ('s','si','y','yes'): return
    detected=detect_browsers()
    print("\nNavegadores detectados:")
    for k,name,path in detected: print(f"  - {name} [{path}]")
    if not detected: print("  (ninguno)")
    print("\n1) Certificado en TODOS los navegadores detectados")
    print("2) Certificado solo en un navegador ya instalado")
    print("3) Seleccionar archivo de certificado e indicar destino")
    print("4) Salir")
    opt=input("Selecciona (1-4): ").strip()
    if opt=='4': return
    cert=input("Ruta al certificado (.p12/.pfx/.cer/.crt/.pem): ").strip()
    if opt=='1':
        install_cert(cert,'all')
    elif opt=='2':
        for i,(k,name,path) in enumerate(detected,1): print(f"  {i}) {name}")
        try:
            k=detected[int(input("Número: ").strip())-1][0]
            install_cert(cert,k)
        except Exception:
            print("Inválido")
    elif opt=='3':
        print("a) Todos  b) Un navegador  c) Solo llavero macOS")
        sub=input("Selecciona (a/b/c): ").strip().lower()
        if sub=='a': install_cert(cert,'all')
        elif sub=='b':
            for i,(k,name,path) in enumerate(detected,1): print(f"  {i}) {name}")
            try: install_cert(cert, detected[int(input('Número: ').strip())-1][0])
            except: print('Inválido')
        elif sub=='c': install_cert(cert,'system')
    else:
        print("Inválido")

if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: print("\nCancelado.")
