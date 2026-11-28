#!/usr/bin/env python3
"""Construye la web de Órbita.

    python3 src/build.py [ruta_al_repo_del_producto]

Salidas, en la raíz del repositorio:
  index.html  versión principal; imágenes, video y tipografías en assets/
  plano.html  la misma página en un solo archivo, sin JavaScript ni animaciones

El repo del producto (por defecto ~/orbita) se usa para leer datos reales:
el workflow 07 exportado de n8n y las cifras del historial de git.
"""

import base64
import calendar
import json
import math
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
REPO = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "orbita"
SITIO = "https://orbita.school"

ESPACIO, POLVO, ORBITA, SENAL, HALO, ATENCION, ALERTA = "#0B1F24", "#EEF3EF", "#0E7C66", "#C7F464", "#4FD1C5", "#F2B33D", "#E8604C"


# ---------------------------------------------------------------- imágenes
def img(nombre, anchos, alt, sizes, extra=""):
    anchos = [int(a) for a in anchos.split(",")]
    mayor = max(anchos)
    with Image.open(RAIZ / f"assets/img/{nombre}-{mayor}.webp") as im:
        w, h = im.size
    srcset = ", ".join(f"assets/img/{nombre}-{a}.webp {a}w" for a in sorted(anchos))
    carga = 'loading="eager" fetchpriority="high"' if "eager" in extra else 'loading="lazy"'
    return (f'<img src="assets/img/{nombre}-{mayor}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{alt}" {carga} decoding="async">')


def macro_img(m):
    partes = [p.strip() for p in m.group(1).split("|")]
    nombre, anchos, sizes, alt = partes[:4]
    return img(nombre, anchos, alt, sizes, partes[4] if len(partes) > 4 else "")


# ---------------------------------------------------------------- órbitas
def elipse(cx, cy, rx, ry, rot, t):
    x, y = rx * math.cos(t), ry * math.sin(t)
    c, s = math.cos(rot), math.sin(rot)
    return cx + x * c - y * s, cy + x * s + y * c


def camino_elipse(cx, cy, rx, ry, grados, t0=0.0):
    rot = math.radians(grados)
    a, b = elipse(cx, cy, rx, ry, rot, t0), elipse(cx, cy, rx, ry, rot, t0 + math.pi)
    return f"M{a[0]:.1f},{a[1]:.1f} A{rx},{ry} {grados} 1 1 {b[0]:.1f},{b[1]:.1f} A{rx},{ry} {grados} 1 1 {a[0]:.1f},{a[1]:.1f}"


def orbita_ciclo():
    """Órbita con las cinco fechas del ciclo. El satélite recorre la elipse a velocidad
    constante, así que las marcas se ubican por longitud de arco (día / 30)."""
    W, H = 600, 430
    cx, cy, rx, ry, rot = 290, 212, 232, 100, math.radians(-16)
    t0, N = math.radians(-150), 3000
    pts = [elipse(cx, cy, rx, ry, rot, t0 + 2 * math.pi * i / N) for i in range(N + 1)]
    acum = [0.0]
    for a, b in zip(pts, pts[1:]):
        acum.append(acum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = acum[-1]

    def en(frac):
        objetivo = frac * total
        return pts[next(k for k, v in enumerate(acum) if v >= objetivo)]

    dias = [(5, "recordatorio", SENAL), (10, "vence", SENAL), (15, "compromiso", ATENCION), (20, "2.ª cuota", ALERTA), (25, "una persona", HALO)]
    o = [f'<svg class="orb" viewBox="0 0 {W} {H}" role="img" aria-label="El ciclo de Órbita: cinco contactos al mes, los días 5, 10, 15, 20 y 25">']
    for f, op in [(0.56, .12), (1.34, .09)]:
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * f:.0f}" ry="{ry * f:.0f}" transform="rotate(-16 {cx} {cy})" fill="none" stroke="{POLVO}" stroke-opacity="{op}" stroke-width="1"/>')
    for f, t in [(0.56, 0.6), (0.56, 3.9), (1.34, 1.9), (1.34, 5.2), (1.34, 3.2)]:
        x, y = elipse(cx, cy, rx * f, ry * f, rot, t)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{HALO}" opacity=".6"/>')
    o.append(f'<path id="orb-camino" d="{camino_elipse(cx, cy, rx, ry, -16, t0)}" fill="none" stroke="{POLVO}" stroke-opacity=".55" stroke-width="1.4"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="40" fill="url(#halo-nucleo)"/><circle cx="{cx}" cy="{cy}" r="20" fill="{POLVO}"/>')
    o.append(f'<text x="{cx}" y="{cy + 46}" class="orb-cap" text-anchor="middle">el colegio</text>')
    for d, etiqueta, color in dias:
        x, y = en(d / 30)
        nx, ny = x - cx, y - cy
        n = math.hypot(nx, ny)
        lx, ly = x + nx / n * 34, y + ny / n * 30
        ancla = "start" if lx > cx + 40 else "end" if lx < cx - 40 else "middle"
        o.append(f'<circle class="orb-marca" style="--d:{d}s;--c:{color}" cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="#071417" stroke="{color}" stroke-width="2.4"/>')
        o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" class="orb-dia" text-anchor="{ancla}">{d}</text>')
        o.append(f'<text x="{lx:.1f}" y="{ly + 15:.1f}" class="orb-cap" text-anchor="{ancla}">{etiqueta}</text>')
    xs, ys = en(10 / 30)
    o.append(f'<circle class="orb-sat-fijo" cx="{xs:.1f}" cy="{ys:.1f}" r="7" fill="{SENAL}"/>')
    o.append(f'<circle class="orb-sat" r="7" fill="{SENAL}"><animateMotion dur="30s" repeatCount="indefinite" calcMode="paced"><mpath href="#orb-camino"/></animateMotion></circle>')
    o.append("</svg>")
    return "".join(o)


def orbita_fondo(prefijo, anillos, W=1600, H=900):
    """Sistema de órbitas decorativo: anillos inclinados con satélites redondos en movimiento."""
    cx, cy = W / 2, H / 2
    o = [f'<svg class="cielo" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">']
    for i, (rx, dur, color, inverso, sats) in enumerate(anillos):
        ry = rx * 0.34
        d = camino_elipse(cx, cy, rx, ry, -14)
        if inverso:
            d = d.replace(" 1 1 ", " 1 0 ")
        o.append(f'<path id="{prefijo}{i}" d="{d}" fill="none" stroke="{POLVO}" stroke-opacity="{max(0.05, 0.13 - i * 0.02):.2f}" stroke-width="1.1"/>')
        for k in range(sats):
            c = color if k == 0 else HALO
            r = 5.5 if c == SENAL else 3.6
            o.append(f'<circle r="{r}" fill="{c}" class="sat-mov"><animateMotion dur="{dur}s" begin="-{dur * k / sats:.1f}s" repeatCount="indefinite"><mpath href="#{prefijo}{i}"/></animateMotion></circle>')
    o.append("</svg>")
    return "".join(o)


# ---------------------------------------------------------------- workflow real de n8n
TIPOS = {
    "scheduleTrigger": ("disparador", SENAL, "#06140F"),
    "webhook": ("disparador", SENAL, "#06140F"),
    "postgres": ("Supabase", ORBITA, "#FFFFFF"),
    "code": ("código", "#12292F", "#EEF3EF"),
    "waFlow": ("WhatsApp", POLVO, "#06140F"),
    "sendInBlue": ("correo", HALO, "#06140F"),
}


def workflow_svg(ruta):
    """Dibuja el workflow exportado con las posiciones y conexiones del JSON."""
    d = json.loads(Path(ruta).read_text(encoding="utf-8"))
    nodos = {n["name"]: n for n in d["nodes"]}
    xs = [n["position"][0] for n in d["nodes"]]
    ys = [n["position"][1] for n in d["nodes"]]
    bw, bh, ex, ey, mx, my = 168, 46, 0.72, 0.5, 14, 14
    W = (max(xs) - min(xs)) * ex + bw + 2 * mx
    H = (max(ys) - min(ys)) * ey + bh + 2 * my

    def caja(n):
        return mx + (n["position"][0] - min(xs)) * ex, my + (n["position"][1] - min(ys)) * ey

    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Workflow {d["name"]}: {len(nodos)} nodos">',
         '<defs><marker id="wf-fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 10 5 0 10z" fill="#7E9A93"/></marker></defs>']
    for origen, salidas in d["connections"].items():
        for grupo in salidas.get("main", []):
            for c in grupo or []:
                x1, y1 = caja(nodos[origen])
                x2, y2 = caja(nodos[c["node"]])
                x1, y1, y2 = x1 + bw, y1 + bh / 2, y2 + bh / 2
                mxp = (x1 + x2) / 2
                o.append(f'<path class="flujo" d="M{x1:.0f},{y1:.0f} C{mxp:.0f},{y1:.0f} {mxp:.0f},{y2:.0f} {x2 - 2:.0f},{y2:.0f}" fill="none" stroke="#7E9A93" stroke-width="1.3" marker-end="url(#wf-fl)"/>')
    for n in d["nodes"]:
        tipo = n["type"].split(".")[-1]
        clase, fondo, tinta = TIPOS.get(tipo, ("nodo", "#12292F", "#EEF3EF"))
        x, y = caja(n)
        borde = "rgba(238,243,239,.22)" if fondo == "#12292F" else fondo
        radio = bh / 2 if clase == "disparador" else 10
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw}" height="{bh}" rx="{radio}" fill="{fondo}" stroke="{borde}" stroke-width="1.2"/>')
        o.append(f'<text x="{x + bw / 2:.0f}" y="{y + 20:.0f}" text-anchor="middle" class="wf-n" fill="{tinta}">{n["name"]}</text>')
        o.append(f'<text x="{x + bw / 2:.0f}" y="{y + 35:.0f}" text-anchor="middle" class="wf-t" fill="{tinta}" opacity=".66">{clase}</text>')
    o.append("</svg>")
    return "".join(o), d["name"], len(nodos)


# ---------------------------------------------------------------- calendario
def calendario(anio, mes, marcas):
    """marcas: {día: (clase, etiqueta, ancla)}"""
    o = ['<div class="cal" role="img" aria-label="Calendario de noviembre de 2025 con los días de contacto marcados">']
    o += [f'<span class="cal-h">{n}</span>' for n in ["L", "M", "X", "J", "V", "S", "D"]]
    primero, dias = calendar.monthrange(anio, mes)
    o += ['<span class="cal-v"></span>'] * primero
    for d in range(1, dias + 1):
        if d in marcas:
            clase, etiqueta, ancla = marcas[d]
            o.append(f'<a class="cal-d {clase}" href="#{ancla}" title="{etiqueta}"><b>{d}</b></a>')
        else:
            o.append(f'<span class="cal-d"><b>{d}</b></span>')
    o.append("</div>")
    return "".join(o)


# ---------------------------------------------------------------- datos del repositorio
def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True).stdout.strip()


def datos_repo():
    rama = "origin/main"
    archivos = git("ls-tree", "-r", "--name-only", rama).splitlines()
    return {
        "commits": git("rev-list", "--count", rama),
        "sql": str(sum(1 for a in archivos if a.startswith("supabase/colegio/") and a.endswith(".sql"))),
        "workflows": str(sum(1 for a in archivos if a.startswith("n8n/") and a.endswith(".json"))),
        "py": str(sum(1 for a in archivos if a.startswith("src/") and a.endswith(".py"))),
    }


# ---------------------------------------------------------------- versión plana
def data_uri(ruta, mime):
    return f"data:{mime};base64," + base64.b64encode((RAIZ / ruta).read_bytes()).decode()


MIME = {".webp": "image/webp", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".mp4": "video/mp4"}


def plano(html):
    """Un solo archivo: todo embebido, sin JavaScript ni animaciones."""
    def img_plana(m):
        etiqueta = m.group(0)
        srcset = re.search(r'srcset="([^"]+)"', etiqueta)
        src = re.search(r' src="([^"]+)"', etiqueta).group(1)
        if srcset:  # la variante más liviana
            src = srcset.group(1).split(",")[0].strip().split(" ")[0]
            etiqueta = re.sub(r' srcset="[^"]+"', "", etiqueta)
            etiqueta = re.sub(r' sizes="[^"]+"', "", etiqueta)
        return re.sub(r' src="[^"]+"', f' src="{data_uri(src, MIME[Path(src).suffix])}"', etiqueta, count=1)

    html = re.sub(r"<script>.*?</script>\s*", "", html, flags=re.S)
    html = re.sub(r"<img [^>]+>", img_plana, html)
    html = html.replace(' loading="lazy"', "")
    html = re.sub(r"url\((assets/fonts/[^)]+)\)", lambda m: f"url({data_uri(m.group(1), 'font/woff2')})", html)
    html = re.sub(r'(<video[^>]*?) src="(assets/[^"]+)"', lambda m: f'{m.group(1)} src="{data_uri(m.group(2), "video/mp4")}"', html)
    html = re.sub(r' poster="(assets/[^"]+)"', lambda m: f' poster="{data_uri(m.group(1), MIME[Path(m.group(1)).suffix])}"', html)
    html = re.sub(r'<link rel="icon"[^>]*href="(assets/[^"]+)"[^>]*>', lambda m: f'<link rel="icon" href="{data_uri(m.group(1), "image/svg+xml")}">', html)
    html = re.sub(r'<link rel="preload"[^>]*>\s*', "", html)
    html = re.sub(r"<animateMotion.*?</animateMotion>", "", html, flags=re.S)
    html = html.replace('href="assets/', f'href="{SITIO}/assets/').replace('href="plano.html"', f'href="{SITIO}/"')
    html = html.replace("Versión en un solo archivo", "Versión completa")
    estilo = ("<style>/* versión plana */*,*::before,*::after{animation:none!important;transition:none!important}"
              ".sat-mov,.orb-sat{display:none}.orb-sat-fijo{display:block!important}html{scroll-behavior:auto}"
              ".marq{-webkit-mask-image:none;mask-image:none}.marq div{flex-wrap:wrap;width:auto;justify-content:center;gap:12px 34px}"
              ".marq [aria-hidden]{display:none}</style>")
    html = html.replace("</head>", estilo + "\n</head>")
    assert 'src="assets/' not in html and "url(assets/" not in html and "<script" not in html, "quedó algo sin embeber"
    return html


# ---------------------------------------------------------------- principal
def main():
    plantilla = (RAIZ / "src/index.template.html").read_text(encoding="utf-8")
    wf, wf_nombre, wf_nodos = workflow_svg(REPO / "n8n/colegio/07_cobranza_programada.json")
    valores = {
        "orbita_ciclo": orbita_ciclo(),
        "cielo_hero": orbita_fondo("ch", [(330, 34, SENAL, False, 2), (520, 52, HALO, True, 3), (710, 74, SENAL, False, 3), (900, 100, HALO, True, 4)]),
        "cielo_final": orbita_fondo("cf", [(360, 36, SENAL, False, 2), (560, 56, HALO, True, 3), (760, 80, SENAL, False, 3)]),
        "wf07": wf, "wf07_nombre": wf_nombre, "wf07_nodos": str(wf_nodos),
        "cal_nov": calendario(2025, 11, {
            2: ("c-pago", "Pago de la pensión de Sofía", "d2"), 5: ("c-senal", "Recordatorio", "d5"),
            10: ("c-senal", "Vence y hay salidas", "d10"), 15: ("c-atencion", "Vence el compromiso", "d15"),
            16: ("c-nota", "La promesa se marca incumplida", "d16"), 20: ("c-alerta", "Recordatorio", "d20"),
            25: ("c-halo", "Aviso final: pasa a una persona", "d25")}),
        "sitio": SITIO,
        **datos_repo(),
    }
    html = re.sub(r"\[\[img ([^\]]+)\]\]", macro_img, plantilla)
    html = re.sub(r"\{\{(\w+)\}\}", lambda m: valores[m.group(1)], html)
    assert "{{" not in html and "[[img" not in html
    (RAIZ / "index.html").write_text(html, encoding="utf-8")
    plana = plano(html)
    (RAIZ / "plano.html").write_text(plana, encoding="utf-8")
    print(f"index.html {len(html) // 1024} KB · plano.html {len(plana) // 1024} KB · commits {valores['commits']} · workflow «{wf_nombre}» {wf_nodos} nodos")


if __name__ == "__main__":
    main()
