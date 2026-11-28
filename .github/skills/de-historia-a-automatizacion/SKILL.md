---
name: de-historia-a-automatizacion
description: Lleva una historia de usuario de punta a punta en el framework web (Behave + Selenium) — análisis QA, diseño de escenarios, datos de Excel, automatización, validación de calidad y ejecución — con pausas para que el QE apruebe. Úsalo cuando peguen una historia completa y pidan probarla o automatizarla.
argument-hint: "[clave de Jira (AUR-12) o historia pegada + URL de la pantalla + página de diseño]"
---

# De historia a automatización (framework web)

Recorre las etapas en orden. **Detente en cada ⏸ y espera la respuesta del QE**: él es
responsable de qué se prueba; tú haces el trabajo pesado.

## Etapa 0 — Entrada

Necesitas: la historia con sus criterios, la URL de la pantalla (`{{baseUrl}}/ruta`), la **página de
diseño o Figma** de la historia, y si la pantalla está detrás del login, el **tag de un escenario
existente** que llegue hasta ahí. Si falta algo, pregúntalo en un solo mensaje.

Si el QE da una **clave de Jira** y el MCP `atlassian` está disponible, lee la historia de Jira en vez
de pedir que la pegue. Esa clave va como tag en la línea del `Feature` (`@AUR-12`).

## Etapa 1 — Análisis (skill `analizar-historia`)

Produce el diagnóstico, las reglas RN-01..n y las preguntas al PO.
⏸ **Pausa:** "¿Seguimos con estas reglas o esperas respuesta del PO?". Si hay bloqueantes,
recomienda no automatizar todavía.

## Etapa 2 — Diseño (skill `disenar-escenarios`)

Escenarios con técnica, capa, prioridad y regla de origen.
- Los escenarios de capa **API** no se implementan aquí: entrégalos como lista para el
  framework de servicios.
- Los **manuales** se listan para ejecución manual.
⏸ **Pausa:** "¿Apruebas estos escenarios de UI para automatizar?"

## Etapa 3 — Datos de prueba

1. `info_framework` y `leer_excel` para ver la hoja y sus columnas.
2. **Claves de Xray:** los casos se registran a mano en Xray. Si el QE aún no lo hizo, redáctale el
   texto de cada caso para registrarlo y pídele las claves (`TAP-4234`) para la columna `Caso de Prueba`.
3. Arma las filas (todas las columnas; `Ejecutar = SI`; `url = {{baseUrl}}/...`; fechas relativas como
   `{{hoy-30a}}`; `Escenario`, `Precondiciones`, `Resultado_Esperado` completos). Columnas nuevas:
   agrégalas en `excelObjects.py` y avisa al QE (las columnas no se crean solas).
4. `agregar_filas_excel` **sin** `confirmacion` → vista previa.
⏸ **Pausa:** "¿Agrego estas N filas a `<archivo>` / `<hoja>`?". Solo con un "sí" → `confirmacion=<código>`.
Luego `validar_fila_excel` por cada fila.

## Etapa 4 — Automatización (skill `automatizar-escenario-web`)

- Locators reales: `explorar_pagina(url)` para pantallas públicas;
  `explorar_tras_steps(tag, hasta_paso)` para pantallas detrás del login.
- `buscar_step` antes de crear cada step; reutiliza el texto exacto de los existentes.
- Feature, page y steps con el patrón del framework (ver `.github/copilot-instructions.md`).
- **Diseño:** si la historia trae diseño, valida cada estado de pantalla con el step
  `la pantalla "<pantalla>" cumple la guía de diseño "<guia>" en "<viewport>"` (skill `validar-diseno`).

## Etapa 5 — Calidad

1. `validar_features(tag)` → `ok: true`.
2. `revisar_buenas_practicas(alcance="cambios")` → `aprobado: true`. Si no, corrige.

## Etapa 6 — Ejecución y entrega

1. ⏸ "¿Ejecuto el tag @X ahora?" → `ejecutar_escenarios(tag)`.
2. Si falla, skill `diagnosticar-fallo`: distingue error de la prueba de posible defecto.
3. Entrega final:
   - Matriz regla → escenario → capa → estado (automatizado / API pendiente / manual).
   - Archivos creados o modificados.
   - Resultado de la ejecución y ruta del reporte HTML y de los Word de evidencia.
   - Preguntas al PO pendientes, posibles defectos y hallazgos de diseño.
4. Ofrece cerrar la ejecución (skill `cerrar-ejecucion`): evidencias para SharePoint y estados en la
   Test Execution que el QE creó en Xray (con vista previa y confirmación).
