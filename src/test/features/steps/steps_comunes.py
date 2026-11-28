from behave import given, then

from src.test.library.util_web import get_tag_value
from src.test.pages.BasePage import BasePage
from src.test.pages.InicioPage import InicioPage


@given('el usuario ingresa a la pantalla del excel "{datos}"')
def step_ingresa_pantalla(context, datos):
    context.excel = get_tag_value(context.tags, "xc-") + ".xlsx"
    context.hoja = get_tag_value(context.tags, "pg-")
    context.datos = str(datos)
    inicio = InicioPage(context)
    context.ejecutar = inicio.lectura_excel(datos)
    if context.ejecutar == "SI":
        context.state = None
        inicio.inicializar_word(datos)
        inicio.abrir_url(datos)
    else:
        context.state = "NO-EXECUTED"


@then('la pantalla "{pantalla}" cumple la guía de diseño "{guia}" en "{viewport}"')
def step_cumple_diseno(context, pantalla, guia, viewport):
    if context.ejecutar == "SI":
        BasePage(context).validar_diseno(guia, pantalla, viewport)
