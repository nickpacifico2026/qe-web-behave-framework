# Ejemplo sobre el cotizador de Aurora Vida (HU-01). Datos: src/test/resources/data/excel/cotizador_web.xlsx
# Ejecutar:  $env:AMBIENTE="dev"; .\venv\Scripts\python.exe -m behave --tags=@EjemploWeb
Feature: Ejemplo web - cotizador de seguro de vida

  @EjemploWeb @xc-cotizador_web @pg-Cotizador_diseno
  Scenario Outline: La pantalla inicial cumple el diseño "<datos>"
    Given el usuario ingresa a la pantalla del excel "<datos>"
    Then la pantalla "inicial" cumple la guía de diseño "hu01" en "escritorio"
    And la pantalla "inicial" cumple la guía de diseño "hu01" en "movil"

    Examples:
      | datos |
      |     1 |

  @EjemploWeb @xc-cotizador_web @pg-Cotizador_campos_obligatorios
  Scenario Outline: Campos obligatorios "<datos>"
    Given el usuario ingresa a la pantalla del excel "<datos>"
    When el usuario calcula la prima
    Then se muestran los mensajes de campos obligatorios
    And la pantalla "errores" cumple la guía de diseño "hu01" en "escritorio"

    Examples:
      | datos |
      |     2 |

  @EjemploWeb_ @xc-cotizador_web @pg-Cotizador
  Scenario Outline: Cotización exitosa y contratar "<datos>"
    Given el usuario ingresa a la pantalla del excel "<datos>"
    When el usuario completa el cotizador con los datos "<datos>"
    And el usuario calcula la prima
    Then se muestra la cotización con sus primas y vencimiento "<datos>"
    And la pantalla "resultado" cumple la guía de diseño "hu01" en "escritorio"
    And la pantalla "resultado" cumple la guía de diseño "hu01" en "movil"
    When el usuario contrata la cotización
    Then la página Ingresar muestra el número de cotización

    Examples:
      | datos |
      |     3 |

  @EjemploWeb @xc-cotizador_web @pg-Cotizador
  Scenario Outline: Edad fuera de rango "<datos>"
    Given el usuario ingresa a la pantalla del excel "<datos>"
    When el usuario completa el cotizador con los datos "<datos>"
    And el usuario calcula la prima
    Then se muestra el mensaje de la regla de negocio "<datos>"

    Examples:
      | datos |
      |     4 |
