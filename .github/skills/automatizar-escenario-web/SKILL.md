---
name: automatizar-escenario-web
description: Automatiza un escenario web en el framework Behave + Selenium (feature, steps, page object, columnas de Excel y evidencia Word). Úsalo cuando pidan automatizar, implementar o agregar un caso o flujo de pantalla.
argument-hint: "[escenario en Gherkin o descripción del flujo + URL]"
---

# Automatizar un escenario web

Sigue los pasos en orden. No escribas código antes del paso 3.

## 1. Entender el pedido

Necesitas: el escenario (Gherkin o descripción), la **URL** de la pantalla y la **hoja de Excel**
que usará. Si falta la URL o la hoja, haz UNA sola pregunta concreta. Si te dan una
descripción, redacta el Gherkin primero y pide confirmación.

## 2. Revisar el repo con el MCP

1. `info_framework` → tags, Excel y hojas existentes, problemas abiertos.
2. Por cada línea del Gherkin, `buscar_step`. Si existe, reutiliza el texto exacto.
   Si hay uno parecido, ajusta tu Gherkin a ese texto.
3. `leer_excel` del archivo y hoja → confirma las columnas disponibles.

## 3. Obtener locators reales

- `explorar_pagina(url)` devuelve los elementos con su locator sugerido `(By.X, "valor")`.
  Esos locators van en el archivo de objetos de la pantalla, no en la page.
  Prefiere los que no están marcados `fragil`.
- Si la pantalla está detrás del login u otros pasos previos, usa
  `explorar_tras_steps(tag, hasta_paso)`: ejecuta un escenario existente (p. ej. `@Login`)
  y captura la pantalla después del paso indicado.
- Si no existe un escenario que llegue a esa pantalla, pide al usuario el HTML del
  componente (DevTools → clic derecho → Copy element) y deriva los locators de ahí.
  Nunca inventes un id.

## 4. Escribir los archivos

1. **Feature** en `src/test/features/<modulo>.feature`:
   - `Scenario Outline` + `Examples: | datos |`.
   - Tags: uno funcional (`@Login`), `@xc-<Excel>` y `@pg-<Hoja>`.
   - El primer Given es `el usuario ingresa a la pantalla del excel "<datos>"` (lee la fila y abre la `url`).
   - Tag de la HU de Jira en la línea del `Feature` (`@AUR-12`).
2. **Excel**: filas con `agregar_filas_excel` (vista previa → "sí" del QE → confirmación). `url` con
   `{{baseUrl}}`, clave de Xray en `Caso de Prueba`. Si faltan columnas, dile al QE cuáles agregar y
   agrega las constantes en `excelObjects.py`.
3. **Objetos** en `src/test/pages/Objects/<modulo>Objects.py`: solo los locators como constantes
   con prefijo por tipo. Si la pantalla tiene identificadores de automatización (`data-testid`), usa
   `testid("cotizador-calcular-btn")`; si no, `(By.ID, "monto")`. Si el archivo ya existe, agrega sin duplicar.
4. **Page** en `src/test/pages/<Modulo>Page.py`: `class <Modulo>Page(BasePage)`, sin `By.` y
   cada acción en una línea con los helpers (`self.escribir`, `self.escribir_fecha`, `self.seleccionar`,
   `self.click`, `self.verificar_texto`, `self.verificar_formato`, `self.dato`). Ya traen espera explícita, evidencia y
   `AssertionError`: no repitas `WebDriverWait` ni `try/except` en la page.
5. **Steps** en `src/test/features/steps/steps_<modulo>.py`: delgados, con `if context.ejecutar == "SI":`.
6. **Diseño** (si la historia lo trae): agrega el step de guía de diseño en los estados clave de la
   pantalla, en `escritorio` y `movil` (skill `validar-diseno`).

## 5. Validar antes de ejecutar

1. `validar_features(tag="<TagFuncional>")` → debe devolver `ok: true`.
   Si hay pasos sin definir o duplicados, corrígelos.
2. `validar_fila_excel(archivo, hoja, fila)` por cada fila del Examples.
3. Opcional: `validar_features(tag, usar_behave=True)` para detectar errores de import.
4. `revisar_buenas_practicas(alcance="cambios")` → debe dar `aprobado: true`.
   Si no, corrige los errores nuevos (skill `revisar-buenas-practicas`).

## 6. Ejecutar y reportar

- `ejecutar_escenarios(tag="<TagFuncional>")`. Ejecuta solo por tag.
- Si falla, usa la skill `diagnosticar-fallo`.
- Entrega al usuario: archivos creados o modificados, filas agregadas, resultado (pasados/fallidos),
  hallazgos de diseño y la ruta del reporte HTML.
- Ofrece cerrar la ejecución (skill `cerrar-ejecucion`).
