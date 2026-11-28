from selenium.common.exceptions import (ElementClickInterceptedException, ElementNotInteractableException,
                                        TimeoutException)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

import re

import src.test.library.word_generate as generateWord
from src.test.library import config_ambiente, diseno
from src.test.library.excel_reader import data


class BasePage:
    """Base de todos los Page Objects.

    Centraliza lo que cada página hacía por su cuenta:
      - esperas explícitas (nunca time.sleep ni implicitly_wait),
      - evidencia en el Word en cada acción,
      - lectura de la fila del Excel (con variables {{baseUrl}}, {{hoy-18a}}, {{hoy+30:dd/mm/aaaa}}),
      - verificaciones que FALLAN de verdad (AssertionError con mensaje claro),
      - validación de diseño contra config/diseno/<guia>.json.

    Capas:
        pages/Objects/<pantalla>Objects.py  -> SOLO los elementos (locators)
        pages/<Pantalla>Page.py             -> SOLO las acciones, usando esos elementos
        features/steps/*.py                 -> SOLO orquestan las acciones

    Uso en una página:
        import src.test.pages.Objects.cotizadorObjects as cotizadorObjects

        class CotizadorPage(BasePage):
            def calcular(self):
                self.click(cotizadorObjects.btnCalcular, "Se da click en Calcular prima")
    """

    TIMEOUT = 15

    def __init__(self, context):
        self.context = context
        self.driver = context.driver

    # ---------- datos ----------
    def get_data(self):
        return data(self.context.excel, self.context.hoja)

    def dato(self, datos, columna):
        """Valor de la columna para la fila <datos> (1 = primera fila de datos), con {{variables}} resueltas."""
        valor = self.get_data()[int(datos) - 1][columna]
        resuelto, faltantes = config_ambiente.resolver(valor, {}, getattr(self.context, "variables_ambiente", {}) or {})
        if faltantes:
            raise AssertionError(f"Variables sin valor en la columna '{columna}' (fila {datos}): "
                                 + ", ".join("{{" + f + "}}" for f in faltantes) + ". Defínelas en config/ambientes.json")
        return resuelto

    # ---------- esperas ----------
    def _esperar(self, locator, condicion, timeout=None):
        segundos = timeout or self.TIMEOUT
        try:
            return WebDriverWait(self.driver, segundos).until(condicion(locator))
        except TimeoutException:
            self.evidencia(f"No se encontró el elemento {locator} en {segundos} s")
            raise AssertionError(f"No se encontró el elemento {locator} en {segundos} s")

    def visible(self, locator, timeout=None):
        return self._esperar(locator, EC.visibility_of_element_located, timeout)

    def clickeable(self, locator, timeout=None):
        return self._esperar(locator, EC.element_to_be_clickable, timeout)

    def presente(self, locator, timeout=None):
        return self._esperar(locator, EC.presence_of_element_located, timeout)

    # ---------- navegación ----------
    def abrir(self, url, descripcion="Se ingresa a la URL"):
        self.driver.get(url)
        self.evidencia(descripcion)

    # ---------- acciones con evidencia ----------
    def click(self, locator, descripcion):
        elemento = self.presente(locator)
        try:
            self.clickeable(locator).click()
        except (ElementClickInterceptedException, ElementNotInteractableException):
            # Controles personalizados (radio oculto tras su etiqueta, overlays): click por JavaScript
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", elemento)
        self.evidencia(descripcion)

    def escribir(self, locator, texto, descripcion):
        campo = self.visible(locator)
        campo.clear()
        campo.send_keys(texto)
        self.evidencia(descripcion)

    def escribir_fecha(self, locator, fecha_iso, descripcion):
        """Fecha en formato aaaa-mm-dd. Funciona con <input type="date"> (cualquier idioma del navegador)
        y con campos de texto (se escribe dd/mm/aaaa)."""
        campo = self.visible(locator)
        if (campo.get_attribute("type") or "").lower() == "date":
            self.driver.execute_script(
                "const el = arguments[0];"
                "Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, arguments[1]);"
                "el.dispatchEvent(new Event('input', {bubbles: true}));"
                "el.dispatchEvent(new Event('change', {bubbles: true}));", campo, fecha_iso)
        else:
            anio, mes, dia = fecha_iso.split("-")
            campo.clear()
            campo.send_keys(f"{dia}/{mes}/{anio}")
        self.evidencia(descripcion)

    def seleccionar(self, locator, valor, descripcion):
        """<select>: por value; si no, por texto visible exacto; si no, por texto que contenga el valor."""
        select = Select(self.visible(locator))
        try:
            select.select_by_value(str(valor))
        except Exception:  # noqa: BLE001 - se intenta por texto
            opciones = [o for o in select.options if o.text.strip() == str(valor)] or \
                       [o for o in select.options if str(valor) in o.text]
            if not opciones:
                raise AssertionError(f"El valor '{valor}' no existe en la lista. Opciones: {[o.text for o in select.options]}")
            select.select_by_visible_text(opciones[0].text)
        self.evidencia(descripcion)

    def texto(self, locator, timeout=None):
        return self.visible(locator, timeout).text.strip()

    # ---------- verificaciones ----------
    def verificar_texto(self, locator, esperado, descripcion):
        obtenido = self.texto(locator)
        if obtenido != esperado:
            self.evidencia(f"FALLÓ: {descripcion}")
            raise AssertionError(f"{descripcion}: se esperaba '{esperado}' y se obtuvo '{obtenido}'")
        self.evidencia(descripcion)

    def verificar_texto_contiene(self, locator, esperado, descripcion):
        obtenido = self.texto(locator)
        if esperado not in obtenido:
            self.evidencia(f"FALLÓ: {descripcion}")
            raise AssertionError(f"{descripcion}: se esperaba que contenga '{esperado}' y se obtuvo '{obtenido}'")
        self.evidencia(descripcion)

    def verificar_formato(self, locator, patron, descripcion):
        """El texto del elemento cumple la expresión regular (p. ej. montos 'S/ 1,652.38')."""
        obtenido = self.texto(locator)
        if not re.search(patron, obtenido):
            self.evidencia(f"FALLÓ: {descripcion}")
            raise AssertionError(f"{descripcion}: '{obtenido}' no cumple el formato {patron}")
        self.evidencia(descripcion)

    # ---------- diseño ----------
    def validar_diseno(self, guia, pantalla, viewport):
        """Compara la pantalla con la guía de diseño (config/diseno/<guia>.json) en un viewport
        (escritorio, movil). Deja en el Word la tabla esperado/obtenido y falla si algo no cumple."""
        definicion = diseno.cargar_guia(guia)
        diseno.preparar_viewport(self.driver, definicion, viewport)
        try:
            resultados = diseno.evaluar(self.driver, definicion, pantalla, viewport)
            self.evidencia(f"Diseño '{pantalla}' en {viewport}")
        finally:
            diseno.restaurar_viewport(self.driver)
        fallas = [r for r in resultados if not r["ok"]]
        generateWord.agregar_tabla(
            f"Validación de diseño: {pantalla} ({viewport}) - {len(resultados) - len(fallas)}/{len(resultados)} OK",
            ["Elemento", "Propiedad", "Esperado", "Obtenido", "Resultado"],
            [[r["regla"], r["propiedad"], r["esperado"], r["obtenido"], "OK" if r["ok"] else "NO CUMPLE"] for r in resultados])
        self.context.resultado_diseno = resultados
        if fallas:
            detalle = "; ".join(f"{f['regla']} {f['propiedad']}: esperado {f['esperado']}, obtenido {f['obtenido']}"
                                for f in fallas[:8])
            raise AssertionError(f"La pantalla '{pantalla}' ({viewport}) no cumple el diseño en "
                                 f"{len(fallas)} de {len(resultados)} puntos: {detalle}")

    # ---------- evidencia ----------
    def evidencia(self, texto):
        generateWord.send_text(texto)
        self.context.nameImg.append(generateWord.add_image_to_word(self.driver))
