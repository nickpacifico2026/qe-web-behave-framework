# Framework de automatización web — Behave + Selenium (Python)

Repo de pruebas UI dirigido por Excel, con Page Object Model en tres capas, validación de diseño
contra la guía (Figma / página de diseño), evidencias Word y cierre de ejecución en Xray.
Responde siempre en español.

## Estructura

| Carpeta | Contenido |
|---|---|
| `src/test/features/*.feature` | Escenarios Gherkin (palabras clave Given/When/Then/And) |
| `src/test/features/steps/*.py` | Steps: solo orquestan (instancian la page y llaman métodos) |
| `src/test/features/environment.py` | Hooks: navegador por escenario, Word, reporte HTML, resultados para Xray |
| `src/test/pages/BasePage.py` | Esperas, evidencia, lectura del Excel con `{{variables}}`, verificaciones y `validar_diseno` |
| `src/test/pages/Objects/<pantalla>Objects.py` | **Solo elementos** (locators). `testid("x")` = `[data-testid='x']` o `#x` |
| `src/test/pages/<Pantalla>Page.py` | **Solo acciones** de la pantalla; sin `By.` |
| `src/test/pages/Objects/excelObjects.py` | Nombres de columnas del Excel |
| `src/test/library/diseno.py` | Motor de validación de diseño |
| `config/ambientes.json` | Un bloque por ambiente (`local`, `dev`, `certi`, `prod` bloqueado): `baseUrl`, `salud` |
| `config/diseno/<guia>.json` | Guía de diseño por pantalla y viewport (tipografía, colores, medidas, textos) |
| `config/xray.json` | `jiraUrl` y equivalencia `AMBIENTE` → Test Environment |
| `src/test/resources/data/excel/*.xlsx` | Datos de prueba (hoja **Leeme** en cada uno) |
| `browser.properties` | Navegador, `headless`, `ignore_cert`, `driver_path` (variables `BROWSER`, `HEADLESS` mandan) |

Ejecutar (PowerShell, desde la raíz):
`$env:AMBIENTE="dev"; .\venv\Scripts\python.exe -m behave --tags=@<Tag>`.
Antes de la primera prueba se llama a `salud` hasta recibir 200 (Render gratuito se duerme).

## Datos (obligatorio respetarlo)

- Cada escenario es `Scenario Outline` con `Examples: | datos |` y dos tags: `@xc-<Excel>` y `@pg-<Hoja>`.
- `<datos>` = número de fila (1 = primera fila debajo del encabezado).
- El primer Given es `el usuario ingresa a la pantalla del excel "<datos>"`: lee la fila, prepara el
  Word y abre la `url`. Todos los steps envuelven su lógica en `if context.ejecutar == "SI":`.
- Columnas fijas: `Ejecutar, Caso de Prueba, Escenario, Precondiciones, Resultado_Esperado, url` +
  las de la pantalla (constantes en `excelObjects.py`; nunca el nombre suelto).
- **Clave de Xray:** `Caso de Prueba` = `TAP-4234` (o el `Escenario` empieza con `TAP-4234 - ...`).
  Nombra el Word de evidencia y se usa para actualizar la Test Execution.
- `url` siempre `{{baseUrl}}/ruta`. Variables en cualquier columna: del ambiente (`{{baseUrl}}`) o
  dinámicas: `{{hoy}}`, `{{hoy+30}}`, `{{hoy-30a}}` (hace 30 años), `{{hoy+30:dd/mm/aaaa}}` (con formato).
- Datos siempre ficticios. Nunca usuarios, claves ni datos reales en Excel, código o commits.

## Patrón: tres capas

| Capa | Archivo | Contiene | No contiene |
|---|---|---|---|
| Objetos | `pages/Objects/<pantalla>Objects.py` | Solo locators, como constantes | Lógica, esperas, clics |
| Page | `pages/<Pantalla>Page.py` | Acciones con los helpers de `BasePage` | `By.`, `find_element`, `WebDriverWait`, `try/except` |
| Step | `features/steps/steps_<modulo>.py` | Orquesta: instancia la page y llama acciones | Selenium |

Ejemplo vigente: `Objects/cotizadorObjects.py` + `CotizadorPage.py` + `steps_cotizador.py`.

```python
# pages/Objects/cotizadorObjects.py  -> SOLO elementos
from src.test.library.localizar import testid
btnCalcular = testid("cotizador-calcular-btn")
lblPrimaMensual = testid("cotizador-prima-mensual-text")
```

Prefijos: `txt`, `btn`, `lnk`, `chk`, `rdb`, `cmb`, `lbl`, `tbl`. Locators en este orden:
`data-testid` (`testid()`) → `By.ID` → `By.NAME` → `aria-label` → CSS/XPath por texto.
Nunca XPath absoluto ni posicional.

Helpers de `BasePage`:

| Helper | Qué hace |
|---|---|
| `self.dato(datos, columna)` | Valor de la fila con `{{variables}}` resueltas |
| `self.escribir(loc, texto, desc)` / `self.click(loc, desc)` | Espera, actúa y deja evidencia (click con respaldo JS para controles personalizados) |
| `self.escribir_fecha(loc, "aaaa-mm-dd", desc)` | Fechas en `<input type=date>` o de texto |
| `self.seleccionar(loc, valor, desc)` | `<select>` por value o por texto |
| `self.verificar_texto` / `verificar_texto_contiene` / `verificar_formato` | Fallan con esperado vs obtenido |
| `self.validar_diseno(guia, pantalla, viewport)` | Compara con `config/diseno/<guia>.json`; tabla esperado/obtenido en el Word |
| `self.evidencia(texto)` | Texto + captura en el Word |

Reglas: evidencia en cada acción relevante; esperas explícitas (prohibido `time.sleep` e
`implicitly_wait`); las verificaciones fallan de verdad (nunca capturar una excepción solo para
imprimirla); ningún `By.` en una page (compuerta WEB-LOCATOR-EN-PAGE).

## Validación de diseño

- La guía `config/diseno/hu01.json` sale de la página de diseño de la historia (hace las veces de
  Figma): tokens de color, tipografía, medidas y textos por **pantalla** (`inicial`, `errores`,
  `resultado`) y **viewport** (`escritorio` 1280, `movil` 390).
- Step: `la pantalla "<pantalla>" cumple la guía de diseño "<guia>" en "<viewport>"`.
- Herramientas: `extraer_estilos(url, selectores)` sobre la página de diseño para armar o ampliar
  la guía; `revisar_diseno(url, guia, pantalla, viewport)` para una revisión rápida de la app.
- Si un valor no coincide, es un **hallazgo de diseño**: no cambies la guía para que pase. Solo se
  cambia la guía si cambió el diseño aprobado (con la fuente).

## Jira, Xray y evidencias

- Casos: se registran **a mano** en Xray. Nunca crees casos ni Test Executions. Si el QE aún no
  registró un caso, puedes redactarle el texto para que lo registre y pedirle la clave.
- Cierre de ejecución (skill `cerrar-ejecucion`):
  - `preparar_evidencias(test_plan, test_execution)` → `evidencias_sharepoint/<TestPlan>/<TestExecution>/<CLAVE>.docx`
    + `resumen.md`/`resumen.csv`, lista para arrastrar al SharePoint (local).
  - `actualizar_test_execution(test_execution)` → cambia estados en la Test Execution que el QE creó:
    primero vista previa, luego la pregunta al QE y solo con su "sí" la confirmación.
- La HU se lee de Jira con el MCP `atlassian` (si está aprobado). Escribir en Jira (Bug, comentario)
  solo con borrador y "sí" del QE.
- La API Key de Xray la pide VS Code al iniciar el MCP; nunca en archivos ni en el chat.

## Excel (con confirmación del QE)

- Las filas se agregan con `agregar_filas_excel`: sin `confirmacion` → vista previa; preguntas al QE;
  solo con su "sí" → `confirmacion=<código>`. Solo agrega al final, guarda respaldo en `.respaldo_excel/`.
- Nunca modifiques ni borres filas existentes ni edites el .xlsx con otra herramienta.

## Steps

- Antes de crear un step, `buscar_step`: dos steps con el mismo texto rompen la carga (`AmbiguousStep`).
- Steps delgados; nada de `find_element` en los steps.

## Skills disponibles

| Pedido del QE | Skill |
|---|---|
| Pega una historia o una clave de Jira y quiere automatizarla | `de-historia-a-automatizacion` |
| Solo quiere el análisis QA de una historia | `analizar-historia` |
| Quiere los escenarios y la cobertura | `disenar-escenarios` |
| Trae un escenario Gherkin listo para automatizar | `automatizar-escenario-web` |
| Quiere validar una pantalla contra el diseño / Figma | `validar-diseno` |
| Quiere registrar resultados en Xray o preparar evidencias | `cerrar-ejecucion` |
| Algo falló | `diagnosticar-fallo` |
| Revisar calidad antes de un commit | `revisar-buenas-practicas` |
| Empieza en el proyecto o algo no instala / no abre | `configurar-entorno` |
| Pega un error o log de la terminal | `resolver-error-python` |
| Quiere subir su trabajo (commit, push y PR) | `subir-cambios` |
| Quiere actualizar su rama, hacer merge o tiene un conflicto | `trabajar-con-git` |

## Atajos con `/` en el chat

| Atajo | Para qué |
|---|---|
| `/configurar-entorno` | Revisar y crear o reutilizar el ambiente virtual |
| `/de-historia-a-automatizacion` | De historia de usuario a escenarios ejecutados |
| `/validar-diseno` | Comparar pantallas con la guía de diseño |
| `/cerrar-ejecucion` | Evidencias para SharePoint + estados en la Test Execution de Xray |
| `/resolver-error-python` | Entender un error del log y dónde está |
| `/subir-cambios` | Compuerta + rama + commit + push + descripción del PR |
| `/trabajar-con-git` | Actualizar la rama con develop, merge y conflictos |

Si el QE no da un dato que la skill necesita (URL, hoja, historia, Test Execution), pregúntalo en un solo mensaje.

## Git (obligatorio)

- Nunca trabajes en `develop` ni `main`: rama `feature/HU-<n>-<descripcion>`.
- El trabajo termina con `git push` y Pull Request a `develop`.
- No propongas `--force`, `--no-verify` ni commits de `venv/`, reportes, evidencias o secretos.

## Compuerta de calidad (obligatoria)

Después de **cada** cambio de código ejecuta `revisar_buenas_practicas(alcance="cambios")`.
Si `aprobado` es `false`, corrige los errores nuevos. Nunca actualices la línea base para que pase.
La misma revisión corre en el pre-commit y en el pipeline.

## Herramientas MCP (`framework-web`)

`info_framework`, `listar_steps`, `buscar_step`, `validar_features`, `leer_excel`, `validar_fila_excel`,
`agregar_filas_excel`, `explorar_pagina`, `explorar_tras_steps`, `revisar_diseno`, `extraer_estilos`,
`ejecutar_escenarios`, `ultimo_resultado`, `preparar_evidencias`, `actualizar_test_execution`,
`revisar_buenas_practicas`, `diagnosticar_entorno`. Úsalas en lugar de suponer.

### Si las herramientas MCP no están disponibles

Con `Chat › MCP: Access = registry` el servidor puede no cargarse: ejecuta la misma herramienta en la
terminal (devuelve el mismo JSON). Argumentos `clave=valor`; no hace falta activar el venv.

| Herramienta | Comando en terminal |
|---|---|
| `info_framework` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py info_framework` |
| `buscar_step` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py buscar_step texto="el usuario calcula la prima"` |
| `validar_features` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py validar_features tag=EjemploWeb` |
| `leer_excel` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py leer_excel archivo=cotizador_web hoja=Cotizador fila=1` |
| `validar_fila_excel` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py validar_fila_excel archivo=cotizador_web hoja=Cotizador fila=1` |
| `agregar_filas_excel` | Filas en `.respaldo_excel\filas-pendientes.json` y `... agregar_filas_excel archivo=cotizador_web hoja=Cotizador filas=@.respaldo_excel\filas-pendientes.json` (vista previa); tras el "sí", lo mismo + `confirmacion=<código>` |
| `explorar_pagina` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py explorar_pagina url="{{baseUrl}}/"` |
| `revisar_diseno` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py revisar_diseno url="{{baseUrl}}/" pantalla=inicial viewport=movil` |
| `extraer_estilos` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py extraer_estilos url="<página de diseño>" selectores="h1,@cotizador-calcular-btn"` |
| `ejecutar_escenarios` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py ejecutar_escenarios tag=EjemploWeb` |
| `ultimo_resultado` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py ultimo_resultado` |
| `preparar_evidencias` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py preparar_evidencias test_plan=TAP-4000 test_execution=TAP-5000` |
| `actualizar_test_execution` | `... actualizar_test_execution test_execution=TAP-5000` (vista previa); tras el "sí", lo mismo + `confirmacion=<código>`. Requiere `XRAY_CLIENT_ID`/`XRAY_CLIENT_SECRET` |
| `revisar_buenas_practicas` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py revisar_buenas_practicas alcance=cambios` |
| `diagnosticar_entorno` | `.\venv\Scripts\python.exe tools\mcp_framework\server.py diagnosticar_entorno` |
