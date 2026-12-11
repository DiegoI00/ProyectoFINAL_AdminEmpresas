# DGD-FLOW v0.3 — actualización para documentación final

## Alcance
Se conserva el login, aislamiento por cuenta, SQLite, catálogo de 11 referencias, validación de captura y reglas parciales, historial y duplicación. Se añaden salidas Word y PDF en las dos modalidades. No se amplía la cobertura regulatoria ni se garantiza aceptación.

## Requerimientos nuevos o modificados
| ID complementario | Requerimiento | Criterio de aceptación |
|---|---|---|
| EXP-01 | Seleccionar plantilla según modalidad guardada | Aéreo produce estructura por columnas; marítimo conserva formulario multimodal. |
| EXP-02 | Exportar Word para ambas modalidades | DOCX válido, campos capturados y sin firma. |
| EXP-03 | Exportar PDF para ambas modalidades | PDF producido a partir del mismo DOCX mediante conversor local; aviso si falta. |
| EXP-04 | Proteger las exportaciones | Sesión válida, propiedad de registro y cero errores bloqueantes; cambios sin guardar deshabilitan botones. |
| EXP-05 | Paginar salida aérea | Tres líneas por página, hasta 20 líneas, numeración; clase 7 fuera de alcance. |

## Diagrama de secuencia actualizado
```mermaid
sequenceDiagram
    actor U as Usuario
    participant UI as Interfaz web
    participant API as Handler
    participant R as Repository
    participant V as Validator
    participant E as pdf_export
    participant W as air_export / word_export
    participant C as Office local
    U->>UI: Descargar Word o PDF
    UI->>API: GET /api/declarations/id/docx o pdf
    API->>R: get(id, owner)
    R-->>API: Registro privado
    API->>V: validate(data)
    alt Hay errores
        API-->>UI: 409
    else Sin errores
        API->>E: Elegir modalidad y formato
        E->>W: generate(record)
        W-->>E: DOCX
        opt PDF solicitado
            E->>C: Conversión local
            C-->>E: PDF o error explícito
        end
        E-->>API: Archivo
        API-->>UI: Descarga
    end
```

## Despliegue
Navegador -> HTTP en loopback -> Python -> SQLite / generadores Word -> LibreOffice o Word local (solo PDF). Sin servicios cloud. El archivo Word se genera con python-docx. La conversión LibreOffice se probó en Linux; Word COM en Windows queda pendiente de verificación local. El PDF oficial de IATA no pudo descargarse en el entorno; se consultó su versión pública en el navegador y se recreó la estructura, sin logotipo ni afirmación de cumplimiento. Fuente: https://www.iata.org/en/programs/cargo/dangerous-goods/shippers-declaration/.

## Evidencias
20 pruebas automatizadas superadas; descargas HTTP de ambas modalidades y formatos, aislamiento, validaciones, historial y contenido Word. Renderizado e inspección visual de los ejemplos. Prueba de cuatro líneas aéreas: dos páginas. Los documentos históricos de v0.1/v0.2 no deben confundirse con la implementación actual. Falta integrar este suplemento al PDF final de la materia si se exige un documento único.
