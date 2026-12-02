# Benchmark competitivo y decisiones de diseño (Fase II, Paso A)

Issue: #5. Fecha de la revisión: 2 de diciembre de 2026. Las páginas se abrieron en un navegador real (Chrome, 1440 px de ancho, portada y primer tramo de scroll). Los datos de tipografía y color provienen de la lectura automática del DOM (Firecrawl, extracción de marca) y se contrastaron con lo visto en pantalla. Donde ambos difieren, se indica.

## 1. Competidores estudiados

| # | Empresa | URL | Segmento | Tipografía (declarada) | Paleta observada | Composición y navegación |
|---|---|---|---|---|---|---|
| 1 | Zest AI | https://www.zest.ai | Riesgo crediticio con ML | Inter y Aktiv Grotesk | Azul marino #151F33, dorado apagado #C4A876, blanco | Portada oscura con interfaz de producto flotante; barra de navegación en píldora; tarjetas con borde dorado y esquinas de 24 px; muro de logos de bancos |
| 2 | Quantexa | https://www.quantexa.com | Inteligencia de decisión financiera | Grotesca propia (Switzer) | Morado #3A1961 con degradado, turquesa #19E5C0 como botón | Portada en degradado morado; tarjetas redondeadas de 16 px; fotografía editorial; banda de logos (HSBC y otros); insignia de analista |
| 3 | Dataiku | https://www.dataiku.com | ML aplicado a negocio | Signifier (serif, titulares), Untitled Sans, DM Mono | Verde profundo #06312E, menta #3EDAB2, papel cálido | Portada verde oscuro y luego fondo papel; capturas reales del producto; etiquetas pequeñas en monoespaciada; esquinas de 4 px |
| 4 | Scienaptic AI | https://www.scienaptic.ai | Decisión crediticia para cooperativas | Helvetica y Arial | Un solo acento naranja #E8792A, blanco y negro | Titular enorme en negro sobre blanco; esquinas rectas; banda negra con lista de capacidades separadas por barras |
| 5 | Provenir | https://www.provenir.com | Plataforma de decisión de riesgo y fraude | Inter (declarada) | Morado muy oscuro #120226, magenta #E0007A | Portada oscura con brillo magenta; botón en píldora con resplandor; tarjetas de cifras grandes; muro de logos (BBVA y otros); diagrama orbital |
| 6 | Elder Research | https://www.elderresearch.com | Consultora boutique de ciencia de datos | Urbane | Gris #EDEDED, carmesí #EA0D49, azul petróleo | Esquinas rectas; barra de anuncio; navegación flotante; indicador de secciones numerado a la derecha; vídeo como pieza central |
| 7 | Moody's | https://www.moodys.com | Investigación y datos de riesgo | Financier Display (serif) y GT America | Azul marino #0A1264, azul #005EFF | Portada en bloque azul marino; listado de publicaciones con fecha y etiquetas con borde fino; estructura de publicación editorial |

Notas de método y límites:
- Moody's: la primera extracción apuntó a una URL interna que devolvió 404; los datos de marca provienen de la cabecera común y la portada se revisó directamente en el navegador.
- Provenir: en mi navegador los titulares se vieron con una serif de reserva, lo que sugiere que la fuente web no cargó en esa sesión. Se registra la tipografía declarada, no la vista.
- Quantexa y Elder Research: las capturas muestran elementos aún cargando (animaciones de entrada). Las conclusiones usan solo lo visible de forma estable.
- No se revisaron páginas interiores ni versiones móviles de los competidores. Es una revisión de portada, no un análisis exhaustivo.
- No se copian textos, logos ni imágenes de terceros.

## 2. Hallazgos visuales relevantes

1. **Dominio del fondo oscuro con acento luminoso.** Cuatro de siete (Zest, Quantexa, Dataiku, Provenir) abren con portada oscura y un acento brillante (dorado, turquesa, menta, magenta).
2. **Muros de logos de grandes marcas en casi todos.** Quórum Risk no puede usar este recurso (no se inventan ni se publican clientes). La prueba de credibilidad debe venir del método, de los casos reproducibles y de la claridad, no de logos.
3. **La interfaz de producto como imagen principal** (Zest, Dataiku). Quórum ya tiene un equivalente propio y verificable: la tabla de cartera priorizada con datos simulados. Es el activo visual más específico que existe hoy en la web.
4. **Solo dos usan serif de titular** (Dataiku, Moody's). Moody's lo usa con estructura de publicación; Dataiku, junto a una monoespaciada técnica. Ninguna boutique del sector revisado tiene una identidad de informe o libro mayor.
5. **Cifras grandes como prueba** (Provenir). Las cifras de Quórum son sobrias y están en los casos técnicos (85,4 % frente a 49,7 %; 70 %, 3,2 veces; AUC 0,78). Se pueden visualizar sin inventar datos.
6. **Esquinas.** Hay dos familias: muy redondeadas y píldoras (Zest, Quantexa, Provenir) y rectas (Scienaptic, Elder). Las rectas se leen más serias y más cercanas a la analítica.
7. **Riesgo propio detectado en la web actual:** azul marino casi negro con ámbar (#11171F y #F2BC69) y tarjetas con borde sobre portada oscura. Es la misma combinación general de Zest AI y encaja en el patrón de "portada oscura con acento". La web actual, con tarjetas repetidas del mismo estilo, tiene además poco carácter propio. Capturas: `screenshots/00-actual-1440.png` y `00-actual-390.png`.

Espacio libre identificado: una identidad que parezca una firma de investigación aplicada (informe, libro mayor, cifras tabulares) o un instrumento de medición, y no una plataforma de software.

## 3. Las dos direcciones

Son estructuralmente distintas, no solo de color:

| Dimensión | A. Informe | B. Tablero |
|---|---|---|
| Navegación | Membrete superior | Riel lateral fijo con el logo |
| Estructura de página | Columna única con el titular de cada sección en el margen izquierdo (como un documento de investigación) | Bandas a ancho completo con retícula de instrumento |
| Portada | Titular a ancho completo; texto y exhibit de cartera debajo | Titular a la izquierda; consola de datos a sangre a la derecha |
| Servicios | Índice con filas separadas por filetes | Matriz de celdas con filetes de 1 px |
| Casos | Dos hallazgos con cifras destacadas en el texto | Dos paneles con barras de comparación |
| Cómo empezamos | Tres columnas con cifras en serif | Línea de tiempo con nodos |
| Preguntas | Lista de grupos desplegables | Tres columnas |
| Esquinas, sombras | 0 px, sin sombras | 0 px, sin sombras |
| Tipografía | Cardo (titulares) y Source Sans 3 (texto y tablas) | Fira Sans (titulares) e Inter (texto y cifras) |
| Color | Papel salvia #E8ECE4, tinta verdosa #12201A, azul tinta #1E3A8A | Petróleo #0B4652, fondo #F3F6F6, ámbar #F2BC69 (el del logo) |

## 4. Skills efectivamente utilizadas

| Skill | Uso real |
|---|---|
| Frontend Design (skill instalada) | Usada. Guio la composición y, sobre todo, la autocrítica. Su lista de patrones genéricos detectó problemas en mis primeras versiones (ver sección 5) y las corregí antes de documentar. |
| Anti UI Slop (awesome-copilot) | Leído su SKILL.md. Aplicado su criterio principal: partir del producto y del contenido existente, y cerrar con una pasada de render y revisión. No se instaló ni se usó el servicio de pago UIZZE. |
| Impeccable | Leído el README del repositorio. Aplicados sus señalamientos de patrones habituales (Inter para todo, serif fina con acento en cursiva sobre crema, tarjetas anidadas, texto gris sobre color). No se ejecutó `npx impeccable install` (la red del entorno está cerrada y no se verificó su licencia completa). Por tanto no hubo detector automático. |
| Taste Skill | **No utilizada.** La URL indicada en el mandato (`github.com/tasteskill/tasteskill`) devuelve 404. Necesita la URL correcta. |
| Awesome DESIGN.md, Canvas Design | No utilizadas en este paso. Se reemplazó el uso de referencias de diseño por el benchmark de competidores reales que pidió la sección 15. |
| Web Design Guidelines (Vercel) | No consultadas. Se aplicaron comprobaciones propias equivalentes (foco, anclas, encabezados, desbordes). |
| Playwright | Usado como biblioteca de Python (Chromium sin interfaz) para capturas y pruebas. No se usó `playwright-cli`. Agent Browser no se utilizó. |
| WCAG 2.2 AA | Aplicado como criterio: contraste calculado, foco visible, teclado, estructura de encabezados. No se hizo auditoría con lector de pantalla ni con una herramienta automática de accesibilidad. |
| Caveman, Grill Me, Find Skills, Screenshot to Code | No utilizadas. |

## 5. Decisiones de diseño y justificación

Autocrítica con Frontend Design (primera versión frente a la final):

| Problema detectado en la primera versión | Corrección |
|---|---|
| A: papel crema, serif de alto contraste y acento terracota. Es la combinación más repetida en páginas generadas. | Papel salvia, tinta verdosa y azul tinta. Referencia al libro mayor, no al papel crema. |
| B: casi negro con un verde ácido como único acento. Es el segundo patrón más repetido. | Petróleo #0B4652 en superficies oscuras y el ámbar del propio logo como único acento. Continuidad con la identidad existente. |
| Numeración 01 a 07 en secciones que no son una secuencia (A) y en el menú y la lista de problemas (B). | Eliminada. Se conserva solo donde el contenido es una secuencia: "Cómo empezamos" y los tres principios de confidencialidad, que ya venían numerados. |
| Etiquetas en mayúsculas con espaciado amplio. | Etiquetas en minúscula y negrita, con tamaño mayor. |
| Flecha añadida al final de cada enlace. | Eliminada. El enlace se distingue por subrayado. |
| Acento en una sola frase del titular (cursiva y color). | Titular uniforme; la segunda frase baja a una nueva línea sin cambio de estilo (en B conserva un tono más profundo, ver riesgo abajo). |
| B: Inter como única familia. | Fira Sans en titulares e Inter en texto y cifras. Inter queda como familia de apoyo, no de personalidad. |

Otras decisiones:
- **Logo sin modificar.** En ambos conceptos se coloca sobre un fondo oscuro (membrete en A, riel en B) para usar el SVG existente tal cual. Una variante para fondo claro no forma parte de este paso y quedaría como propuesta separada.
- **La tabla de cartera es la imagen principal** de ambas portadas. Se conserva con datos simulados y su etiqueta.
- **Esquinas rectas y sin sombras.** Evitan el aspecto de tarjetas de plantilla de software y coinciden con el tono de analítica.
- **Los gráficos de B usan solo cifras ya publicadas** en los casos (85,4 % y 49,7 %; 70 % y 3,2 veces). La barra de "promedio" del segundo caso se dibuja a 70/3,2 (21,9 %) por derivación aritmética del texto aprobado; no se imprime ese valor y el gráfico lleva una descripción accesible. Si esa derivación no se acepta, puede reemplazarse por un indicador "1×" sin barra.
- **Fuentes autoalojadas** con licencia SIL OFL 1.1 y subconjunto latino. Se evita la carga externa desde Google Fonts que hace hoy `assets/secondary.css`, lo que mejora privacidad y velocidad. Cada licencia está en `design-lab/fonts/`.

## 6. Riesgos y debilidades que siguen abiertos

- **A**: puede sentirse lento y largo. La portada tiene mucho titular antes de mostrar la tabla. Recomendación para el Paso B si se elige A: traer las barras de comparación de B a los casos.
- **B**: ámbar sobre petróleo es una combinación próxima a la de Zest AI (azul marino y dorado), aunque con otro matiz, otra proporción y sin el resto de su lenguaje visual. Debe valorarlo el fundador con la captura delante. El titular de B usa un tono petróleo en la segunda frase, lo que sigue siendo un acento de color en el titular.
- B es el que más se parece a "plataforma de software". Quórum vende servicios y proyectos acotados.
- **Fuentes**: el entorno no tiene red, así que solo se pudieron autoalojar familias OFL ya instaladas (Cardo, Source Sans 3, Fira Sans, Inter). Para el Paso B puede evaluarse otra familia (con licencia verificada y alojada en el repositorio).
- Los contrastes de la paleta se calcularon, pero la página no pasó una auditoría con herramienta de accesibilidad ni lector de pantalla.
