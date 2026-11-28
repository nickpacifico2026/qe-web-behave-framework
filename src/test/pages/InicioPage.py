import src.test.library.word_generate as generateWord
import src.test.pages.Objects.excelObjects as excelObjects
from src.test.library import resultados
from src.test.pages.BasePage import BasePage


class InicioPage(BasePage):
    """Inicio común de todo caso: lee la fila del Excel, prepara el Word y abre la URL."""

    def lectura_excel(self, datos):
        ejecucion = self.dato(datos, excelObjects.columnEjecucion)
        escenario = self.dato(datos, excelObjects.columnEscenario)
        self.context.nameEscenario = f"{escenario}-{datos}"
        # Clave del caso en Xray: columna 'Caso de Prueba' o inicio del 'Escenario' (TAP-4234 - ...)
        caso = self.get_data()[int(datos) - 1].get(excelObjects.columnCP, "")
        self.context.CasoPrueba = resultados.clave_xray(caso) or resultados.clave_xray(escenario) or caso
        return ejecucion

    def inicializar_word(self, datos):
        generateWord.crear_tabla_inicio(self.context.CasoPrueba or self.context.nameEscenario,
                                        self.dato(datos, excelObjects.columnPrecondiciones),
                                        self.dato(datos, excelObjects.columnResultadoEsperado), self.context)

    def abrir_url(self, datos):
        self.abrir(self.dato(datos, excelObjects.columnURL), "Se ingresa a la URL")
