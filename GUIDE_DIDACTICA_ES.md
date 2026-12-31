# Guía Didáctica: Instalación de Navegadores y Configuración de Firmas Digitales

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
