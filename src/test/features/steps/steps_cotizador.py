from behave import then, when

from src.test.pages.CotizadorPage import CotizadorPage


@when('el usuario completa el cotizador con los datos "{datos}"')
def step_completa_cotizador(context, datos):
    if context.ejecutar == "SI":
        CotizadorPage(context).completar(datos)


@when('el usuario calcula la prima')
def step_calcula_prima(context):
    if context.ejecutar == "SI":
        CotizadorPage(context).calcular()


@then('se muestran los mensajes de campos obligatorios')
def step_mensajes_obligatorios(context):
    if context.ejecutar == "SI":
        CotizadorPage(context).verificar_obligatorios()


@then('se muestra la cotización con sus primas y vencimiento "{datos}"')
def step_muestra_cotizacion(context, datos):
    if context.ejecutar == "SI":
        CotizadorPage(context).verificar_resultado(datos)


@then('se muestra el mensaje de la regla de negocio "{datos}"')
def step_mensaje_negocio(context, datos):
    if context.ejecutar == "SI":
        CotizadorPage(context).verificar_mensaje_negocio(datos)


@when('el usuario contrata la cotización')
def step_contrata(context):
    if context.ejecutar == "SI":
        CotizadorPage(context).contratar()


@then('la página Ingresar muestra el número de cotización')
def step_ingresar(context):
    if context.ejecutar == "SI":
        CotizadorPage(context).verificar_ingresar()
