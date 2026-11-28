# Elementos de la pantalla Cotizador (HU-01). Identificadores tomados del diseño:
# localizar.testid("x") busca [data-testid='x'] o #x, así sirve para cualquiera de los dos.
from src.test.library.localizar import testid

# Formulario
txtFechaNacimiento = testid("cotizador-fecha-nacimiento-input")
rdbFumadorSi = testid("cotizador-fumador-si-radio")
rdbFumadorNo = testid("cotizador-fumador-no-radio")
cmbSumaAsegurada = testid("cotizador-suma-asegurada-select")
cmbPlazo = testid("cotizador-plazo-select")
btnCalcular = testid("cotizador-calcular-btn")

# Mensajes
lblErrorFecha = testid("cotizador-fecha-nacimiento-error-msg")
lblErrorFumador = testid("cotizador-fumador-error-msg")
lblErrorSuma = testid("cotizador-suma-asegurada-error-msg")
lblErrorPlazo = testid("cotizador-plazo-error-msg")
lblErrorNegocio = testid("cotizador-error-msg")
lblPanelVacio = testid("cotizador-vacio-msg")

# Resultado
lblPrimaMensual = testid("cotizador-prima-mensual-text")
lblPrimaAnual = testid("cotizador-prima-anual-text")
lblResumenEdad = testid("cotizador-resumen-edad-text")
lblResumenFumador = testid("cotizador-resumen-fumador-text")
lblResumenSuma = testid("cotizador-resumen-suma-asegurada-text")
lblResumenPlazo = testid("cotizador-resumen-plazo-text")
lblNumeroCotizacion = testid("cotizador-numero-text")
lblFechaCotizacion = testid("cotizador-fecha-cotizacion-text")
lblFechaVencimiento = testid("cotizador-fecha-vencimiento-text")
btnContratar = testid("cotizador-contratar-btn")

# Página Ingresar (destino de Contratar)
lblIngresarCotizacion = testid("ingresar-cotizacion-text")
lnkIngresarVolver = testid("ingresar-volver-link")
