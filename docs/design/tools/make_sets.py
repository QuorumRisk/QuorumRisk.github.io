"""Genera los fondos de conjuntos superpuestos de Quórum Risk.

Uso: python3 docs/design/tools/make_sets.py   (desde la raíz del repositorio)
Salida: assets/ui/sets-light.svg, sets-dark.svg, sets-soft.svg

Arte original y estático (sin filtros, sin scripts). Las luces cálidas se
colocan en las intersecciones reales de las elipses, calculadas aquí.
"""
import math
import pathlib

W, H = 1440, 820
OUT = pathlib.Path("assets/ui")

# (cx, cy, rx, ry, rotación en grados)
SETS = [
    (1170, 330, 470, 330, -24),
    (880, 230, 520, 350, 27),
    (1260, 650, 520, 250, -9),
    (190, 250, 560, 430, -21),
]


def point(e, t):
    cx, cy, rx, ry, a = e
    a = math.radians(a)
    x, y = rx * math.cos(t), ry * math.sin(t)
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)


def implicit(e, p):
    cx, cy, rx, ry, a = e
    a = math.radians(-a)
    dx, dy = p[0] - cx, p[1] - cy
    x, y = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return (x / rx) ** 2 + (y / ry) ** 2 - 1


def intersections():
    out = []
    n = 2000
    for i in range(len(SETS)):
        for j in range(i + 1, len(SETS)):
            prev = implicit(SETS[j], point(SETS[i], 0))
            for k in range(1, n + 1):
                t = 2 * math.pi * k / n
                p = point(SETS[i], t)
                v = implicit(SETS[j], p)
                if (v < 0) != (prev < 0) and 40 < p[0] < W - 20 and 20 < p[1] < H - 40:
                    out.append((i, j, t, p))
                prev = v
    return out


def arc(e, t0, span, steps=28):
    pts = [point(e, t0 - span + 2 * span * k / steps) for k in range(steps + 1)]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def ellipse(e, **attrs):
    cx, cy, rx, ry, a = e
    extra = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({a} {cx} {cy})" {extra}/>'


def radial(i, color, opacity):
    return (f'<radialGradient id="{i}"><stop stop-color="{color}" stop-opacity="{opacity}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def build(theme):
    light = theme == "light"
    dark = theme == "dark"
    soft = theme == "soft"
    defs, body = [], []
    if light:
        defs += [radial("cool", "#7F98B8", .62), radial("warm", "#FFE9B6", .95), radial("hot", "#FFC84A", .62)]
        body += ['<ellipse cx="1230" cy="300" rx="620" ry="500" fill="url(#cool)"/>',
                 '<ellipse cx="900" cy="600" rx="560" ry="300" fill="url(#warm)"/>']
        fill, fill_op, edge, edge_op, core, core_op, flare = "#FFFFFF", .13, "#6F89A8", .26, "#FFFFFF", .95, "#F5A800"
    elif dark:
        defs += [radial("cool", "#2F6496", .55), radial("warm", "#9A6A10", .42), radial("hot", "#FFC233", .55)]
        body += ['<ellipse cx="1180" cy="300" rx="620" ry="480" fill="url(#cool)"/>',
                 '<ellipse cx="900" cy="690" rx="520" ry="260" fill="url(#warm)"/>']
        fill, fill_op, edge, edge_op, core, core_op, flare = "#7FB0E0", .045, "#6E9CCB", .28, "#BFDcF5", .34, "#FFD36B"
    else:
        defs += [radial("cool", "#A6B5C8", .30), radial("warm", "#FFF0CA", .70), radial("hot", "#FFC84A", .30)]
        body += ['<ellipse cx="1240" cy="260" rx="520" ry="380" fill="url(#cool)"/>',
                 '<ellipse cx="860" cy="640" rx="460" ry="230" fill="url(#warm)"/>']
        fill, fill_op, edge, edge_op, core, core_op, flare = "#FFFFFF", .20, "#8FA3BC", .20, "#FFFFFF", .85, "#E89A00"

    for n, e in enumerate(SETS):
        faint = .55 if n == 3 else 1
        body.append(ellipse(e, fill=fill, fill_opacity=round(fill_op * faint, 3)))
        body.append(ellipse(e, fill="none", stroke=edge, stroke_opacity=round(edge_op * .45 * faint, 3), stroke_width=9))
        body.append(ellipse(e, fill="none", stroke=edge, stroke_opacity=round(edge_op * faint, 3), stroke_width=3.2))
        body.append(ellipse(e, fill="none", stroke=core, stroke_opacity=round(core_op * faint, 3), stroke_width=1.5))

    for i, j, t, p in intersections():
        left = p[0] < 640  # menos luz detrás del texto
        k = .35 if left else 1
        body.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{34 if soft else 52}" fill="url(#hot)" opacity="{k}"/>')
        for span, width, op in ((.20, 5, .16), (.13, 2.6, .38), (.065, 1.8, .85)):
            if soft:
                op *= .55
            body.append(f'<path d="{arc(SETS[i], t, span)}" fill="none" stroke="{flare}" stroke-width="{width}" '
                        f'stroke-opacity="{op * k:.3f}" stroke-linecap="round"/>')
        body.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="2.2" fill="#FFFFFF" opacity="{k}"/>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'preserveAspectRatio="xMidYMid slice"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>\n')


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark", "soft"):
        (OUT / f"sets-{theme}.svg").write_text(build(theme), encoding="utf-8")
        print(theme, len(build(theme)), "bytes,", len(intersections()), "intersecciones")
