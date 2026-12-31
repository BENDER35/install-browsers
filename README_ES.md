# Script de Instalación de Navegadores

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
