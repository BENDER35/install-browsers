# Instalador de Navegadores + Certificado Digital (Linux)

Este repositorio contiene un script en Python que (compatible con instalaciones nativas, Snap y Flatpak, incluido Firefox Snap de Ubuntu):
1. Pregunta qué navegadores quieres instalar (Chrome, Firefox, Edge, Brave, Chromium).
2. Si seleccionas alguno, lo descarga e instala.
3. Si no seleccionas ninguno (o después de instalar), pregunta si quieres instalar una firma digital/certificado:
   - en todos los navegadores detectados,
   - solo en un navegador ya instalado, o
   - seleccionando un archivo de certificado e indicando dónde instalarlo.

## Requisitos
- Linux (recomendado Debian/Ubuntu)
- Python 3
- Permisos `sudo` (para instalar paquetes/certificados)
- Conexión a Internet (para descargar navegadores)

## Uso
```bash
chmod +x install_browsers.py
./install_browsers.py
# o
python3 install_browsers.py
```

## Formatos de certificado soportados
- `.p12` / `.pfx` (certificado personal, puede pedir contraseña)
- `.cer` / `.crt` / `.pem` (certificado público)

## Cómo se instala el certificado
- **Firefox**: se importa en los perfiles NSS detectados con `certutil`/`pk12util` (soporta nativo, Snap `~/snap/firefox/common/.mozilla/firefox` y Flatpak `~/.var/app/org.mozilla.firefox/.mozilla/firefox`).
- **Chrome/Chromium/Brave/Edge**: se importa en bases NSS (`~/.pki/nssdb`, Snap `~/snap/*/current/.pki/nssdb`, Flatpak `~/.var/app/*/.pki/nssdb`).
- **Sistema (CA)**: los `.crt/.pem/.cer` también pueden copiarse a `/usr/local/share/ca-certificates/` y actualizarse con `update-ca-certificates`.

> Nota: para certificados personales (.p12) puede ser necesario reiniciar el navegador tras la importación.

## Archivos
- `install_browsers.py` — script principal Linux
- `windows/install_browsers_windows.ps1` — versión Windows (PowerShell)
- `macos/install_browsers_macos.py` — versión macOS
- `android/apk/` — APKs Android (Android 13 / 16, minSdk 33 targetSdk 34)
- `android/CertBrowserApp/` — proyecto fuente Android
- `README.md` / `README_ES.md` — documentación
- `GUIDE_DIDACTICA_EN.md` / `GUIDE_DIDACTICA_ES.md` — guías didácticas

## Versiones por plataforma
- **Linux:** `python3 install_browsers.py` (nativo + Snap + Flatpak, incluido Firefox Snap de Ubuntu)
- **Windows:** PowerShell `windows/install_browsers_windows.ps1` (usa almacén de Windows; Firefox NSS si hay certutil)
- **macOS:** `python3 macos/install_browsers_macos.py` (Llavero + Firefox NSS)
- **Android 13/16:** instalar `android/apk/CertBrowserInstaller-android13-16.apk` (abre Play Store para navegadores e instalador del sistema para certificados)

- **Fedora:** `python3 fedora/install_browsers_fedora.py` (dnf, repos RPM)
- **Arch Linux:** `python3 arch/install_browsers_arch.py` (pacman/AUR/flatpak)
- **openSUSE:** `python3 opensuse/install_browsers_opensuse.py` (zypper)
- **FreeBSD:** `python3 freebsd/install_browsers_freebsd.py` (pkg, certctl)

## Licencia
MIT
