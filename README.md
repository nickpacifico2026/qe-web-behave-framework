# QE Web Framework – Behave + Selenium, dirigido por Excel

Framework BDD para pruebas web: **Behave** (Gherkin) + **Selenium** + datos en **Excel** + Page Object
Model en tres capas (objetos / acciones / steps). Además:

- **Validación de diseño** contra la guía de la historia (Figma o página de diseño): tipografía,
  colores, medidas, textos y disposición, en escritorio y móvil.
- **Ambientes** como en Postman (`{{baseUrl}}`) y despertar automático del servicio.
- **Evidencia Word** por caso (nombrada con la clave de Xray), reporte **HTML** y **JUnit**.
- **Cierre de ejecución**: carpeta de evidencias con la estructura del SharePoint y estados en la
  Test Execution de **Xray** que el QE ya creó (con vista previa y confirmación).
- Kit de **GitHub Copilot** (instrucciones, skills, agente y MCP) y **compuerta de buenas prácticas**.

Ejemplo incluido: **Aurora Vida – HU-01 Cotizador** (`@EjemploWeb`, 4 escenarios).

---

## 1. Requisitos

Python **3.12.x**, Google Chrome (o Edge/Firefox), Git, VS Code + GitHub Copilot.

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pip install -r tools\mcp_framework\requirements-mcp.txt
git config core.hooksPath .githooks          # activa la compuerta en cada commit
```

No copies el `venv` de otra PC. Si `Activate.ps1` está bloqueado, usa `.\venv\Scripts\python.exe`.
Diagnóstico: `.\venv\Scripts\python.exe tools\mcp_framework\server.py diagnosticar_entorno`.

## 2. Configuración

- `config/ambientes.json`: un bloque por ambiente (`local`, `dev`, `certi`; `prod` bloqueado) con
  `baseUrl` y `salud` (se llama antes de empezar hasta recibir 200: Render gratuito se duerme).
  Se elige con `AMBIENTE`; cualquier clave se sobrescribe por variable de entorno (`BASEURL`).
  **CERTI está vacío**: completa su `baseUrl`.
- `browser.properties`: `browser`, `headless`, `ignore_cert`, `driver_path`. En el pipeline mandan
  las variables `BROWSER` y `HEADLESS`. El driver se resuelve solo (Selenium Manager).
- Secretos solo por variable de entorno: `AZURE_STORAGE_ACCOUNT_KEY` (log en Azure Table),
  `DB_USER`/`DB_PASSWORD` (si `database.properties` → `Ejecutar = true`). Nunca en el código.

## 3. Ejecutar

```powershell
$env:AMBIENTE = "dev"
.\venv\Scripts\python.exe -m behave --tags=@EjemploWeb
.\venv\Scripts\python.exe -m behave --dry-run          # valida que todos los steps existan
```

Siempre por tag. Salidas: `src/test/reports/report-<fecha>/` (HTML + Word por caso) y `output.xml`.

## 4. Cómo se escribe una prueba

| Capa | Archivo | Contiene |
|---|---|---|
| Objetos | `pages/Objects/cotizadorObjects.py` | Solo locators: `btnCalcular = testid("cotizador-calcular-btn")` |
| Acciones | `pages/CotizadorPage.py` | `self.click(cotizadorObjects.btnCalcular, "Se da click en Calcular prima")` |
| Steps | `features/steps/steps_cotizador.py` | Solo orquestan |
| Datos | `resources/data/excel/cotizador_web.xlsx` | Una fila por caso (hoja **Leeme**) |

Excel: `Ejecutar`, `Caso de Prueba` (**clave de Xray**, `TAP-4234`), `Escenario`, `Precondiciones`,
`Resultado_Esperado`, `url` (`{{baseUrl}}/`) + columnas de la pantalla. Variables: `{{hoy-30a}}`
(fecha de hace 30 años), `{{hoy+30:dd/mm/aaaa}}` (en 30 días, con formato).

```gherkin
@EjemploWeb @xc-cotizador_web @pg-Cotizador
Scenario Outline: Cotización exitosa y contratar "<datos>"
  Given el usuario ingresa a la pantalla del excel "<datos>"
  When el usuario completa el cotizador con los datos "<datos>"
  And el usuario calcula la prima
  Then se muestra la cotización con sus primas y vencimiento "<datos>"
  And la pantalla "resultado" cumple la guía de diseño "hu01" en "movil"

  Examples:
    | datos |
    |     3 |
```

Con Copilot: `/de-historia-a-automatizacion` con la clave de Jira o la historia, la URL y la página de
diseño. Copilot propone análisis, escenarios, filas de Excel (las agrega **solo con tu "sí"**),
objetos, page y steps, los valida y los ejecuta por tag.

## 5. Validación de diseño

`config/diseno/hu01.json` traduce la página de diseño de la HU-01 (hace las veces de Figma) a reglas por
**pantalla** (`inicial`, `errores`, `resultado`) y **viewport** (`escritorio` 1280 px, `movil` 390 px):

```json
{"nombre": "Botón Calcular", "selector": "@cotizador-calcular-btn", "texto": "Calcular prima",
 "estilos": {"font-size": "16.8px", "font-weight": "700"}, "medidas": {"alto": "51"}}
```

- Step: `la pantalla "resultado" cumple la guía de diseño "hu01" en "movil"`. El Word muestra la tabla
  elemento / propiedad / esperado / obtenido y el escenario falla si algo no cumple.
- MCP: `revisar_diseno` (revisión rápida de la app) y `extraer_estilos` (lee estilos de la página de
  diseño para armar o ampliar la guía). Skill `/validar-diseno`.
- Una diferencia es un **hallazgo de diseño**: la guía solo cambia si cambió el diseño aprobado.

## 6. Xray y evidencias

Los **casos se registran a mano en Xray** y **el QE crea su Test Execution**. El framework no crea
nada en Xray: ordena las evidencias y cambia estados. Skill `/cerrar-ejecucion`:

1. `preparar_evidencias(TAP-4000, TAP-5000)` → `evidencias_sharepoint/TAP-4000/TAP-5000/TAP-4234.docx`,
   … + `resumen.md`/`resumen.csv`: arrastra la carpeta `TAP-4000` al SharePoint.
2. `actualizar_test_execution(TAP-5000)` → vista previa (qué pasa a PASSED/FAILED, casos de la TE sin
   ejecutar, casos ejecutados fuera de la TE) → tu "sí" → actualiza estados, comentario y evidencia.

Sin Copilot: `python tools/xray/evidencias.py --test-plan TAP-4000 --test-execution TAP-5000` y
`python tools/xray/xray_cloud.py --test-execution TAP-5000 --simular` (sin `--simular` escribe).
La **API Key de Xray** (la crea un administrador de Jira en Apps → Xray → API Keys) la pide VS Code
al iniciar el MCP y la guarda cifrada. `config/xray.json`: `jiraUrl` y equivalencia de ambientes.

## 7. GitHub Actions

`.github/workflows/pruebas-web.yml`: Chrome headless en `ubuntu-latest` → compuerta → `behave` por tag →
reportes y JUnit **aunque haya fallos** → carpeta para SharePoint (artefacto) → estados en la Test
Execution indicada. Manual (ambiente, tags, Test Plan, Test Execution) o programado en DEV.
Secrets: `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET`. Variables: `TAGS_REGRESION_WEB`, `XRAY_TEST_PLAN`,
`XRAY_TE_WEB_DEV`. Lanzar el workflow con la clave de la Test Execution es la confirmación.

## 8. Copilot, compuerta y Git

- `.github/copilot-instructions.md`, 12 skills (`/de-historia-a-automatizacion`, `/validar-diseno`,
  `/cerrar-ejecucion`, `/configurar-entorno`, `/subir-cambios`, …), agente *QE Automatizador Web* y MCP
  `framework-web` + `atlassian` (`.vscode/mcp.json`). Sin MCP, las herramientas corren en la terminal.
- Compuerta: `tools\mcp_framework\server.py --revisar --todo` (falla solo con errores nuevos).

```powershell
git checkout -b feature/HU-01-cotizador-web
git add . ; git commit -m "HU-01: escenarios web del cotizador"
git push -u origin feature/HU-01-cotizador-web    # luego Pull Request a develop
```

Datos siempre ficticios: nada de datos de clientes reales en Excel, features ni commits.
