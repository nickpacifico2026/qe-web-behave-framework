---
name: revisar-buenas-practicas
description: Revisa que el código del framework cumpla las buenas prácticas y el patrón de diseño (Page Object con context, locators en pages/Objects, esperas explícitas, evidencia, datos en Excel, steps delgados, sin secretos) y que un cambio no introduzca infracciones nuevas. Úsalo después de cada cambio, antes de un commit o PR, o cuando pidan evaluar la calidad del framework.
argument-hint: "[cambios | todo | lista de archivos]"
---

# Revisar buenas prácticas

## Cuándo

- **Siempre** al terminar de modificar código (feature, step, page o library).
- Antes de sugerir un commit o un PR.
- Cuando pidan una evaluación del framework completo.

## Cómo

1. `revisar_buenas_practicas(alcance="cambios")` para lo modificado (usa git).
   - Para archivos puntuales: `alcance="archivos", archivos=[...]`.
   - Para evaluar todo: `alcance="todo"`.
2. Lee `aprobado`:
   - `false` → hay **errores nuevos**. Corrígelos antes de dar la tarea por terminada.
     No los ocultes ni los agregues a la línea base.
   - `true` → informa los avisos nuevos y propone la mejora, sin bloquear.
3. Los hallazgos con `nuevo: false` son deuda registrada en la línea base: menciónalos
   solo si el usuario pidió una evaluación completa.

## Cómo corregir cada regla

| Regla | Corrección |
|---|---|
| COM-FALLA-SILENCIADA | En el `except`, deja evidencia y `raise AssertionError("mensaje claro")` |
| COM-SLEEP | Esperas de `BasePage` (`self.visible`, `self.click`) o `WebDriverWait(...).until(EC....)` |
| WEB-PAGE-CONTEXT | `class XPage(BasePage):` (hereda el `__init__` que recibe `context`) |
| WEB-LOCATOR-EN-LINEA / WEB-LOCATOR-EN-PAGE | Locator en `pages/Objects/<pantalla>Objects.py` (`txtEmail = (By.ID, "...")`) y en la page `self.escribir(loginObjects.txtEmail, ...)` |
| WEB-XPATH-ABSOLUTO / POSICIONAL | id → name → atributo estable → texto (`explorar_pagina` sugiere uno) |
| WEB-SIN-EVIDENCIA | Usar `self.click` / `self.escribir` / `self.evidencia(texto)` de `BasePage` |
| WEB-COLUMNA-LITERAL | Constante en `excelObjects.py` y uso `excelObjects.columnX` |
| WEB-STEP-UI | Mover la interacción al Page Object |
| COM-COMPUERTA-EJECUTAR | `if context.ejecutar == "SI":` y en el Then `else: context.state = "NO-EXECUTED"` |
| COM-URL-EN-CODIGO | La URL va en la columna `url` del Excel |
| COM-STEP-DUPLICADO / SIN-DEFINIR | `buscar_step` y reutilizar el texto exacto |
| COM-SECRETO | Quitar el valor; usar Key Vault o variables de entorno (`AZURE_STORAGE_ACCOUNT_KEY`, `DB_USER`, `DB_PASSWORD`). Avisar al líder: la clave debe rotarse |

## Línea base

La línea base (`tools/mcp_framework/linea_base_buenas_practicas.json`) guarda la deuda
conocida para que no bloquee. Solo el líder técnico la actualiza
(`actualizar_linea_base=True`), normalmente después de pagar deuda. El agente nunca la
actualiza por su cuenta para que una revisión pase.
