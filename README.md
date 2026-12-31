# Browser Installer + Digital Certificate (Linux)

This repository contains a Python script that (compatible with native, Snap and Flatpak browser installs, including Ubuntu's Snap Firefox):
1. Asks which browsers you want to install (Chrome, Firefox, Edge, Brave, Chromium).
2. If you select any, it downloads and installs them.
3. If you select none (or after installation), it asks whether you want to install a digital certificate/signature:
   - in all detected browsers,
   - only in one already installed browser, or
   - by selecting a certificate file and choosing where to install it.

## Requirements
- Linux (Debian/Ubuntu recommended)
- Python 3
- `sudo` privileges (for package/certificate installation)
- Internet connection (to download browsers)

## Usage
```bash
chmod +x install_browsers.py
./install_browsers.py
# or
python3 install_browsers.py
```

## Supported certificate formats
- `.p12` / `.pfx` (personal certificate, may ask for password)
- `.cer` / `.crt` / `.pem` (public certificate)

## How certificate installation works
- **Firefox**: imported into detected Firefox NSS profiles using `certutil`/`pk12util` (supports native, Snap `~/snap/firefox/common/.mozilla/firefox`, and Flatpak `~/.var/app/org.mozilla.firefox/.mozilla/firefox`).
- **Chrome/Chromium/Brave/Edge**: imported into NSS DBs (`~/.pki/nssdb`, Snap `~/snap/*/current/.pki/nssdb`, Flatpak `~/.var/app/*/.pki/nssdb`).
- **System (CA)**: `.crt/.pem/.cer` can also be copied to `/usr/local/share/ca-certificates/` and updated with `update-ca-certificates`.

> Note: For personal certificates (.p12) you may need to restart the browser after import.

## Files
- `install_browsers.py` — main Linux script
- `windows/install_browsers_windows.ps1` — Windows (PowerShell) version
- `macos/install_browsers_macos.py` — macOS version
- `android/apk/` — Android APKs (Android 13 / 16, minSdk 33 targetSdk 34)
- `android/CertBrowserApp/` — Android source project
- `README.md` / `README_ES.md` — documentation
- `GUIDE_DIDACTICA_EN.md` / `GUIDE_DIDACTICA_ES.md` — didactic guides

## Platform versions
- **Linux:** `python3 install_browsers.py` (native + Snap + Flatpak, including Ubuntu Snap Firefox)
- **Windows:** PowerShell `windows/install_browsers_windows.ps1` (uses Windows cert store; Firefox NSS when certutil available)
- **macOS:** `python3 macos/install_browsers_macos.py` (Keychain + Firefox NSS)
- **Android 13/16:** install `android/apk/CertBrowserInstaller-android13-16.apk` (opens Play Store for browsers, system cert installer for certificates)

- **Fedora:** `python3 fedora/install_browsers_fedora.py` (dnf, RPM repos)
- **Arch Linux:** `python3 arch/install_browsers_arch.py` (pacman/AUR/flatpak)
- **openSUSE:** `python3 opensuse/install_browsers_opensuse.py` (zypper)
- **FreeBSD:** `python3 freebsd/install_browsers_freebsd.py` (pkg, certctl)

## License
MIT
