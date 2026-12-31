# Guía Didáctica: Instalación de Navegadores y Configuración de Certificado Digital

## Objetivo
Aprender cómo un script interactivo puede automatizar la instalación de software (navegadores) y la configuración de certificados digitales en Linux.

## Qué hace el script
1. **Pregunta qué navegadores quieres instalar**. Puedes escribir una lista separada por comas (ej. `chrome,firefox`).
2. **Instala los navegadores seleccionados** descargando sus paquetes o usando el gestor de paquetes del sistema.
3. **Si no se selecciona ningún navegador**, pasa directamente a la configuración del certificado digital.
4. **Opciones de configuración del certificado**:
   - Instalar el certificado en todos los navegadores detectados.
   - Instalarlo solo en un navegador ya instalado.
   - Seleccionar un archivo de certificado y elegir el destino (todos / uno / almacén del sistema).

## Paso a paso
1. Abre una terminal en la carpeta del proyecto.
2. Ejecuta:
   ```bash
   python3 install_browsers.py
   ```
3. Cuando te pida navegadores, escribe los nombres o pulsa Enter para ninguno.
4. Si eliges configurar certificado, indica la ruta (ejemplo: `/home/usuario/certificado.p12`).
5. Introduce la contraseña del certificado si se solicita (para `.p12/.pfx`).
6. Reinicia el navegador para comprobar que el certificado está disponible.

## Compatibilidad Snap/Flatpak
- **Firefox (Snap, por defecto en Ubuntu):** perfiles en `~/snap/firefox/common/.mozilla/firefox/`.
- **Firefox (Flatpak):** perfiles en `~/.var/app/org.mozilla.firefox/.mozilla/firefox/`.
- **Chromium/Chrome/Brave/Edge (Snap/Flatpak):** bases NSS en `~/snap/*/current/.pki/nssdb` y `~/.var/app/*/.pki/nssdb`.
- El script detecta automáticamente estas rutas y usa `certutil`/`pk12util` (paquete `libnss3-tools`).

## Cómo comprobarlo
- **Firefox**: Ajustes → Privacidad y seguridad → Certificados → Ver certificados.
- **Chrome/Chromium**: Ajustes → Privacidad y seguridad → Seguridad → Administrar certificados (usa NSS en Linux).
- **Sistema**: `ls /usr/local/share/ca-certificates/` y `trust list` (según la distro).

## Buenas prácticas
- Mantén los archivos `.p12/.pfx` en privado (contienen la clave privada).
- No escribas contraseñas dentro de scripts.
- Prueba en una máquina virtual antes de usar en un equipo de producción.
- Haz copia de seguridad del perfil del navegador antes de importar certificados.
