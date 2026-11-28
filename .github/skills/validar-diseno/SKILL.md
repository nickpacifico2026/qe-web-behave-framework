---
name: validar-diseno
description: Valida una pantalla web contra su diseño (Figma o la página de diseño de la historia) — tipografía, colores, medidas, textos y disposición en escritorio y móvil — y arma o amplía la guía config/diseno/<guia>.json. Úsalo cuando pidan revisar el diseño, comparar con Figma o detectar diferencias visuales.
argument-hint: "[URL de la pantalla] [página de diseño o Figma] [pantalla: inicial | errores | resultado]"
---

# Validar el diseño de una pantalla

La guía de diseño (`config/diseno/<guia>.json`) es la fuente de verdad: tokens de color, tipografía,
medidas y textos por **pantalla** (estado) y **viewport** (`escritorio` 1280 px, `movil` 390 px).

## 1. ¿Existe la guía?

- Si existe (`config/diseno/hu01.json`), sigue en el paso 2.
- Si no, ármala desde el diseño:
  1. `extraer_estilos(url="<página de diseño>", selectores=["h1", "@<testid>", ...])` sobre la **página de
     diseño** (o el Figma exportado): devuelve fuente, tamaño, peso, colores, bordes y medidas.
  2. Arma una regla por elemento importante (titular, campos, botones, mensajes, montos), copiando
     el formato de `hu01.json` (`_como_se_usa` explica los comparadores: `16px`, `>=48`, `#RRGGBB`…).
  3. Muestra la guía propuesta al QE y créala **solo con su "sí"**. Anota la fuente en `_fuente`.

## 2. Revisión rápida (sin escribir escenarios)

`revisar_diseno(url="{{baseUrl}}/", guia="hu01", pantalla="inicial", viewport="escritorio")` y luego
en `movil`. Sirve para pantallas que se ven sin acciones. Los estados que requieren acciones
(errores, resultado) se validan con escenarios.

## 3. En los escenarios

Después de llegar al estado, el step:
`la pantalla "<pantalla>" cumple la guía de diseño "<guia>" en "<viewport>"`.
Deja en el Word una tabla elemento / propiedad / esperado / obtenido / resultado y falla con el detalle.

## 4. Si algo no cumple

- Es un **hallazgo de diseño**: repórtalo con elemento, propiedad, esperado (con su token, p. ej.
  "Noche #1F2B4D"), obtenido, viewport y la tabla del Word.
- Nunca cambies la guía para que la prueba pase. Solo se actualiza si el diseño aprobado cambió,
  con la fuente (versión del diseño) y el "sí" del QE.
- Fuentes (`font-family`) que no cargan en el pipeline pueden dar diferencias de medidas: confirma
  con la evidencia antes de reportar.
