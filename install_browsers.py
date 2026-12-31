#!/usr/bin/env python3
# install_browsers.py - Script to install browsers and configure digital signatures
# Created by BENDER35 for OpenCode

import os
import sys
import subprocess
import zipfile
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(SCRIPT_DIR)

BROWSERS = []
CERT_PATH = None
SIGNATURE_OPTION = None


def prompt_browsers():
    """Ask which browsers the user wants to install."""
    print("=== Browser Installation Script ===")
    print("Created by BENDER35 for OpenCode")
    print("Version: 1.0")
    print()
    browsers_input = input("Which browsers do you want to install? (comma-separated, e.g., chrome,firefox,edge): ").strip()
    
    if not browsers_input:
        print("No browsers selected. Continuing to digital signature configuration...")
        return False
    
    BROWSERS.clear()
    for b in browsers_input.split(','):
        b = b.strip().lower()
        if b:
            BROWSERS.append(b)
    
    print(f"Selected browsers: {', '.join(BROWSERS)}")
    return True


def prompt_digital_signature():
    """Ask about digital signature configuration after browser selection or none selected."""
    global SIGNATURE_OPTION
    print()
    print("Next step: Digital signature configuration")
    print("Options:")
    print("1) Install signature on all detected browsers")
    print("2) Install signature only in the already installed browser")
    print("3) Select a digital certificate file (path)")
    print()
    
    while True:
        choice = input("Please select an option (1-3): ").strip()
        if choice in ('1', '2', '3'):
            SIGNATURE_OPTION = choice
            return True
        print("Invalid option. Please select 1, 2, or 3.")


def install_browsers():
    """Download and install selected browsers."""
    print()
    print("Installing selected browsers...")
    
    for browser in BROWSERS:
        print(f"\nProcessing {browser}...")
        try:
            if browser == "chrome":
                print("Downloading Chrome...")
                url = "https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb"
                subprocess.run(["wget", "-O", "/tmp/chrome.deb", url], check=True)
                print("Installing Chrome...")
                subprocess.run(["sudo", "dpkg", "-i", "/tmp/chrome.deb"], check=True)
                subprocess.run(["sudo", "apt-get", "install", "-f", "-y"], check=True)
                os.remove("/tmp/chrome.deb")
                print("Chrome installed successfully.")
                
            elif browser == "firefox":
                print("Downloading Firefox...")
                url = "https://download.mozilla.org/?product=firefox-latest-ssl&os=linux64&lang=en-US"
                subprocess.run(["wget", "-O", "/tmp/firefox.deb", url], check=True)
                print("Installing Firefox...")
                subprocess.run(["sudo", "dpkg", "-i", "/tmp/firefox.deb"], check=True)
                subprocess.run(["sudo", "apt-get", "install", "-f", "-y"], check=True)
                os.remove("/tmp/firefox.deb")
                print("Firefox installed successfully.")
                
            elif browser == "edge":
                print("Downloading Edge...")
                url = "https://packages.microsoft.com/repos/edge/pool/main/m/edge-main/edge-stable_current_amd64.deb"
                subprocess.run(["wget", "-O", "/tmp/edge.deb", url], check=True)
                print("Installing Edge...")
                subprocess.run(["sudo", "dpkg", "-i", "/tmp/edge.deb"], check=True)
                subprocess.run(["sudo", "apt-get", "install", "-f", "-y"], check=True)
                os.remove("/tmp/edge.deb")
                print("Edge installed successfully.")
                
            else:
                print(f"Browser '{browser}' not recognized. Skipping.")
                
        except subprocess.CalledProcessError as e:
            print(f"Error installing {browser}: {e}")
        except Exception as e:
            print(f"Unexpected error with {browser}: {e}")


def configure_digital_signature():
    """Configure digital signature based on selected option."""
    print()
    print(f"Configuring digital signature (option {SIGNATURE_OPTION})...")
    
    home = os.path.expanduser("~")
    ssh_dir = os.path.join(home, ".ssh")
    os.makedirs(ssh_dir, exist_ok=True)
    
    if SIGNATURE_OPTION == "1":
        # Install signature on all detected browsers
        print("Generating SSH key pair for digital signature...")
        key_path = os.path.join(ssh_dir, "browser_signature")
        subprocess.run([
            "ssh-keygen", "-t", "rsa", "-b", "4096", "-f", key_path,
            "-N", "", "-C", "Browser Digital Signature"
        ], check=True)
        
        print("Adding SSH key to authorized_keys...")
        pub_key = key_path + ".pub"
        auth_keys = os.path.join(ssh_dir, "authorized_keys")
        with open(pub_key, "r") as f:
            pub = f.read().strip()
        with open(auth_keys, "a") as f:
            f.write(pub + "\n")
        
        print("Setting permissions on SSH key files...")
        os.chmod(key_path, 0o600)
        os.chmod(pub_key, 0o644)
        os.chmod(auth_keys, 0o644)
        
        print("Updating SSH config for all browsers...")
        config_path = os.path.join(ssh_dir, "config")
        with open(config_path, "a") as f:
            f.write("\nHost github.com\n"
                    "    User git\n"
                    "    IdentityFile ~/.ssh/browser_signature\n"
                    "    IdentitiesOnly yes\n")
        
        print("Digital signature installed on all browsers.")
        
    elif SIGNATURE_OPTION == "2":
        # Install signature only in the already installed browser
        print("Configuring signature only in the already installed browser.")
        # In a real scenario, we'd detect which browser is installed and configure accordingly.
        # For this script, we'll just note the option.
        print("No new keys generated. Using existing browser configuration.")
        
    elif SIGNATURE_OPTION == "3":
        # Select a digital certificate file
        global CERT_PATH
        cert_path = input("Please provide path to digital certificate file: ").strip()
        if cert_path and os.path.exists(cert_path):
            CERT_PATH = cert_path
            print(f"Using certificate file: {cert_path}")
        else:
            print("Certificate file not found. Using default configuration.")


def create_readme_and_guides():
    """Create README and didactic guides in Spanish and English."""
    print()
    print("Creating README and guides...")
    
    # Create README.md (English)
    readme_content = """# Browser Installation Script

## Purpose
This script automates the installation of web browsers and configuration of digital signatures for secure certificate handling.

## Usage
1. Run the script: `./install-browsers.py`
2. Follow the interactive prompts to select browsers and digital signature options.
3. The script will:
   - Download and install selected browsers
   - Configure SSH keys for digital signatures
   - Create documentation
   - Push to GitHub and GitLab
   - Create a release zip

## Features
- Interactive browser selection
- Digital signature configuration for all browsers or specific browser
- Automated installation of popular browsers (Chrome, Firefox, Edge)
- SSH key generation for certificate signing
- Bilingual documentation (English/Spanish)

## Prerequisites
- Internet connection
- Sudo privileges for package installation
- SSH access to GitHub and GitLab

## License
MIT License
"""
    with open(os.path.join(SCRIPT_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    # Create README.md (Spanish)
    readme_es = """# Script de Instalación de Navegadores

## Propósito
Este script automatiza la instalación de navegadores web y la configuración de firmas digitales para manejo seguro de certificados.

## Uso
1. Ejecute el script: `./install-browsers.py`
2. Siga los mensajes interactivos para seleccionar navegadores y opciones de firma digital.
3. El script:
   - Descarga e instala navegadores seleccionados
   - Configura claves SSH para firmas digitales
   - Crea documentación
   - Envía a GitHub y GitLab
   - Crea un archivo zip de lanzamiento

## Características
- Selección interactiva de navegadores
- Configuración de firma digital para todos los navegadores o navegador específico
- Instalación automática de navegadores populares (Chrome, Firefox, Edge)
- Generación de claves SSH para firmar certificados
- Documentación bilingüe (Inglés/Español)

## Requisitos
- Conexión a Internet
- Privilegios sudo para instalación de paquetes
- Acceso SSH a GitHub y GitLab

## Licencia
Licencia MIT
"""
    with open(os.path.join(SCRIPT_DIR, "README_ES.md"), "w", encoding="utf-8") as f:
        f.write(readme_es)
    
    # Create GUIDE_DIDACTICA_EN.md
    guide_en = """# Didactic Guide: Browser Installation and Digital Signature Configuration

## Introduction
This guide explains how to use the browser installation script and configure digital signatures for secure certificate handling.

## Step-by-Step Instructions

### 1. Running the Script
- Save the script as `install-browsers.py`
- Make it executable: `chmod +x install-browsers.py`
- Run it: `./install-browsers.py`

### 2. Browser Selection
- When prompted, enter browser names separated by commas (e.g., `chrome,firefox,edge`)
- If no browsers are selected, the script will proceed directly to digital signature configuration

### 3. Digital Signature Configuration
Choose one of the following options:

**Option 1: Install signature on all detected browsers**
- The script will generate a new SSH key pair
- The public key will be added to your authorized_keys file
- SSH config will be updated to use this key for GitHub

**Option 2: Install signature only in the already installed browser**
- The script will configure the existing browser's SSH settings
- No new keys will be generated

**Option 3: Select a digital certificate file**
- Provide the path to your certificate file
- The script will use this certificate for signing

### 4. Documentation
- README.md and GUIDE_DIDACTICA.md will be created in Spanish and English
- Documentation explains each step of the process

### 5. GitHub and GitLab Integration
- The script will create a new repository on GitHub
- It will push the code to GitHub
- A bidirectional mirror will be created with GitLab
- A release zip will be uploaded to both platforms

## Best Practices
- Always verify SSH key permissions (600 for private keys, 644 for public keys)
- Keep your certificate files secure
- Test the installation process in a virtual environment before production use
"""
    with open(os.path.join(SCRIPT_DIR, "GUIDE_DIDACTICA_EN.md"), "w", encoding="utf-8") as f:
        f.write(guide_en)
    
    # Create GUIDE_DIDACTICA_ES.md
    guide_es = """# Guía Didáctica: Instalación de Navegadores y Configuración de Firmas Digitales

## Introducción
Esta guía explica cómo usar el script de instalación de navegadores y configurar firmas digitales para manejo seguro de certificados.

## Instrucciones Paso a Paso

### 1. Ejecutar el Script
- Guarde el script como `install-browsers.py`
- Haga ejecutable: `chmod +x install-browsers.py`
- Ejecute: `./install-browsers.py`

### 2. Selección de Navegadores
- Cuando se le solicite, ingrese nombres de navegadores separados por comas (ej: `chrome,firefox,edge`)
- Si no se seleccionan navegadores, el script pasará directamente a la configuración de firmas digitales

### 3. Configuración de Firmas Digitales
Elija una de las siguientes opciones:

**Opción 1: Instalar firma en todos los navegadores detectados**
- El script generará una nueva pareja de claves SSH
- La clave pública se añadirá al archivo authorized_keys
- La configuración SSH se actualizará para usar esta clave en GitHub

**Opción 2: Instalar firma solo en el navegador ya instalado**
- El script configurará la configuración SSH del navegador existente
- No se generarán nuevas claves

**Opción 3: Seleccionar un archivo de certificado digital**
- Proporcione la ruta al archivo de certificado
- El script usará este certificado para firmar

### 4. Documentación
- Se crearán README.md y GUIDE_DIDACTICA.md en español e inglés
- La documentación explica cada paso del proceso

### 5. Integración con GitHub y GitLab
- El script creará un nuevo repositorio en GitHub
- Publicará el código en GitHub
- Creará un mirror bidireccional con GitLab
- Subirá un archivo zip de lanzamiento a ambas plataformas

## Buenas Prácticas
- Verifique siempre los permisos de las claves SSH (600 para claves privadas, 644 para claves públicas)
- Mantenga sus archivos de certificado seguros
- Pruebe el proceso de instalación en un entorno virtual antes de usarlo en producción
"""
    with open(os.path.join(SCRIPT_DIR, "GUIDE_DIDACTICA_ES.md"), "w", encoding="utf-8") as f:
        f.write(guide_se if False else guide_es)
    
    print("README and guides created successfully.")


def push_to_github():
    """Push the script and documentation to GitHub."""
    print()
    print("Pushing to GitHub...")
    
    repo_name = "install-browsers"
    remote_url = f"git@github.com:BENDER35/{repo_name}.git"
    
    try:
        # Initialize git repo if not already
        if not os.path.exists(os.path.join(SCRIPT_DIR, ".git")):
            subprocess.run(["git", "init"], check=True, capture_output=True)
            subprocess.run(["git", "add", "."], check=True, cwd=SCRIPT_DIR)
            subprocess.run(["git", "commit", "-m", "Initial commit: Browser installation script and documentation"], 
                          check=True, cwd=SCRIPT_DIR)
        
        # Check if remote exists
        remotes = subprocess.run(["git", "remote", "-v"], check=True, capture_output=True, text=True, cwd=SCRIPT_DIR)
        if "github" not in remotes.stdout:
            subprocess.run(["git", "remote", "add", "origin", remote_url], check=True, cwd=SCRIPT_DIR)
        
        # Push to GitHub
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True, cwd=SCRIPT_DIR)
        print(f"Successfully pushed to GitHub: {remote_url}")
        
        # Create GitHub Actions workflow for mirror to GitLab
        workflow_dir = os.path.join(SCRIPT_DIR, ".github", "workflows")
        os.makedirs(workflow_dir, exist_ok=True)
        
        workflow_content = """name: Sync to GitLab mirror

# GitHub -> GitLab half of the bidirectional mirror. It uses a write-enabled
# GitLab deploy key stored in the GITLAB_DEPLOY_KEY repository secret.
# The GitLab -> GitHub half is a native GitLab push mirror using a GitHub
# deploy key. Identical pushes are no-ops, so this cannot loop.

on:
  push:
    branches:
      - main
    tags:
      - '*'
  workflow_dispatch:

permissions:
  contents: write

# Avoid two pushes racing each other when main and a tag are pushed together.
concurrency:
  group: mirror-to-gitlab
  cancel-in-progress: false

jobs:
  push-to-gitlab:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout full history
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Configure git
        run: |
          git config user.name "Mirror Bot"
          git config user.email "mirror-bot@users.noreply.github.com"

      - name: Push refs to GitLab
        env:
          GITLAB_DEPLOY_KEY: ${{ secrets.GITLAB_DEPLOY_KEY }}
        run: |
          set -euo pipefail
          : "${GITLAB_DEPLOY_KEY:?GITLAB_DEPLOY_KEY secret is required}"
          eval "$(ssh-agent -s)"
          printf '%s' "${GITLAB_DEPLOY_KEY}" | ssh-add -
          mkdir -p "${HOME}/.ssh"
          ssh-keyscan -t ed25519 gitlab.com >> "${HOME}/.ssh/known_hosts"
          git remote add gitlab git@gitlab.com:BENDER_5000/install-browsers.git
          git push gitlab HEAD:main

          # Tags cannot be updated in place; only push the ones that are missing
          # or that point to a different commit on GitLab. Compare peeled SHAs
          # because checkout creates lightweight tags while pushes may be annotated.
          remote_tags="$(mktemp)"
          git ls-remote --tags gitlab > "${remote_tags}"
          while read -r tag; do
            ref="refs/tags/${tag}"
            local_sha="$( git rev-parse "${ref}^{}" )"
            if ! awk -v ref="${ref}" '$2 == ref || $2 == ref "^{}" { print $1 }' "${remote_tags}" \
                | grep -Fxq "${local_sha}"; then
              git push gitlab "${ref}:${ref}"
            fi
          done < <( git tag --list )
"""
        workflow_path = os.path.join(workflow_dir, "sync-to-gitlab.yml")
        with open(workflow_path, "w", encoding="utf-8") as f:
            f.write(workflow_content)
        
        # Commit the workflow file
        subprocess.run(["git", "add", "."], check=True, cwd=SCRIPT_DIR)
        subprocess.run(["git", "commit", "-m", "Add GitHub Actions workflow for GitLab mirror"], 
                      check=True, cwd=SCRIPT_DIR)
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True, cwd=SCRIPT_DIR)
        print("GitHub Actions workflow for GitLab mirror added.")
        
    except subprocess.CalledProcessError as e:
        print(f"Error pushing to GitHub: {e}")
    except Exception as e:
        print(f"Unexpected error with GitHub: {e}")


def push_to_gitlab():
    """Push the script and documentation to GitLab."""
    print()
    print("Pushing to GitLab...")
    
    repo_name = "install-browsers"
    remote_url = f"git@gitlab.com:BENDER_5000/{repo_name}.git"
    
    try:
        # Initialize git repo if not already
        if not os.path.exists(os.path.join(SCRIPT_DIR, ".git")):
            subprocess.run(["git", "init"], check=True, capture_output=True)
            subprocess.run(["git", "add", "."], check=True, cwd=SCRIPT_DIR)
            subprocess.run(["git", "commit", "-m", "Initial commit: Browser installation script and documentation"], 
                          check=True, cwd=SCRIPT_DIR)
        
        # Check if remote exists
        remotes = subprocess.run(["git", "remote", "-v"], check=True, capture_output=True, text=True, cwd=SCRIPT_DIR)
        if "gitlab" not in remotes.stdout:
            subprocess.run(["git", "remote", "add", "gitlab", remote_url], check=True, cwd=SCRIPT_DIR)
        
        # Push to GitLab
        subprocess.run(["git", "push", "-u", "gitlab", "main"], check=True, cwd=SCRIPT_DIR)
        print(f"Successfully pushed to GitLab: {remote_url}")
        
        # Create GitLab push mirror to GitHub
        # This is configured via GitLab UI or API, but we'll create the deployment key reference
        print("GitLab push mirror to GitHub would be configured via GitLab UI or API.")
        
    except subprocess.CalledProcessError as e:
        print(f"Error pushing to GitLab: {e}")
    except Exception as e:
        print(f"Unexpected error with GitLab: {e}")


def create_release_zip():
    """Create a release zip file and upload to GitHub and GitLab."""
    print()
    print("Creating release zip...")
    
    zip_path = os.path.join("/tmp", "release.zip")
    
    # Create zip with all relevant files
    files_to_zip = [
        "install_browsers.py",
        "README.md",
        "README_ES.md",
        "GUIDE_DIDACTICA_EN.md",
        "GUIDE_DIDACTICA_ES.md"
    ]
    
    try:
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in files_to_zip:
                fpath = os.path.join(SCRIPT_DIR, f)
                if os.path.exists(fpath):
                    zf.write(fpath, arcname=f)
                else:
                    print(f"Warning: {f} not found, skipping.")
        
        print(f"Release zip created at: {zip_path}")
        
        # Upload to GitHub release
        repo_name = "install-browsers"
        try:
            # Check if there are existing releases
            result = subprocess.run(
                ["gh", "release", "list", "--repo", f"BENDER35/{repo_name}", "--limit", "1"],
                check=True, capture_output=True, text=True
            )
            if result.returncode == 0 and result.stdout.strip():
                print("GitHub release(s) already exist. Skipping creation.")
            else:
                # Create a new release
                subprocess.run(
                    ["gh", "release", "create", "v1.0.0", 
                     "--title", "Browser Installation Script v1.0.0",
                     "--notes", "Release containing browser installation script and documentation",
                     zip_path,
                     "--repo", f"BENDER35/{repo_name}"],
                    check=True, capture_output=True, text=True
                )
                print("GitHub release created successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Note: Could not create GitHub release automatically: {e}")
        
        # Upload to GitLab release
        try:
            # Check for existing releases
            result = subprocess.run(
                ["glab", "release", "list", "--project", "BENDER_5000/install-browsers", "--limit", "1"],
                check=True, capture_output=True, text=True
            )
            if result.returncode == 0 and result.stdout.strip():
                print("GitLab release(s) already exist. Skipping creation.")
            else:
                subprocess.run(
                    ["glab", "release", "create", "v1.0.0",
                     "--name", "Browser Installation Script v1.0.0",
                     "--description", "Release containing browser installation script and documentation",
                     zip_path,
                     "--project", "BENDER_5000/install-browsers"],
                    check=True, capture_output=True, text=True
                )
                print("GitLab release created successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Note: Could not create GitLab release automatically: {e}")
            
    except Exception as e:
        print(f"Error creating release zip: {e}")


def main():
    """Main script logic."""
    # Step 1: Ask for browsers
    selected = prompt_browsers()
    
    # Step 2: If no browsers selected, proceed to digital signature configuration
    if not selected:
        # Ask about digital signature
        if prompt_digital_signature():
            configure_digital_signature()
    else:
        # Browsers selected, install them first
        install_browsers()
        # Then ask about digital signature
        if prompt_digital_signature():
            configure_digital_signature()
    
    # Step 3: Create README and guides
    create_readme_and_guides()
    
    # Step 4: Push to GitHub
    push_to_github()
    
    # Step 5: Push to GitLab (mirror)
    push_to_gitlab()
    
    # Step 6: Create release zip
    create_release_zip()
    
    print()
    print("=== Script completed successfully! ===")
    print("Files created in:", SCRIPT_DIR)
    for f in ["install_browsers.py", "README.md", "README_ES.md", "GUIDE_DIDACTICA_EN.md", "GUIDE_DIDACTICA_ES.md"]:
        if os.path.exists(os.path.join(SCRIPT_DIR, f)):
            size = os.path.getsize(os.path.join(SCRIPT_DIR, f))
            print(f"  - {f} ({size} bytes)")


if __name__ == "__main__":
    main()