# DESIGN.md. Sistema de identidad visual de Quórum Risk

**Versión:** 0.1.0 (provisional, en exploración)
**Estado:** no aprobado. No pasa a 1.0.0 hasta que el fundador elija una dirección.
**Alcance:** este archivo contiene las decisiones de las dos direcciones exploradas (A y B). Al aprobarse una, se elimina la otra y el documento se consolida como 1.0.0 mediante PR.
**Fuente de verdad en código:** `design-lab/concepto-a/a.css` y `design-lab/concepto-b/b.css`. Tras la aprobación se creará un archivo central de tokens (ver sección G) y este documento y los tokens se actualizarán juntos en cada PR.
**Gobierno:** AGENTS.md (PR #4). Ningún desarrollador introduce otra paleta o tipografía sin un PR que cambie este documento.

---

## A. Fundamentos de marca (comunes a A y B)

**Personalidad.** Sobria, precisa, directa. Habla de cartera, mora y decisiones, no de inteligencia artificial en abstracto.

**Posicionamiento visual.** Una firma de analítica aplicada que muestra su trabajo (tablas, cifras, método), no una plataforma de software ni un banco. No se usan logos de clientes, premios ni testimonios.

**Principios estéticos.**
1. El dato real es la imagen. La tabla de cartera priorizada y las cifras de los casos son los elementos visuales principales.
2. Estructura con propósito. Filetes, numeración y etiquetas solo cuando codifican información (por ejemplo, una secuencia).
3. Sin ornamento. Sin degradados, sin sombras, sin esquinas redondeadas, sin iconos decorativos, sin fotografía genérica.
4. Un solo acento por dirección, usado con moderación (menos del 5 % de la superficie).
5. Las cifras siempre tabulares y alineadas.

**Uso del logo.** Se conserva el logo existente (`assets/quorum-icon.svg`) y el nombre "Quórum Risk" sin cambios de geometría. Se usa sobre fondo oscuro (el SVG tiene trazos claros y punto central ámbar #F2BC69). Espacio de protección mínimo: la mitad del diámetro del símbolo. Tamaño mínimo del símbolo: 28 px. La palabra "Quórum Risk" se compone con la tipografía de titulares de la dirección elegida, con "Risk" en el tono atenuado de la paleta. Una variante del logo para fondo claro no está autorizada; si se necesita, se propone aparte.

**Usos incorrectos.** Deformar o girar el símbolo; recolorearlo; ponerlo sobre fondos claros o con baja diferencia de luminosidad; añadir sombra, brillo o contorno; separar el símbolo de la palabra en la cabecera; usar el logo de otras empresas, universidades o entidades, ni sugerir afiliaciones.

---

## Dirección A. Informe

### B. Paleta

| Token | HEX | Uso |
|---|---|---|
| `--paper` | #E8ECE4 | Fondo de página |
| `--surface` | #F2F5EE | Superficies elevadas (si se justifican) |
| `--ink` | #12201A | Texto principal, membrete, bandas oscuras |
| `--ink-2` | #2A3B33 | Texto secundario |
| `--muted` | #45564D | Texto de apoyo, cabeceras de tabla |
| `--rule` | #B9C5B6 | Filetes finos |
| `--accent` | #1E3A8A | Enlaces subrayados, nombres de grupo, cifras de secuencia |
| `--logo-amber` | #F2BC69 | Solo sobre tinta: foco, filete de contacto y el punto del logo |

Semánticos: riesgo alto #9A2B1E, advertencia #7D5200, éxito #2B6A4A, información #1E3A8A.

Contraste medido (WCAG 2.2): texto sobre papel 14,1:1; muted sobre papel 6,5:1; acento sobre papel 8,7:1; claro sobre tinta 14,9:1. Valores completos en `docs/design/tests/results.md`. Combinaciones permitidas: tinta, ink-2 y muted sobre papel o superficie; acento sobre papel o superficie; papel y on-ink-muted (#BFCBC4) sobre tinta; ámbar solo sobre tinta.
Proporción: papel 70 %, tinta 25 % (membrete, confidencialidad, contacto, pie), acento y ámbar menos del 5 % entre los dos.

### C. Tipografía

- **Titulares y cifras destacadas:** Cardo, 400. Licencia SIL OFL 1.1 (`design-lab/fonts/OFL-Cardo.txt`). Fallback: 'Iowan Old Style', 'Palatino Linotype', Georgia, serif.
- **Texto, tablas, interfaz:** Source Sans 3 variable, 400 a 700. Licencia SIL OFL 1.1. Fallback: system-ui, 'Segoe UI', sans-serif.
- Escala (px en escritorio): H1 clamp 48 a 115; H2 clamp 30 a 42 (en margen) o hasta 64 (secciones de cierre); H3 clamp 24 a 31; texto 18; apoyo 16; tabla 17; etiqueta 14, 600.
- Interlineado: titulares 1,0 a 1,1; texto 1,62; serif de lectura 1,5.
- Cifras: `font-variant-numeric: tabular-nums lining-nums` en todo el sitio. Las cifras de una tabla se alinean y no se mezclan tipos de cifras.
- Longitud de línea: 56 a 66 caracteres en texto corrido.
- Sin mayúsculas sostenidas, sin espaciado amplio.

### D. Composición

- Contenedor: ancho máximo 1240 px, márgenes laterales clamp(20 px, 4,4 vw, 64 px).
- Columna de margen: clamp(220 px, 24 vw, 320 px) para el titular de cada sección; el cuerpo ocupa el resto. Bajo 980 px, una sola columna.
- Espaciado vertical entre secciones: clamp(48 px, 6 vw, 96 px). Filetes de 1 px (--ink) separan secciones; 2 px en el inicio de bloques de datos.
- Alineación: todo a la izquierda, sin centrado ni justificado.
- Densidad: media. Sin tarjetas; la agrupación se hace con filetes y espacio.
- Responsive: puntos de corte 980 px y 520 px. Botones a ancho completo en móvil.

### E. Componentes

- **Navegación:** membrete en tinta, 68 px, logo a la izquierda, enlaces 15 px / 600, botón de contorno a la derecha. En móvil, botón "Menú" con `<details>` (sin JavaScript).
- **Botones:** rectangulares (0 px), alto 48 px, 16 px / 600. Primario: tinta sobre papel con texto papel; hover en acento. Secundario: contorno de 1,5 px.
- **Enlaces:** subrayado de 2 px en acento, desplazamiento de 5 px. Sin flechas añadidas.
- **Formularios (chequeo, solicitud):** no se rediseñan en este paso. Regla provisional: etiqueta visible sobre el campo, borde de 1,5 px en tinta, error en riesgo alto con texto que indica qué corregir.
- **Tablas:** filetes horizontales de 1 px en `--rule`, cabecera en muted 13 px / 600 con filete inferior en tinta, cifras tabulares.
- **Tarjetas:** no se usan. Si una pieza lo justifica, requiere aprobación en PR.
- **Estados:** foco con contorno de 3 px en acento (o ámbar sobre tinta); hover cambia color o fondo, nunca desplaza el contenido.
- **Errores:** texto explícito de qué ocurrió y cómo corregirlo, sin disculpas ni mensajes vagos.
- **Llamadas a la acción:** verbo claro y específico ("Agendar una reunión", "Hacer el chequeo gratuito"). Un solo primario por pantalla.

### F. Visualización de datos

- Series categóricas: tinta, azul tinta #1E3A8A, gris verdoso #7A8A80. Máximo 3 series.
- Secuenciales: del papel a la tinta en 5 pasos.
- Niveles de riesgo: nunca por color solo. Siempre texto ("Alto", "Medio", "Bajo") y un patrón de peso (barra completa, parcial, mínima). Colores: alto #9A2B1E, medio #7D5200, bajo #2B6A4A.
- Barras de 3 px para proporciones dentro de tablas; el valor siempre impreso.
- Formato numérico: coma decimal, punto de millar, espacio antes de % ("85,4 %").
- Leyendas y etiquetas directas, sin cajas.

---

## Dirección B. Tablero

### B. Paleta

| Token | HEX | Uso |
|---|---|---|
| `--bg` | #F3F6F6 | Fondo de página |
| `--white` | #FFFFFF | Celdas de datos |
| `--ink` | #0F1A21 | Texto principal |
| `--ink-2` | #22313A | Texto secundario |
| `--muted` | #41525A | Texto de apoyo |
| `--line` | #C9D4D7 | Filetes y rejilla |
| `--deep` | #0B4652 | Riel, consola, banda de confidencialidad, segunda frase del titular |
| `--amber` | #F2BC69 | Acento único (el del logo): botones, marcas de prioridad, nodos, foco |
| `--on-dark` / `--on-dark-muted` | #EAF2F3 / #A9C3C8 | Texto sobre petróleo |
| `--grey-bar` / `--track` | #7F9498 / #DCE5E7 | Barras secundarias y pista de barra |

Semánticos: riesgo alto #B3261E, advertencia #7D5200, éxito #1F7A4D, información #1F5F99.
El ámbar sobre el fondo claro tiene solo 1,6:1: se usa únicamente como relleno decorativo con texto en tinta encima (10,2:1) o sobre petróleo (6,1:1), nunca como texto sobre fondo claro.
Proporción: fondo claro 70 %, petróleo 20 %, ámbar menos del 8 %.

### C. Tipografía

- **Titulares:** Fira Sans 500, 600 y 700. Licencia SIL OFL 1.1 (`design-lab/fonts/OFL-FiraSans.txt`). Fallback: 'Segoe UI', Roboto, Arial.
- **Texto, tablas y cifras:** Inter 400, 500, 600. Licencia SIL OFL 1.1 (`design-lab/fonts/LICENSE-Inter.txt`). Fallback: system-ui.
- Escala (px en escritorio): H1 clamp 42 a 77; H2 clamp 32 a 56; H3 22 a 29; texto 16; tabla 15 a 16; etiqueta 13 a 14, 600.
- Interlineado: titulares 1,0 a 1,1; texto 1,6.
- Cifras: tabulares y lining. Las cifras de datos en Fira Sans 600 a 2,1 rem en la consola.
- Longitud de línea: 52 a 62 caracteres.

### D. Composición

- Riel lateral fijo de 264 px (oscuro) y contenido a la derecha. Bajo 1024 px el riel pasa a barra superior con menú.
- Contenido en bandas a ancho completo con relleno clamp(20 px, 4 vw, 56 px).
- Portada: dos columnas (titular + consola de 400 a 520 px a sangre). Bajo 1180 px, una columna.
- Rejillas: 5 columnas (problemas), 2 columnas (servicios, casos), 3 columnas (preguntas, línea de tiempo). Bajo 640 px, una columna.
- Alineación a la izquierda. Densidad media-alta. Esquinas 0 px, sin sombras.

### E. Componentes

- **Navegación:** riel con logo, enlaces 15 px / 500 separados por filetes, botón ámbar al pie. Móvil: barra superior con `<details>`.
- **Botones:** rectangulares, alto 50 px, 15 px / 600. Ámbar con texto tinta; contorno para secundario; al hover invierten.
- **Enlaces:** subrayado de 2 px, desplazamiento de 6 px.
- **Tablas y consola:** fondo petróleo, filetes blancos al 12 a 25 %, cifras grandes con barra de 8 px (ámbar en prioridad alta, gris en baja).
- **Celdas (servicios, casos):** fondo blanco, 1 px de separación en `--line`, sin radio.
- **Estados:** foco con contorno de 3 px tinta y halo ámbar de 3 px; en zonas oscuras, contorno ámbar.
- **Errores y CTA:** misma regla que en A.

### F. Visualización de datos

- Categórica: petróleo, gris #7F9498. Acento ámbar solo para "lo que importa" (la serie prioritaria), nunca como serie adicional.
- Secuencial: de #DCE5E7 a #0B4652 en 5 pasos.
- Riesgo: texto explícito y longitud de barra además del color.
- Barras: 30 px en comparaciones de casos, con remate ámbar de 7 px en la serie destacada y el valor impreso. Las proporciones derivadas se describen en el texto alternativo.
- Formato numérico: igual que en A.

---

## G. Implementación

**Tokens.** Las variables CSS de cada dirección están al inicio de su hoja de estilo (`:root`). Tras la aprobación se creará `assets/tokens.css` con los tokens de la dirección elegida; ninguna otra hoja puede declarar colores, familias tipográficas ni escalas fuera de ese archivo.

**Correspondencia DESIGN.md y código.** Cada fila de las tablas de paleta se corresponde con una variable del mismo nombre. Un cambio en uno exige un cambio en el otro dentro del mismo PR.

**Ejemplo mínimo.**

    <link rel="stylesheet" href="/design-lab/concepto-a/a.css">
    <h1>Entiende tu cartera. Decide dónde actuar.</h1>
    <a class="btn btn-solid" href="https://cal.com/quorumrisk">Agendar una reunión</a>

**Criterios de auditoría de un PR de diseño.**
1. Todos los colores y fuentes provienen de los tokens.
2. Contraste mínimo 4,5:1 en texto normal y 3:1 en texto grande e interfaz.
3. Foco visible en todos los controles; todo operable con teclado.
4. Sin desbordamiento horizontal en 360, 390, 768, 1024 y 1440 px.
5. Ningún nivel de riesgo se comunica solo con color.
6. Textos, enlaces y funciones iguales a los aprobados (comparación automática: `tools/design_checks.py`).
7. Sin peticiones externas nuevas.

**Antipatrones (prohibidos).** Degradados decorativos; sombras suaves bajo cada bloque; tarjetas idénticas repetidas; iconos decorativos sobre títulos; esquinas redondeadas; etiquetas en mayúsculas con espaciado amplio; numeración 01, 02, 03 en contenido que no es una secuencia; flechas añadidas a los enlaces; un acento de color o cursiva sobre una sola palabra del titular; fotografía corporativa genérica; fuente única para todo; texto gris sobre fondo de color; animaciones de entrada por sección.

**Versionado.** 0.x mientras se explora. 1.0.0 al aprobarse una dirección. Cambios compatibles (nuevo componente): MINOR. Cambios que alteran paleta o tipografía: MAJOR. Correcciones: PATCH. El historial vive en los PR.
