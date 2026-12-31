# Browser Installation Script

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
