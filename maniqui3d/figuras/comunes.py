"""Utilidades de geometría compartidas por mano y pie."""
import math
from ..nucleo.algebra import _norma


_O = (0.0, 0.0, 0.0)


def _unit(v):
    n = _norma(v)
    return [c / n for c in v]


def _cols(x, y, z):
    """Matriz 3x3 cuyas columnas son los ejes x, y, z."""
    return [[x[0], y[0], z[0]], [x[1], y[1], z[1]], [x[2], y[2], z[2]]]


def _punta(secs_fin, L, a, b):
    """Remata un hueso con una punta redondeada (casquete de elipsoide).
    secs_fin: secciones del tramo recto (la última está en s = L - rc)."""
    s_c = secs_fin[-1][0]
    rc = L - s_c
    out = list(secs_fin)
    for ph in (35.0, 58.0, 78.0, 89.0):
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        out.append((s_c + rc * sn, 0.0, 0.0, a * c, b * c))
    return out


def _hueso(L, a0, a1, b0, b1, punta=False):
    """Secciones (s, oa, ob, a, b) de un hueso que se afina de (a0, b0) a (a1, b1)."""
    if not punta:
        return [(L * u, 0.0, 0.0, a0 + (a1 - a0) * u, b0 + (b1 - b0) * u) for u in (0.0, 0.5, 1.0)]
    rc = min(a1 * 1.05, L * 0.62)
    sc = L - rc
    tramo = [(sc * u, 0.0, 0.0, a0 + (a1 - a0) * u, b0 + (b1 - b0) * u) for u in (0.0, 0.5, 1.0)]
    return _punta(tramo, L, a1, b1)


def _perfil(L, a, b, tabla, E):
    """Secciones a partir de (u, escala ancho, escala grueso, desvío hacia ob)."""
    return [(L * u * E, 0.0, o * b * E, a * ka * E, b * kb * E) for u, ka, kb, o in tabla]


def _surco(guias, j, pts, normal, eje=False):
    """Línea guía visible solo desde el lado de `normal`; eje=True la pinta naranja."""
    for p0, p1 in zip(pts, pts[1:]):
        guias.append((j, p0, j, p1, j, normal) + ((True,) if eje else ()))


def _anillo(guias, j, y, a, b):
    """Anillo gris alrededor de un hueso (como en los maniquíes de CSP)."""
    pts = [(a * math.cos(t * math.pi / 8), y, b * math.sin(t * math.pi / 8)) for t in range(17)]
    for p0, p1 in zip(pts, pts[1:]):
        guias.append((j, p0, j, p1, j, (p0[0] / a / a, 0.0, p0[2] / b / b)))


# Falanges: base, caña estrecha y nudillo algo abultado (como en la malla de referencia)
_FALANGE = (((0.0, 1.02, 1.02, 0.0), (0.5, 0.91, 0.92, 0.0), (1.0, 0.94, 0.92, 0.0)),
            ((0.0, 0.94, 0.92, 0.0), (0.5, 0.84, 0.85, 0.0), (1.0, 0.87, 0.84, 0.0)),
            ((0.0, 0.87, 0.84, 0.0), (0.55, 0.79, 0.76, 0.0), (0.84, 0.66, 0.60, 0.0),
             (0.96, 0.43, 0.38, 0.0), (1.0, 0.18, 0.15, 0.0)))
