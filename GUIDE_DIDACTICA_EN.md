# Didactic Guide: Browser Installation and Digital Certificate Setup

## Goal
Learn how an interactive script can automate software installation (browsers) and digital certificate configuration on Linux.

## What the script does
1. **Asks which browsers to install**. You can type a comma-separated list (e.g. `chrome,firefox`).
2. **Installs selected browsers** by downloading their packages or using the system package manager.
3. **If no browser is selected**, it moves directly to digital certificate configuration.
4. **Certificate configuration options**:
   - Install the certificate in all detected browsers.
   - Install it only in one already installed browser.
   - Select a certificate file and choose the target (all browsers / one browser / system store).

## Step by step
1. Open a terminal in the project folder.
2. Run:
   ```bash
   python3 install_browsers.py
   ```
3. When prompted for browsers, enter names or press Enter for none.
4. If you choose certificate setup, provide the certificate path (example: `/home/user/cert.p12`).
5. Enter the certificate password if asked (for `.p12/.pfx`).
6. Restart the browser to verify the certificate is available.

## Snap/Flatpak compatibility
- **Firefox (Snap, Ubuntu default):** profiles under `~/snap/firefox/common/.mozilla/firefox/`.
- **Firefox (Flatpak):** profiles under `~/.var/app/org.mozilla.firefox/.mozilla/firefox/`.
- **Chromium/Chrome/Brave/Edge (Snap/Flatpak):** NSS DBs under `~/snap/*/current/.pki/nssdb` and `~/.var/app/*/.pki/nssdb`.
- The script auto-detects these paths and uses `certutil`/`pk12util` (`libnss3-tools` package).

## How to verify
- **Firefox**: Settings → Privacy & Security → Certificates → View Certificates.
- **Chrome/Chromium**: Settings → Privacy and security → Security → Manage certificates (uses NSS on Linux).
- **System**: `ls /usr/local/share/ca-certificates/` and `trust list` (depending on distro).

## Good practices
- Keep `.p12/.pfx` files private (they contain private keys).
- Do not hardcode passwords in scripts.
- Test in a VM before using on a production machine.
- Make a backup of your browser profile before importing certificates.
