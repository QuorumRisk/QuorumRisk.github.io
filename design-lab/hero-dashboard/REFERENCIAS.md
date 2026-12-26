# Referencias

## Bas Dohmen (How to Power BI, DataTraining.io)

Fuentes consultadas:

- Build THIS! Report DESIGN in Power BI, tutorial completo de diseño tipo aplicación: https://www.youtube.com/watch?v=cYwioeHu_OU
- Iconos en tablas con medidas en lugar de los iconos integrados: https://www.youtube.com/watch?v=AAN9wEL28mk
- Formato avanzado de matrices y alternancia de filas: https://www.youtube.com/watch?v=FSTiPm5tY8A
- Colores controlados por medidas y formato condicional fila a fila: https://www.linkedin.com/posts/basdohmen_howtopowerbi-powerbi-datatraining-activity-6924991971396575233-3pf7
- Visuales SVG construidos con funciones DAX: https://datatraining.io/course/power-bi-user-defined-functions
- Formato condicional en tablas (Microsoft Learn, para el equivalente nativo): https://learn.microsoft.com/power-bi/create-reports/desktop-conditional-table-formatting

Qué se tomó y dónde:

| Técnica | Traducción a la web | Opción |
|---|---|---|
| Color calculado por una medida, fila a fila | `color-mix()` con la probabilidad de cada fila: de azul acero (baja) a ámbar (alta). No hay paleta de semáforo; el color nunca es la única señal (también cifra, posición y peso). | A, B, C, D, E |
| SVG dentro de la celda | Escala graduada con aguja (A), anillos de probabilidad (E), iconos de acción dibujados a mano (D). | A, D, E |
| Barras de datos en la tabla | Barra con tono por valor y extremo brillante. | C |
| Iconos en tablas con medidas | Un icono por tipo de acción, no por nivel de riesgo. | D |
| Diseño del fondo fuera de la herramienta | Se reutilizan los fondos y materiales del sistema 0.4.0; ninguna opción añade imágenes. | Todas |
| Sombras en lugar de bordes; estados al pasar el cursor | Filas que se elevan con sombra que responde al cursor (D); profundidad por capas (E). | D, E |
| Diseño tipo aplicación | Capas táctiles que se abren y cierran. | E |

## Skills

| Skill pedida | Estado en esta sesión | Uso |
|---|---|---|
| Frontend Design | Instalada y cargada | Plan de diseño, un solo elemento memorable por opción, un único momento de movimiento, revisión con capturas. |
| Taste Skill (leonxlnx/taste-skill) | No instalada; se leyó su descripción pública | Leer el encargo antes de elegir estética; evitar tics de IA (guiones largos, tres tarjetas iguales, etiquetas en mayúsculas). |
| Impeccable (pbakaus/impeccable) | No instalada; se leyeron polish, critique y distill | Pasada final de alineación, estados y contraste; quitar complejidad en vez de añadirla. |
| Anti UI Slop | Sin una skill con ese nombre exacto; cubierta por Taste e Impeccable | Mismo criterio. |
| Apple Design y Liquid Glass Design (affaan-m/ecc, guías públicas) | No instaladas; son guías para SwiftUI | Solo el principio: el material reacciona a la luz y al puntero (A) y las capas crean jerarquía (E). Sin desenfoque añadido: el sitio limita el desenfoque a la cabecera. |
| Page CRO (coreyhaines31/marketingskills) | No instalada; se leyó su marco | Criterios de evaluación: claridad de la propuesta en cinco segundos, jerarquía, confianza, fricción. |
| Marketing Psychology | No instalada; se leyó su marco | Fluidez de procesamiento (D), demostración en lugar de afirmación (C), autoridad por precisión (A). Sin escasez ni prueba social inventadas. |
| Microsoft Skills for Fabric y Power BI Report Design | No disponibles en esta sesión | Se sustituyeron por las fuentes de Bas Dohmen y la documentación de Microsoft Learn. |

Las skills no instaladas no se ejecutaron: solo se consultaron sus principios publicados.
