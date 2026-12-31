# Windows version

Run PowerShell as Administrator:

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
.\install_browsers_windows.ps1
```

What it does:
- Asks which browsers to install (Chrome, Firefox, Edge, Brave, Chromium).
- Downloads and runs the official installers.
- If none selected: offers to install a digital certificate in all detected browsers / one browser / selected file.
- Chrome/Edge/Brave/Chromium use the Windows certificate store. Firefox uses its own NSS store (requires NSS certutil if available; otherwise import via Firefox UI).
