# Laboratorio de la primera vista: módulo de prioridades

Rama de exploración. No se publica ni se fusiona: GitHub Pages sirve solo `main`, y esta carpeta no cambia ningún archivo del sitio.

## Qué se probó

Cinco alternativas al módulo de la derecha de la portada, más la versión publicada como control. Cada página es una copia exacta de `/index.html` en la que solo cambia ese módulo (lo genera `build.py`), así que todo se ve sobre la primera vista real: misma cabecera, mismo titular, mismos botones y mismo fondo.

Restricciones respetadas en las seis:

- Solo tres campos: Cliente, Probabilidad de pago y Qué hacer.
- Los mismos cuatro registros: CLI-0001 92 % Cobrar hoy, CLI-0002 71 % Llamar esta semana, CLI-0003 45 % Ofrecer acuerdo de pago, CLI-0004 9 % Mensaje automático.
- Sin KPIs, filtros, gráficos adicionales ni cifras nuevas. Se conservan el título "Prioridades", la etiqueta "Datos simulados" y el enlace "Ver un ejemplo completo".
- Marca: Manrope, azul marino institucional, ámbar como acento, sin imágenes de stock ni bibliotecas de iconos.

![Comparativa de la primera vista](capturas/comparativa-1440.webp)

## Las seis opciones

| Opción | Idea | Qué cambia para el visitante |
|---|---|---|
| Control | Tabla navy con barras ámbar (publicada) | Referencia mínima de calidad. |
| A. Instrumento | El módulo es una pieza de vidrio mecanizado: la luz sigue al cursor por la superficie y el canto, y cada probabilidad se lee en una escala graduada con aguja. | Sensación de precisión y rigor técnico sin añadir datos. Las agujas barren una sola vez al cargar. |
| B. Escala | Las filas se colocan a la altura de su probabilidad en una escala vertical. Al cargar suben hasta su lugar, como las barras del isotipo. | La distancia entre clientes se ve: 92 y 71 están cerca, 45 y 9 muy lejos. Al pasar el cursor se ilumina el tramo de cada cliente. |
| C. Motor | Un momento orquestado: llegan cuatro clientes sin orden, el modelo calcula, la tabla se reordena sola y aparece qué hacer. Después queda quieta. | Muestra la propuesta de valor en tres segundos: de una cartera sin orden a una decisión. Botón discreto para repetir. |
| D. Agenda | La misma información leída desde la acción: primero qué hacer, luego con quién y con qué probabilidad. Porcelana con banda navy, iconos dibujados a mano y una tira de diez puntos con relleno parcial. | Habla el idioma del jefe de cobranza: es la agenda de su equipo. La lectura es la más rápida de todas. |
| E. Capas | Cada cliente es una capa de vidrio navy. La primera está abierta con un anillo de probabilidad; las demás quedan detrás con su canto legible. Elegir otra reacomoda las capas; el conjunto se inclina con el cursor. | Lo más espectacular y táctil. Invita a explorar, pero muestra el detalle de un cliente a la vez. |

Animaciones (WebP animado, se ven en GitHub): [A](capturas/a-instrumento-animacion.webp), [B](capturas/b-escala-animacion.webp), [C](capturas/c-motor-animacion.webp), [D](capturas/d-agenda-animacion.webp), [E](capturas/e-capas-animacion.webp). Estados de interacción y móvil: `capturas/*-interaccion.webp` y `capturas/*-390.webp`.

## Evaluación

Puntuaciones de 0 a 10. Son ESTIMACIONES de criterio experto (diseño, CRO y psicología del comprador B2B), no resultados medidos.

| Criterio | Control | A. Instrumento | B. Escala | C. Motor | D. Agenda | E. Capas |
|---|---|---|---|---|---|---|
| Impacto visual | 7 | 8 | 8 | 8 | 7 | 9 |
| Capacidad de cautivar | 5 | 7 | 8 | 9 | 6 | 8 |
| Claridad inmediata | 9 | 9 | 7 | 8 | 10 | 6 |
| Diferenciación | 5 | 7 | 9 | 8 | 7 | 9 |
| Autoridad corporativa | 8 | 9 | 8 | 8 | 7 | 8 |
| Confianza | 8 | 9 | 8 | 8 | 8 | 7 |
| Experiencia de usuario | 8 | 8 | 7 | 8 | 9 | 7 |
| Coherencia con la marca | 9 | 9 | 8 | 9 | 7 | 8 |
| Potencial de conversión comercial | 7 | 8 | 7 | 8 | 8 | 7 |
| Promedio | 7,3 | 8,2 | 7,8 | 8,2 | 7,7 | 7,7 |

Por qué no ganan B, D y E:

- B diferencia mucho, pero exige leer un tipo de gráfico nuevo. Un gerente de finanzas lo entiende; un dueño de comercio quizá no en cinco segundos. Además alarga el módulo.
- D es la más clara, pero la porcelana se aleja del módulo navy que hoy da autoridad a la marca y se parece más a una aplicación SaaS que a una consultora.
- E impresiona, pero esconde tres de los cuatro detalles detrás de un clic. Para un comprador conservador la inclinación puede leerse como efecto, no como rigor.

## Medido frente a estimado

- Resultados medidos: ninguno. HECHO: la portada no tiene analítica instalada (el único script de `index.html` es el JSON-LD), no hay pruebas A/B y Quórum Risk aún no tiene clientes ni reuniones atribuibles a la portada.
- Todo lo que dice "potencial de conversión" es ESTIMACIÓN. Con el tráfico actual, una prueba A/B no llegaría a una diferencia significativa en semanas.
- Validación barata y posible ahora: una prueba de cinco segundos con cinco personas del perfil comprador (finanzas, cartera o cobranza). Se muestra el control o la opción C durante cinco segundos y se pregunta qué hace la empresa y si agendarían una reunión.

## Recomendación

La opción C (Motor) es la que tiene más probabilidades de conseguir una reunión. Es la única que demuestra la propuesta de valor en lugar de decorar el resultado: el visitante ve cómo una cartera sin orden se convierte en una lista de decisiones, que es exactamente lo que vende Quórum Risk ("convertir mucha matemática en una decisión fácil"). Termina en un estado tan claro y sobrio como el control, conserva el módulo navy y no añade información. El movimiento ocurre una sola vez, respeta "movimiento reducido" y funciona sin JavaScript.

A (Instrumento) empata en promedio y es la alternativa conservadora: más autoridad y precisión, menos historia. Si el fundador prefiere no tener movimiento automático en la portada, A es la elección.

Sobre el control: la mejora de C es ESTIMADA (promedio 8,2 frente a 7,3; conversión 8 frente a 7). No es una mejora demostrada. Si la prueba de cinco segundos no muestra que C se entiende al menos igual de bien que el control, se conserva el control.

## Cómo verlo

Desde la raíz del repositorio:

```
python3 design-lab/hero-dashboard/build.py
python3 -m http.server 8080
```

Abrir `http://localhost:8080/design-lab/hero-dashboard/`. Cada página tiene una barra inferior para saltar entre opciones; desaparece con `?captura`.

Para regenerar capturas y comprobaciones (Python Playwright, Chrome o Chromium, Pillow, ffmpeg y una copia local de Manrope):

```
QR_FONTS=/ruta/google-fonts/ofl CHROME=/usr/bin/google-chrome python3 design-lab/hero-dashboard/capture.py
QR_FONTS=/ruta/google-fonts/ofl CHROME=/usr/bin/google-chrome python3 design-lab/hero-dashboard/checks.py
```

## Comprobaciones

`resultados-comprobaciones.txt`: 0 fallos en 6 opciones. Incluye, a 1440, 390 y 360 px, ausencia de errores de JavaScript y de desbordamiento horizontal; que los tres campos y los cuatro registros estén visibles; el enlace al ejemplo completo; contraste del texto del módulo sobre su fondo real (mínimo 5,17:1); estado final con movimiento reducido y foco visible en cada control. Es una comprobación de regresión con Chromium, no una declaración de conformidad WCAG. Las capturas usan Manrope local; no se hizo ninguna petición externa.

## Archivos

| Ruta | Contenido |
|---|---|
| `build.py` | Genera las seis páginas desde `/index.html` |
| `lab.css` | Barra de navegación del laboratorio |
| `<opción>/module.html`, `module.css`, `module.js` | Fuente de cada propuesta |
| `<opción>/index.html` | Página generada |
| `capture.py`, `checks.py` | Capturas, animaciones y comprobaciones |
| `capturas/` | Primera vista a 1440 y 390 px, estados de interacción, animaciones y comparativa |
| `REFERENCIAS.md` | Fuentes consultadas y qué se tomó de cada una |
