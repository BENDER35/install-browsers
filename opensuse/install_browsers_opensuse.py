#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""openSUSE version - browser install + digital certificate (NSS/system)."""
import os, sys, shutil, subprocess, glob, getpass

BROWSERS = {
    "chrome": {"name":"Google Chrome","check":["google-chrome","google-chrome-stable"],"repo_cmd":["sudo","zypper","ar","-f","http://dl.google.com/linux/chrome/rpm/stable/x86_64","google-chrome"],"pkg":"google-chrome-stable"},
    "firefox": {"name":"Mozilla Firefox","check":["firefox"],"pkg":"MozillaFirefox","flatpak":"org.mozilla.firefox"},
    "edge": {"name":"Microsoft Edge","check":["microsoft-edge","microsoft-edge-stable"],"repo_cmd":["sudo","zypper","ar","-f","https://packages.microsoft.com/yumrepos/edge","microsoft-edge"],"pkg":"microsoft-edge-stable"},
    "brave": {"name":"Brave","check":["brave-browser","brave-browser-stable"],"repo_cmd":["sudo","zypper","ar","-f","https://brave-browser-rpm-release.s3.brave.com/x86_64/","brave-browser"],"pkg":"brave-browser"},
    "chromium": {"name":"Chromium","check":["chromium","chromium-browser"],"pkg":"chromium","flatpak":"org.chromium.Chromium"},
}

def run(cmd, check=True, **kw):
    print("$ "+" ".join(cmd))
    return subprocess.run(cmd, check=check, **kw)
def which_any(names):
    for n in names:
        p=shutil.which(n)
        if p: return p
    return None
def is_flatpak(app):
    if not shutil.which("flatpak"): return False
    return subprocess.run(["flatpak","info",app],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0

def detect_browsers():
    found=[]; seen=set()
    for k,v in BROWSERS.items():
        p=which_any(v["check"])
        if p: found.append((k,v["name"],p)); seen.add(k); continue
        if v.get("flatpak") and is_flatpak(v["flatpak"]): found.append((k,v["name"]+" (flatpak)",f"flatpak:{v['flatpak']}")); seen.add(k)
    if "firefox" not in seen:
        for base in ["~/.mozilla/firefox","~/.var/app/org.mozilla.firefox/.mozilla/firefox"]:
            if os.path.isdir(os.path.expanduser(base)): found.append(("firefox","Mozilla Firefox (perfil detectado)","profile-only")); break
    return found

def install_browser(key):
    v=BROWSERS[key]
    print(f"\n--- Instalando {v['name']} (openSUSE/zypper) ---")
    if which_any(v["check"]): print("  [=] Ya instalado."); return
    try:
        if v.get("repo_cmd"):
            run(v["repo_cmd"], check=False)
            run(["sudo","zypper","--gpg-auto-import-keys","refresh"], check=False)
        run(["sudo","zypper","install","-y",v["pkg"]])
    except Exception as e:
        print(f"  [!] Error: {e}")
        if v.get("flatpak") and shutil.which("flatpak"):
            try: run(["flatpak","install","-y","flathub",v["flatpak"]])
            except Exception as e2: print(f"  [!] Flatpak: {e2}")

def ensure_certutil():
    if shutil.which("certutil"): return True
    try: run(["sudo","zypper","install","-y","mozilla-nss-tools"]); return shutil.which("certutil") is not None
    except Exception: return False

def firefox_profiles():
    bases=[os.path.expanduser("~/.mozilla/firefox"), os.path.expanduser("~/.var/app/org.mozilla.firefox/.mozilla/firefox")]
    profs=[]
    for base in bases:
        if not os.path.isdir(base): continue
        for p in glob.glob(os.path.join(base,"*.default*")):
            if os.path.isdir(p) and p not in profs: profs.append(p)
        ini=os.path.join(base,"profiles.ini")
        if os.path.exists(ini):
            for line in open(ini,errors='ignore'):
                line=line.strip()
                if line.lower().startswith('path='):
                    path=line.split('=',1)[1].strip(); full=path if os.path.isabs(path) else os.path.join(base,path)
                    if os.path.isdir(full) and full not in profs: profs.append(full)
    return profs

def nss_dbs():
    cands=["~/.pki/nssdb"] + glob.glob(os.path.expanduser("~/.var/app/*/.pki/nssdb"))
    dbs=[]
    for d in cands:
        p=os.path.expanduser(d)
        if os.path.isdir(p) and p not in dbs: dbs.append(p)
    default=os.path.expanduser("~/.pki/nssdb")
    if default not in dbs:
        os.makedirs(default,exist_ok=True)
        if shutil.which("certutil"): subprocess.run(["certutil","-d",f"sql:{default}","-N","--empty-password"],check=False)
        dbs.append(default)
    return dbs

def import_cert(cert_path, targets):
    cert_path=os.path.abspath(os.path.expanduser(cert_path.strip('"').strip("'")))
    if not os.path.isfile(cert_path): print(f"[!] No existe: {cert_path}"); return
    name=os.path.splitext(os.path.basename(cert_path))[0]; ext=os.path.splitext(cert_path)[1].lower()
    if ext in ('.crt','.pem','.cer'):
        try:
            run(["sudo","cp",cert_path,f"/etc/pki/trust/anchors/{name}.crt"])
            run(["sudo","update-ca-certificates"], check=False)
            print("[OK] Certificado instalado en sistema (openSUSE trust).")
        except Exception as e: print(f"[!] CA sistema: {e}")
    ensure_certutil()
    if 'firefox' in targets or 'all' in targets:
        for p in firefox_profiles():
            print(f" -> Firefox perfil: {p}")
            if ext in ('.p12','.pfx'): subprocess.run(["pk12util","-i",cert_path,"-d",f"sql:{p}"],check=False)
            else: subprocess.run(["certutil","-A","-d",f"sql:{p}","-t","CT,C,C","-n",name,"-i",cert_path],check=False)
    if targets & {'all','chrome','chromium','brave','edge'}:
        for db in nss_dbs():
            print(f" -> NSS DB: {db}")
            if ext in ('.p12','.pfx'): subprocess.run(["pk12util","-i",cert_path,"-d",f"sql:{db}"],check=False)
            else: subprocess.run(["certutil","-A","-d",f"sql:{db}","-t","CT,C,C","-n",name,"-i",cert_path],check=False)
    print("[+] Listo. Reinicia el navegador.")

def cert_flow():
    detected=detect_browsers()
    print("\nNavegadores detectados:")
    for k,name,path in detected: print(f"  - {name} [{path}]")
    if not detected: print("  (ninguno)")
    print("\n1) Instalar certificado en TODOS los navegadores detectados\n2) Instalar certificado solo en un navegador ya instalado\n3) Seleccionar archivo de certificado e indicar destino\n4) Salir")
    opt=input("Selecciona (1-4): ").strip()
    if opt=='4': return
    cert=input("Ruta al certificado (.p12/.pfx/.cer/.crt/.pem): ").strip()
    if opt=='1': import_cert(cert,{'all'})
    elif opt=='2':
        for i,(k,name,path) in enumerate(detected,1): print(f"  {i}) {name}")
        try: import_cert(cert,{detected[int(input('Número: ').strip())-1][0]})
        except: print('Inválido')
    elif opt=='3':
        sub=input("a) Todos b) Uno c) Solo sistema: ").strip().lower()
        if sub=='a': import_cert(cert,{'all'})
        elif sub=='b':
            for i,(k,name,path) in enumerate(detected,1): print(f"  {i}) {name}")
            try: import_cert(cert,{detected[int(input('Número: ').strip())-1][0]})
            except: print('Inválido')
        elif sub=='c':
            cert=os.path.abspath(os.path.expanduser(cert.strip('"').strip("'"))); name=os.path.splitext(os.path.basename(cert))[0]
            run(["sudo","cp",cert,f"/etc/pki/trust/anchors/{name}.crt"],check=False); run(["sudo","update-ca-certificates"],check=False)
    else: print("Inválido")

def main():
    print("="*60); print("  INSTALADOR DE NAVEGADORES + CERTIFICADO (openSUSE)"); print("="*60)
    print("Disponibles: chrome, firefox, edge, brave, chromium")
    raw=input("¿Qué navegadores quieres instalar? (coma, vacío=ninguno): ").strip()
    sel=[x.strip().lower() for x in raw.split(',') if x.strip()] if raw else []
    if sel:
        for s in sel: install_browser(s) if s in BROWSERS else print(f"[!] {s}")
        if input("¿Configurar certificado ahora? (s/n): ").strip().lower() in ('s','si','y','yes'): cert_flow()
    else:
        print("No se seleccionó ningún navegador."); cert_flow()
    print("Listo.")

if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: print("\nCancelado.")
