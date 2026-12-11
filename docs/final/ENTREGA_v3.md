# DGD-FLOW v0.3 — Guion y cierre de entrega

## Preparación previa
- Ejecutar el servidor local y abrir http://127.0.0.1:8000. Instalar LibreOffice o verificar Word de escritorio para PDF.
- Crear una cuenta ficticia antes de grabar; no mostrar contraseñas reales. Abrir un editor de documentos para mostrar las salidas, y tener los ejemplos PDF de respaldo.
- Usar exclusivamente los casos de demostración. Comprobar audio, resolución y que el tiempo total sea menor a cinco minutos.
- Reparto sugerido: Vania presenta problema y negocio; Ximena presenta experiencia y documentos; Diego presenta motor, arquitectura y resultados. Confirmar con el equipo.

## Guion de video (4:45, máximo 5:00)

### 0:00–0:35 | Vania · Inicio / problema
Somos DGD-FLOW, una propuesta de SaaS para PyMEs que preparan declaraciones de mercancías peligrosas. Hoy muchas tareas implican recaptura, revisión manual y múltiples versiones. Nuestro MVP estandariza el proceso y apoya al personal competente, sin reemplazarlo. El modelo comercial futuro combina suscripción y pago por uso.

### 0:35–1:05 | Diego · Login y panel
El usuario crea una cuenta o inicia sesión. Cada cuenta consulta solo sus operaciones. El panel muestra declaraciones completas o incompletas y permite buscar y reutilizar datos. Los registros se conservan localmente en SQLite.

### 1:05–2:05 | Diego · Caso aéreo
En Nueva declaración cargamos Baterías aéreo. Al validar, el motor detecta inconsistencias de grupo, evidencia y aeronave. Guardamos la captura incompleta para demostrar el historial. Corregimos los datos ficticios y guardamos otra revisión. Las advertencias permanecen porque el motor solo cubre un subconjunto de reglas.

### 2:05–2:45 | Ximena · Exportación aérea
Descargamos Word y PDF. El sistema genera una recreación académica del diseño por columnas y convierte el mismo Word a PDF. No es un documento certificado y la firma está pendiente. El historial conserva el estado anterior; duplicar permite reutilizar la captura.

### 2:45–3:45 | Ximena · Caso marítimo
Cargamos Químico marítimo. El sistema detecta grupo, referencia SDS y masa bruta incoherentes. Corregimos los datos de prueba y guardamos. Descargamos el documento multimodal en Word y PDF, utilizando la plantilla aportada al proyecto. Podemos comprobar la información de puertos, mercancías y masas.

### 3:45–4:25 | Diego · Arquitectura y pruebas
La interfaz HTML, CSS y JavaScript usa una API local en Python. Auth administra sesiones, Repository conserva los datos, Validator y rules.py aplican controles, y los exportadores seleccionan la plantilla por modalidad. La suite contiene veinte pruebas superadas, incluido aislamiento entre cuentas y las cuatro exportaciones.

### 4:25–4:45 | Vania · Cierre
El MVP demuestra viabilidad técnica inicial. Como trabajo futuro faltan un motor regulatorio licenciado y auditado, seguridad de producción, validación con clientes reales y despliegue SaaS. DGD-FLOW propone reducir retrabajo y mejorar trazabilidad, beneficios que mediremos en un piloto.

## Valores ficticios para el video
- Aéreo: Baterías aéreo → Cargar caso demo → Validar → Guardar incompleta → en el ejemplo cambiar aeronave a CAO, grupo a N/A, evidencia UN 38.3 a yes → validar y guardar → exportar Word y PDF. No es una recomendación para embarques reales.
- Marítimo: Químico marítimo → cargar → validar → cambiar grupo a II, referencia a SDS-DEMO y masa bruta a 5 en el ejemplo → guardar → exportar Word y PDF.
- Amortiguador (opcional si sobra tiempo): cargar caso, corregir clase de ejemplo a 2.2 y referencia FICHA-DEMO-01; permanece advertencia sobre exenciones. No incluir si compromete el límite de tiempo.
- Verificar historial y, si se desea, crear una segunda cuenta fuera de cámara para comprobar aislamiento. No introducir información real.

## Publicación del repositorio
1. Si ya tienen repositorio, copiar solo los archivos actualizados conservando `.git` y hacer un commit real. Si no existe, crear un repositorio vacío en GitHub con acceso docente.
2. Usar el paquete final con documentación integrada. Revisar `git status` antes de agregar; no incluir bases SQLite, `.venv`, credenciales ni archivos personales.
3. Para un repositorio nuevo (PowerShell desde la carpeta del proyecto):

```powershell
git init
git branch -M main
git add .
git commit -m "Integra MVP v0.3 y documentación final"
git remote add origin https://github.com/TU-USUARIO/DGD-FLOW.git
git push -u origin main
git tag v0.3-final
git push origin v0.3-final
git rev-parse HEAD
```

El commit anterior es de importación, no un historial de desarrollo previo. Si ya hay repositorio, no reiniciar ni reemplazar el historial; agregar commits reales por cada revisión. Registrar URL y hash del commit etiquetado en el mensaje de entrega o ficha externa, no intentar guardar el propio hash dentro del commit que identifica.

## Ficha para entregar
- Grupo: ____________________
- Fecha: ____________________
- Repositorio: ____________________
- Commit final: ____________________
- Video: ____________________
- Confirmar acceso docente, aportaciones y horas reales. Si la guía separada de entrevistas exige evidencia real, deberá completarse aparte: el estudio existente contiene perfiles simulados.
