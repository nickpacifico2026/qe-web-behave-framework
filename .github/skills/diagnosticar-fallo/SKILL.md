---
name: diagnosticar-fallo
description: Diagnostica por qué falló un escenario del framework Behave (locator, sincronización, dato de Excel, ambiente o bug real) a partir del último reporte. Úsalo cuando un escenario sale en rojo o como skipped sin explicación.
argument-hint: "[tag o nombre del escenario, opcional]"
---

# Diagnosticar un fallo

## 1. Obtener el resultado

- `ultimo_resultado` → escenarios fallidos, paso, error, `detalle_paso`, `step_python`
  (archivo:línea del step), capturas y carpeta del reporte.
- Si no hay resultado o es de otra ejecución, pide permiso y usa `ejecutar_escenarios(tag)`.

## 2. Clasificar la causa (elige UNA y justifícala)

| Señal | Causa probable | Qué revisar |
|---|---|---|
| `No se encontró el elemento (...) en 10 s`, `TimeoutException` | **Locator** cambió o es frágil | `explorar_pagina(url)` / `explorar_tras_steps` y compara con el locator de la page |
| `se esperaba 'A' y se obtuvo 'B'` | **Verificación**: la app mostró otra cosa | Captura del Word: ¿dato del Excel o posible bug? |
| Falla intermitente, `ElementClickInterceptedException`, `StaleElementReferenceException` | **Sincronización** | Falta `WebDriverWait` o hay un loader/overlay |
| `KeyError` con nombre de columna, `IndexError`, "no existe la fila" | **Dato de Excel** | `validar_fila_excel` y `leer_excel(archivo, hoja, fila)` |
| Escenario sale skipped sin haber fallado | Fila con `Ejecutar = NO` | `leer_excel(..., fila)` |
| `ModuleNotFoundError`, `SyntaxError`, `AmbiguousStep`, sin JSON de resultados | **Framework/entorno** | `diagnosticar_entorno`, `validar_features(usar_behave=True)` y skill `resolver-error-python` |
| `session not created`, versión de ChromeDriver | **Driver/navegador** | Versión de Chrome vs `browser.properties` y webdriver-manager |
| `no cumple el diseño en N de M puntos` | **Hallazgo de diseño** (o guía desactualizada) | Tabla esperado/obtenido del Word; `revisar_diseno` y `extraer_estilos` sobre la página de diseño para confirmar el valor correcto |
| `Variables sin valor en la columna ...` | `{{variable}}` sin definir | `config/ambientes.json` y `AMBIENTE` |
| `no respondió 200 en .../health` antes de empezar | Ambiente caído o dormido | Abrir la URL; subir `espera_despertar_seg` |
| El sistema responde distinto al resultado esperado con datos correctos | **Posible bug** | Documenta pasos, dato, esperado vs obtenido y captura |

## 3. Corregir o reportar

- Locator, espera o dato: propone el cambio concreto (archivo y línea). Corrige solo
  si el usuario lo aprueba y vuelve a ejecutar el tag.
- Posible bug o hallazgo de diseño: no "arregles" la prueba ni la guía para que pase. Redacta el
  defecto con pasos, dato usado (sin claves), esperado, obtenido y ruta de la evidencia.
- Si el MCP `atlassian` está disponible, ofrece crear el Bug en Jira: muestra el borrador y créalo
  **solo con el "sí" del QE**.

Nunca muestres contraseñas, tokens ni datos personales completos en la respuesta.
