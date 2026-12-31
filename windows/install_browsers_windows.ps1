<# 
install_browsers_windows.ps1
- Asks which browsers to install (Chrome, Firefox, Edge, Brave, Chromium).
- If any selected: downloads and installs silently.
- If none selected (or after install): asks about digital certificate installation:
  1) All detected browsers
  2) Only one already installed browser
  3) Select a certificate file and choose target
Works on Windows 10/11. Run as Administrator for system installs.
#>

$ErrorActionPreference = "Stop"

function Write-Title($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }

$Browsers = @{
  "chrome" = @{ Name="Google Chrome"; Url="https://dl.google.com/chrome/install/latest/chrome_installer.exe"; Args="/silent /install"; Detect=@("$env:ProgramFiles\Google\Chrome\Application\chrome.exe","$env:ProgramFiles(x86)\Google\Chrome\Application\chrome.exe") }
  "firefox" = @{ Name="Mozilla Firefox"; Url="https://download.mozilla.org/?product=firefox-latest-ssl&os=win64&lang=es-ES"; Args="/S"; Detect=@("$env:ProgramFiles\Mozilla Firefox\firefox.exe","$env:ProgramFiles(x86)\Mozilla Firefox\firefox.exe") }
  "edge" = @{ Name="Microsoft Edge"; Url="https://go.microsoft.com/fwlink/?linkid=2109047&Channel=Stable&language=es"; Args="/silent /install"; Detect=@("$env:ProgramFiles(x86)\Microsoft\Edge\Application\msedge.exe","$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") }
  "brave" = @{ Name="Brave"; Url="https://laptop-updates.brave.com/latest/winx64"; Args=""; Detect=@("$env:ProgramFiles\BraveSoftware\Brave-Browser\Application\brave.exe","$env:LocalAppData\BraveSoftware\Brave-Browser\Application\brave.exe") }
  "chromium" = @{ Name="Chromium"; Url="https://download-chromium.appspot.com/dl/Win_x64?type=snapshots"; Args=""; Detect=@("$env:LocalAppData\Chromium\Application\chrome.exe") }
}

function Detect-Browsers {
  $found = @()
  foreach ($k in $Browsers.Keys) {
    foreach ($p in $Browsers[$k].Detect) {
      if (Test-Path $p) { $found += [pscustomobject]@{Key=$k; Name=$Browsers[$k].Name; Path=$p}; break }
    }
  }
  # Firefox profiles (also detect if only profile exists)
  $ffBase = Join-Path $env:APPDATA "Mozilla\Firefox\Profiles"
  if (Test-Path $ffBase) {
    if (-not ($found | Where-Object {$_.Key -eq 'firefox'})) {
      $found += [pscustomobject]@{Key='firefox'; Name='Mozilla Firefox (perfil detectado)'; Path=$ffBase}
    }
  }
  return $found
}

function Install-Browser($key) {
  $b = $Browsers[$key]
  Write-Host "Instalando $($b.Name)..."
  $tmp = Join-Path $env:TEMP ($b.Name -replace '\s','_') + "_setup.exe"
  try {
    Write-Host "Descargando $($b.Url)"
    Invoke-WebRequest -Uri $b.Url -OutFile $tmp -UseBasicParsing
    if ($b.Args -and $b.Args.Trim() -ne "") {
      Start-Process -FilePath $tmp -ArgumentList $b.Args -Wait
    } else {
      Start-Process -FilePath $tmp -Wait
    }
    Write-Host "[OK] $($b.Name) instalado."
  } catch {
    Write-Host "[ERROR] No se pudo instalar $($b.Name): $_" -ForegroundColor Red
  } finally {
    if (Test-Path $tmp) { Remove-Item $tmp -Force -ErrorAction SilentlyContinue }
  }
}

function Import-CertWindows($certPath) {
  $ext = [IO.Path]::GetExtension($certPath).ToLower()
  if ($ext -in @('.p12','.pfx')) {
    $pwd = Read-Host "Contraseña del certificado (vacío si ninguna)" -AsSecureString
    Import-PfxCertificate -FilePath $certPath -CertStoreLocation Cert:\CurrentUser\My -Password $pwd | Out-Null
    Write-Host "[OK] Certificado personal importado en Cert:\CurrentUser\My"
  } else {
    Import-Certificate -FilePath $certPath -CertStoreLocation Cert:\CurrentUser\Root | Out-Null
    Write-Host "[OK] Certificado importado en Cert:\CurrentUser\Root"
  }
}

function Import-CertFirefoxProfiles($certPath) {
  $profilesBase = Join-Path $env:APPDATA "Mozilla\Firefox\Profiles"
  if (-not (Test-Path $profilesBase)) { Write-Host "[i] No se encontraron perfiles de Firefox."; return }
  $certutil = Get-Command certutil.exe -ErrorAction SilentlyContinue
  # prefer NSS certutil if available on PATH (e.g. bundled), else use Windows cert store note
  $nssCertutil = Get-Command certutil -ErrorAction SilentlyContinue | Where-Object { $_.Source -notmatch 'System32' } | Select-Object -First 1
  if (-not $nssCertutil) {
    Write-Host "[i] certutil (NSS) no encontrado. En Windows, Chrome/Edge usan el almacén del sistema. Para Firefox instala NSS tools o importa manualmente." -ForegroundColor Yellow
    Write-Host "    Alternativa: Firefox -> Ajustes -> Privacidad y seguridad -> Certificados -> Ver certificados -> Importar."
    return
  }
  $profiles = Get-ChildItem $profilesBase -Directory
  foreach ($p in $profiles) {
    Write-Host " -> Firefox perfil: $($p.FullName)"
    $ext = [IO.Path]::GetExtension($certPath).ToLower()
    if ($ext -in @('.p12','.pfx')) {
      & $nssCertutil.Source -i $certPath -d sql:$($p.FullName) 2>$null
    } else {
      & $nssCertutil.Source -A -t "CT,C,C" -n ([IO.Path]::GetFileNameWithoutExtension($certPath)) -i $certPath -d sql:$($p.FullName) 2>$null
    }
  }
}

function Configure-Certificate($target) {
  $certPath = Read-Host "Ruta al archivo de certificado (.p12/.pfx/.cer/.crt/.pem)"
  $certPath = $certPath.Trim('"')
  if (-not (Test-Path $certPath)) { Write-Host "[!] No existe: $certPath" -ForegroundColor Red; return }
  # Windows store (used by Chrome/Edge/Chromium/Brave on Windows)
  if ($target -eq 'all' -or $target -eq 'windows' -or $target -eq 'chrome' -or $target -eq 'edge' -or $target -eq 'brave' -or $target -eq 'chromium') {
    Import-CertWindows $certPath
  }
  if ($target -eq 'all' -or $target -eq 'firefox') {
    Import-CertFirefoxProfiles $certPath
  }
  Write-Host "[+] Proceso de certificado finalizado. Reinicia el navegador." -ForegroundColor Green
}

Write-Title "Instalador de Navegadores + Certificado Digital (Windows)"
Write-Host "Navegadores disponibles: chrome, firefox, edge, brave, chromium"
$raw = Read-Host "¿Qué navegadores quieres instalar? (separados por coma, vacío = ninguno)"
$selected = @()
if ($raw.Trim() -ne "") {
  $selected = $raw.Split(',') | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ -ne "" }
}

if ($selected.Count -gt 0) {
  foreach ($s in $selected) {
    if ($Browsers.ContainsKey($s)) { Install-Browser $s } else { Write-Host "[!] Desconocido: $s" }
  }
  $ans = Read-Host "¿Configurar firma/certificado digital ahora? (s/n)"
  if ($ans -match '^(s|si|y|yes)$') { $selected = @() } else { exit 0 }
}

if ($selected.Count -eq 0) {
  $detected = Detect-Browsers
  Write-Host "`nNavegadores detectados:"
  if ($detected.Count -eq 0) { Write-Host "  (ninguno)" } else { $detected | ForEach-Object { Write-Host "  - $($_.Name) [$($_.Path)]" } }
  Write-Host "`nOpciones:"
  Write-Host "  1) Instalar certificado en TODOS los navegadores detectados"
  Write-Host "  2) Instalar certificado solo en un navegador ya instalado"
  Write-Host "  3) Seleccionar archivo de certificado e indicar destino"
  Write-Host "  4) Salir"
  $opt = Read-Host "Selecciona (1-4)"
  switch ($opt) {
    "1" { Configure-Certificate 'all' }
    "2" {
      if ($detected.Count -eq 0) { Write-Host "No hay navegadores detectados."; break }
      for ($i=0; $i -lt $detected.Count; $i++) { Write-Host "  $($i+1)) $($detected[$i].Name)" }
      $n = Read-Host "Número"
      $idx = [int]$n - 1
      if ($idx -ge 0 -and $idx -lt $detected.Count) { Configure-Certificate $detected[$idx].Key } else { Write-Host "Inválido" }
    }
    "3" {
      $certPath = Read-Host "Ruta al archivo de certificado (.p12/.pfx/.cer/.crt/.pem)"
      $certPath = $certPath.Trim('"')
      if (-not (Test-Path $certPath)) { Write-Host "[!] No existe: $certPath"; break }
      Write-Host "Destino: a) Todos  b) Firefox  c) Almacén Windows (Chrome/Edge/Brave/Chromium)  d) Solo sistema"
      $d = Read-Host "Selecciona (a/b/c/d)"
      switch ($d) {
        'a' { Configure-Certificate 'all' }
        'b' { Import-CertFirefoxProfiles $certPath; Write-Host "Listo." }
        'c' { Import-CertWindows $certPath; Write-Host "Listo." }
        'd' { Import-CertWindows $certPath; Write-Host "Listo." }
        default { Write-Host "Inválido" }
      }
    }
    default { Write-Host "Saliendo." }
  }
}
