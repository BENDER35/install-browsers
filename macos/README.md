# macOS version

```bash
python3 install_browsers_macos.py
```

What it does:
- Asks which browsers to install (Chrome, Firefox, Edge, Brave, Chromium).
- Downloads DMG/PKG and installs to /Applications.
- If none selected: offers to install a digital certificate in all detected browsers / one browser / selected file.
- Chrome/Edge/Brave/Chromium/Safari use macOS Keychain (`security import`).
- Firefox uses NSS profiles (`certutil`/`pk12util`, install via `brew install nss`).
