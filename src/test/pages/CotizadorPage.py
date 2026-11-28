import src.test.pages.Objects.cotizadorObjects as cotizadorObjects
import src.test.pages.Objects.excelObjects as excelObjects
from src.test.pages.BasePage import BasePage

# Textos del diseño (HU-01): se validan tal cual
MENSAJES_OBLIGATORIOS = {
    "fecha": "Ingresa tu fecha de nacimiento.",
    "fumador": "Indica si fumas.",
    "suma": "Elige la suma asegurada.",
    "plazo": "Elige el plazo.",
}
FORMATO_MONTO = r"S/ \d{1,3}(,\d{3})*\.\d{2}"


class CotizadorPage(BasePage):
    """Acciones de la pantalla Cotizador. Los elementos viven en Objects/cotizadorObjects.py."""

    def completar(self, datos):
        """Completa solo los campos que tienen valor en el Excel (vacío = se deja sin llenar)."""
        fecha = self.dato(datos, excelObjects.columnFechaNacimiento)
        if fecha:
            self.escribir_fecha(cotizadorObjects.txtFechaNacimiento, fecha, f"Se ingresa la fecha de nacimiento {fecha}")
        fumador = self.dato(datos, excelObjects.columnFumador).strip().lower()
        if fumador:
            opcion = cotizadorObjects.rdbFumadorSi if fumador in ("si", "sí") else cotizadorObjects.rdbFumadorNo
            self.click(opcion, f"Se marca fumador: {fumador}")
        suma = self.dato(datos, excelObjects.columnSumaAsegurada)
        if suma:
            self.seleccionar(cotizadorObjects.cmbSumaAsegurada, suma, f"Se elige la suma asegurada {suma}")
        plazo = self.dato(datos, excelObjects.columnPlazo)
        if plazo:
            self.seleccionar(cotizadorObjects.cmbPlazo, plazo, f"Se elige el plazo {plazo}")

    def calcular(self):
        self.click(cotizadorObjects.btnCalcular, "Se da click en Calcular prima")

    def verificar_obligatorios(self):
        self.verificar_texto(cotizadorObjects.lblErrorFecha, MENSAJES_OBLIGATORIOS["fecha"], "Mensaje de fecha obligatoria")
        self.verificar_texto(cotizadorObjects.lblErrorFumador, MENSAJES_OBLIGATORIOS["fumador"], "Mensaje de fumador obligatorio")
        self.verificar_texto(cotizadorObjects.lblErrorSuma, MENSAJES_OBLIGATORIOS["suma"], "Mensaje de suma obligatoria")
        self.verificar_texto(cotizadorObjects.lblErrorPlazo, MENSAJES_OBLIGATORIOS["plazo"], "Mensaje de plazo obligatorio")

    def verificar_resultado(self, datos):
        self.verificar_formato(cotizadorObjects.lblPrimaMensual, FORMATO_MONTO, "Prima mensual con formato S/ 0,000.00")
        self.verificar_formato(cotizadorObjects.lblPrimaAnual, FORMATO_MONTO, "Prima anual con formato S/ 0,000.00")
        self.verificar_formato(cotizadorObjects.lblNumeroCotizacion, r"\S+", "Se muestra el número de cotización")
        vencimiento = self.dato(datos, excelObjects.columnVencimientoEsperado)
        if vencimiento:
            self.verificar_texto_contiene(cotizadorObjects.lblFechaVencimiento, vencimiento,
                                          f"Vence el {vencimiento} (30 días)")

    def verificar_mensaje_negocio(self, datos):
        self.verificar_texto(cotizadorObjects.lblErrorNegocio, self.dato(datos, excelObjects.columnMensajeEsperado),
                             "Mensaje de regla de negocio")

    def contratar(self):
        self.context.numero_cotizacion = self.texto(cotizadorObjects.lblNumeroCotizacion)
        self.click(cotizadorObjects.btnContratar, "Se da click en Contratar")

    def verificar_ingresar(self):
        self.verificar_texto_contiene(cotizadorObjects.lblIngresarCotizacion, self.context.numero_cotizacion,
                                      "La página Ingresar muestra el número de cotización")
