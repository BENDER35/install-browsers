#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FreeBSD version - browser install + digital certificate (NSS/system)."""
import os, sys, shutil, subprocess, glob, getpass

BROWSERS = {
    "chrome": {"name":"Google Chrome (linux compat)","check":["google-chrome","chrome"],"pkg":None,"note":"Chrome no está nativo en FreeBSD; usa chromium o linux-chrome (linux compat)."},
    "firefox": {"name":"Mozilla Firefox","check":["firefox","firefox-esr"],"pkg":"firefox"},
    "edge": {"name":"Microsoft Edge","check":["microsoft-edge"],"pkg":None,"note":"Edge no está disponible nativamente en FreeBSD."},
    "brave": {"name":"Brave","check":["brave","brave-browser"],"pkg":None,"note":"Brave no está disponible nativamente en FreeBSD (puede usarse linux-brave via ports)."},
    "chromium": {"name":"Chromium","check":["chromium","chrome"],"pkg":"chromium"},
}

def run(cmd, check=True, **kw):
    print("$ "+" ".join(cmd))
    return subprocess.run(cmd, check=check, **kw)
def which_any(names):
    for n in names:
        p=shutil.which(n)
        if p: return p
    return None

def detect_browsers():
    found=[]; seen=set()
    for k,v in BROWSERS.items():
        p=which_any(v["check"])
        if p: found.append((k,v["name"],p)); seen.add(k)
    if "firefox" not in seen:
        if os.path.isdir(os.path.expanduser("~/.mozilla/firefox")): found.append(("firefox","Mozilla Firefox (perfil detectado)","profile-only"))
    return found

def install_browser(key):
    v=BROWSERS[key]
    print(f"\n--- Instalando {v['name']} (FreeBSD/pkg) ---")
    if which_any(v["check"]): print("  [=] Ya instalado."); return
    if not v.get("pkg"):
        print(f"  [!] {v.get('note','No disponible via pkg.')}")
        return
    try:
        run(["sudo","pkg","install","-y",v["pkg"]])
    except Exception as e:
        print(f"  [!] Error: {e}")

def ensure_certutil():
    if shutil.which("certutil"): return True
    try: run(["sudo","pkg","install","-y","nss"]); return shutil.which("certutil") is not None
    except Exception: return False

def firefox_profiles():
    base=os.path.expanduser("~/.mozilla/firefox")
    profs=[]
    if os.path.isdir(base):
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
    cands=["~/.pki/nssdb"]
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
            dest=f"/usr/local/share/certs/{name}.crt"
            run(["sudo","mkdir","-p","/usr/local/share/certs"])
            run(["sudo","cp",cert_path,dest])
            run(["sudo","certctl","rehash"], check=False)
            print("[OK] Certificado instalado en sistema (FreeBSD certctl).")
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
            run(["sudo","mkdir","-p","/usr/local/share/certs"],check=False)
            run(["sudo","cp",cert,f"/usr/local/share/certs/{name}.crt"],check=False)
            run(["sudo","certctl","rehash"],check=False)
    else: print("Inválido")

def main():
    print("="*60); print("  INSTALADOR DE NAVEGADORES + CERTIFICADO (FreeBSD)"); print("="*60)
    print("Disponibles: firefox, chromium (nativos); chrome/edge/brave limitados en FreeBSD")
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
