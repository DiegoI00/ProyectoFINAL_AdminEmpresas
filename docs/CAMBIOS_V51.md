# v0.5.1 — Instalación reproducible

- Se exige Python 3.13.x en el instalador y el lanzador. Se conserva el entorno existente si es correcto; si no, se indica cómo respaldarlo sin eliminar archivos.
- Se exige instalación de wheels mediante `--only-binary=:all:` para evitar compilación de lxml. Las seis versiones de paquetes permanecen intactas.
- CI añade una ejecución de instalar.bat en Windows. Se conservan los documentos, reglas, esquema y configuración de IA.
- El equipo confirmó v0.5.0 en Windows con Python 3.13.17 tras corregir el entorno virtual. El informe consolidado v0.5.0 es la referencia histórica; esta adenda registra los cambios de instalación posteriores.
- Se agregan dos pruebas del control de versión. Pendiente ejecutar el instalador modificado en Windows y confirmar GitHub Actions antes de v1.0.0.
- Resultado en Linux/Python 3.13.5: 51/51 pruebas, 9.167 s, con ResourceWarning como error. No se ejecutó el batch en Windows ni la CI remota.
