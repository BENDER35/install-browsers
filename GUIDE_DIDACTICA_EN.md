# Didactic Guide: Browser Installation and Digital Signature Configuration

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
