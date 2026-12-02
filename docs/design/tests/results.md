# Resultados de pruebas automaticas (Paso A)

Generado por `tools/design_checks.py`. Entorno: Chromium headless via Playwright, servidor local, sin red externa. Datos sinteticos.

## 1. Integridad de contenido (texto aprobado)
- Concepto A: nodos de texto de la original = 168; ausentes en el borrador = 0
  - nodos de texto nuevos (no presentes en la original): 1 -> ['Saltar al contenido']
- Concepto B: nodos de texto de la original = 168; ausentes en el borrador = 0
  - nodos de texto nuevos (no presentes en la original): 6 -> ['Saltar al contenido', '10 % priorizado', 'Promedio', '10 % de mayor riesgo', 'Promedio', '1×']

## 2. Enlaces (href, target, rel) frente a la original
- Concepto A: enlaces unicos original=19, borrador=20; faltan=[]; nuevos=["('#contenido', None, None)"]
- Concepto B: enlaces unicos original=19, borrador=20; faltan=[]; nuevos=["('#contenido', None, None)"]

## 3. Pruebas en navegador (Chromium headless, Playwright)
- A 1440x900: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- A 1024x768: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- A 768x1024: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- A 390x844: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- A 360x740: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- A fuentes autoalojadas cargadas: ['Cardo 400 normal', 'Source Sans 3 200 900 normal']
- A teclado: 58 paradas con Tab en 60 pulsaciones; sin indicador de foco visible=0 []
- A menu movil abre con teclado=True; enlaces visibles=True
- A FAQ abre con teclado=True
- A anclas internas rotas=[]
- A h1 count=1; saltos de nivel de encabezado=[]
- B 1440x900: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- B 1024x768: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- B 768x1024: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- B 390x844: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- B 360x740: desbordamiento horizontal=0px; elementos fuera de vista=[]; errores de consola=0; peticiones externas=[]
- B fuentes autoalojadas cargadas: ['Fira Sans 500 normal', 'Fira Sans 600 normal', 'Inter 400 normal', 'Inter 500 normal', 'Inter 600 normal']
- B teclado: 58 paradas con Tab en 60 pulsaciones; sin indicador de foco visible=0 []
- B menu movil abre con teclado=True; enlaces visibles=True
- B FAQ abre con teclado=True
- B anclas internas rotas=[]
- B h1 count=1; saltos de nivel de encabezado=[]

## 4. Contraste WCAG 2.2 (calculado sobre los tokens declarados)
- A texto/papel: 14.07:1 AA texto normal
- A muted/papel: 6.52:1 AA texto normal
- A acento/papel: 8.66:1 AA texto normal
- A acento/superficie: 9.41:1 AA texto normal
- A claro/tinta: 14.87:1 AA texto normal
- A on-ink-muted/tinta: 10.07:1 AA texto normal
- A ambar logo/tinta: 9.76:1 AA texto normal
- A risk-high/papel: 6.41:1 AA texto normal
- A risk-mid/papel: 5.70:1 AA texto normal
- A risk-low/papel: 5.38:1 AA texto normal
- A info/papel: 8.66:1 AA texto normal
- B tinta/fondo: 16.24:1 AA texto normal
- B muted/fondo: 7.49:1 AA texto normal
- B deep/fondo (titular): 9.60:1 AA texto normal
- B tinta/ambar: 10.23:1 AA texto normal
- B ambar/deep: 6.05:1 AA texto normal
- B on-dark/deep: 9.19:1 AA texto normal
- B on-dark-muted/deep: 5.63:1 AA texto normal
- B muted/blanco: 8.14:1 AA texto normal
- B risk-high/fondo: 6.01:1 AA texto normal
- B risk-mid/fondo: 6.28:1 AA texto normal
- B risk-low/fondo: 4.89:1 AA texto normal
- B info/fondo: 6.12:1 AA texto normal
- B ambar/fondo (solo decorativo): 1.59:1 NO CUMPLE
