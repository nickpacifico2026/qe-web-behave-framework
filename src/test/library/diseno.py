"""Validación de diseño: compara la pantalla real con la guía de diseño (config/diseno/<guia>.json).

La guía se arma desde el diseño (Figma o la página de diseño de la historia): tokens de color,
tipografía, medidas, textos y disposición por pantalla y por tamaño de pantalla (viewport).

Cada regla de una pantalla:
    {
      "nombre": "Botón Calcular",
      "selector": "@cotizador-calcular-btn",       # @x = [data-testid='x'] o #x ; o cualquier CSS
      "estilos": {"font-size": "16.8px", "font-weight": "700", "color": "#1A2233",
                  "font-family": "~Bricolage Grotesque", "border-top-left-radius": ">=25px"},
      "medidas": {"alto": "51", "ancho": "<=460"},    # px del elemento en pantalla (±1)
      "texto": "Calcular prima",                      # exacto; "re:..." = expresión regular
      "debajo_de": "form",                            # disposición: arriba/abajo/lado
      "ancho_como": "form",
      "todos": true,                                  # aplica a todos los elementos que coincidan
      "opcional": true,                               # si no existe, no falla
      "movil": {"estilos": {"font-size": "32px"}}     # cambios para un viewport concreto
    }

Comparadores: "16px" (±0.5 px), ">=48px", "<=460", "320..400", "~texto" (contiene), "#RRGGBB"
(colores comparados en hexadecimal), y valores exactos para el resto.
"""
import json
import os
import re

RUTA_GUIAS = os.path.join(os.getcwd(), "config", "diseno")
TOLERANCIA_PX = 0.5
TOLERANCIA_MEDIDA = 1.0

_JS_MEDIR = """
const sel = arguments[0], props = arguments[1], todos = arguments[2];
const lista = todos ? Array.from(document.querySelectorAll(sel)) : [document.querySelector(sel)].filter(Boolean);
return lista.map(el => {
  const cs = getComputedStyle(el), r = el.getBoundingClientRect();
  const estilos = {}; props.forEach(p => estilos[p] = cs.getPropertyValue(p));
  return {estilos: estilos, rect: {x: r.left, y: r.top, ancho: r.width, alto: r.height, abajo: r.bottom, derecha: r.right},
          texto: (el.innerText || el.value || '').trim(), visible: r.width > 0 && r.height > 0 && cs.visibility !== 'hidden'};
});
"""


class ErrorDiseno(AssertionError):
    pass


def selector_css(selector):
    """'@cotizador-calcular-btn' -> "[data-testid='cotizador-calcular-btn'], #cotizador-calcular-btn"."""
    if selector.startswith("@"):
        valor = selector[1:]
        return f"[data-testid='{valor}'], #{valor}"
    return selector


def cargar_guia(nombre):
    ruta = os.path.join(RUTA_GUIAS, nombre if nombre.endswith(".json") else nombre + ".json")
    if not os.path.exists(ruta):
        raise ErrorDiseno(f"No existe la guía de diseño {ruta}")
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _hex(valor):
    m = re.match(r"rgba?\(\s*(\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)", valor or "")
    if not m:
        return (valor or "").strip().upper()
    if m.group(4) is not None and float(m.group(4)) == 0:
        return "TRANSPARENT"
    return "#{:02X}{:02X}{:02X}".format(*(int(m.group(i)) for i in (1, 2, 3)))


def _numero(valor):
    m = re.search(r"-?\d+(?:\.\d+)?", str(valor))
    return float(m.group()) if m else None


def cumple(esperado, obtenido, tolerancia=TOLERANCIA_PX):
    """True si el valor obtenido cumple lo esperado según el comparador."""
    esperado, obtenido = str(esperado).strip(), str(obtenido).strip()
    if esperado.startswith("~"):
        return esperado[1:].strip().lower() in obtenido.lower()
    if esperado.startswith("re:"):
        return re.fullmatch(esperado[3:], obtenido) is not None
    if esperado.startswith("#"):
        return _hex(obtenido) == esperado.upper()
    if ".." in esperado:
        bajo, alto = (_numero(x) for x in esperado.split("..", 1))
        n = _numero(obtenido)
        return n is not None and bajo - tolerancia <= n <= alto + tolerancia
    for op in (">=", "<="):
        if esperado.startswith(op):
            e, n = _numero(esperado), _numero(obtenido)
            if n is None:
                return False
            return n >= e - tolerancia if op == ">=" else n <= e + tolerancia
    if re.fullmatch(r"-?\d+(?:\.\d+)?(px)?", esperado):
        e, n = _numero(esperado), _numero(obtenido)
        return n is not None and abs(n - e) <= tolerancia
    return esperado == obtenido


def _reglas_viewport(regla, viewport):
    """Aplica los cambios del viewport ('movil': {...}) sobre la regla base."""
    efectiva = {k: v for k, v in regla.items() if not isinstance(v, dict) or k in ("estilos", "medidas")}
    cambios = regla.get(viewport) or {}
    for clave, valor in cambios.items():
        if isinstance(valor, dict):
            efectiva[clave] = {**efectiva.get(clave, {}), **valor}
        else:
            efectiva[clave] = valor
    return efectiva


def preparar_viewport(driver, guia, viewport):
    ancho, alto = guia.get("viewports", {}).get(viewport, [1280, 900])
    try:   # Chrome/Edge: tamaño exacto del área visible
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride",
                               {"width": ancho, "height": alto, "deviceScaleFactor": 1, "mobile": viewport != "escritorio"})
    except Exception:  # noqa: BLE001 - Firefox u otro navegador: tamaño de ventana aproximado
        driver.set_window_size(ancho, alto + 120)
    driver.execute_script("return document.readyState")


def restaurar_viewport(driver):
    try:
        driver.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
    except Exception:  # noqa: BLE001
        pass


def evaluar(driver, guia, pantalla, viewport):
    """Lista de resultados {regla, propiedad, esperado, obtenido, ok} de una pantalla en un viewport."""
    reglas = guia.get("pantallas", {}).get(pantalla)
    if reglas is None:
        raise ErrorDiseno(f"La guía no tiene la pantalla '{pantalla}'. Pantallas: {list(guia.get('pantallas', {}))}")
    resultados = []

    def anotar(regla, propiedad, esperado, obtenido, ok):
        resultados.append({"regla": regla, "propiedad": propiedad, "esperado": str(esperado),
                           "obtenido": str(obtenido), "ok": ok})

    for base in reglas:
        regla = _reglas_viewport(base, viewport)
        if regla.get("solo") and viewport not in regla["solo"]:
            continue
        nombre, selector = regla.get("nombre", regla["selector"]), selector_css(regla["selector"])
        props = list((regla.get("estilos") or {}).keys())
        elementos = driver.execute_script(_JS_MEDIR, selector, props, bool(regla.get("todos")))
        elementos = [e for e in elementos if e["visible"]]
        if not elementos:
            if not regla.get("opcional"):
                anotar(nombre, "existe", "visible", "no encontrado", False)
            continue
        for i, el in enumerate(elementos):
            etiqueta = nombre if len(elementos) == 1 else f"{nombre} [{i + 1}]"
            for prop, esperado in (regla.get("estilos") or {}).items():
                obtenido = el["estilos"].get(prop, "")
                mostrado = _hex(obtenido) if str(esperado).startswith("#") else obtenido
                anotar(etiqueta, prop, esperado, mostrado, cumple(esperado, obtenido))
            for medida, esperado in (regla.get("medidas") or {}).items():
                obtenido = round(el["rect"][medida], 1)
                anotar(etiqueta, medida, esperado, obtenido, cumple(esperado, obtenido, TOLERANCIA_MEDIDA))
            if "texto" in regla:
                esperado = regla["texto"]
                ok = cumple(esperado, el["texto"]) if str(esperado).startswith(("re:", "~")) else el["texto"] == esperado
                anotar(etiqueta, "texto", esperado, el["texto"], ok)
            for relacion in ("debajo_de", "a_la_derecha_de", "ancho_como"):
                if relacion not in regla:
                    continue
                otros = driver.execute_script(_JS_MEDIR, selector_css(regla[relacion]), [], False)
                if not otros:
                    anotar(etiqueta, relacion, regla[relacion], "referencia no encontrada", False)
                    continue
                o, r = otros[0]["rect"], el["rect"]
                if relacion == "debajo_de":
                    ok, obtenido = r["y"] >= o["abajo"] - TOLERANCIA_MEDIDA, f"top {r['y']:.0f} / referencia termina en {o['abajo']:.0f}"
                elif relacion == "a_la_derecha_de":
                    ok, obtenido = r["x"] >= o["derecha"] - TOLERANCIA_MEDIDA, f"left {r['x']:.0f} / referencia termina en {o['derecha']:.0f}"
                else:
                    ok, obtenido = abs(r["ancho"] - o["ancho"]) <= 2, f"{r['ancho']:.0f} vs {o['ancho']:.0f}"
                anotar(etiqueta, relacion, regla[relacion], obtenido, ok)
    return resultados
