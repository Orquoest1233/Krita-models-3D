"""Mano: datos, poses y geometría."""
from .base import FiguraBase, hacer_loft
from .comunes import _FALANGE, _O, _anillo, _cols, _hueso, _perfil, _surco, _unit
from .datos_cuerpo import _LIBRE
from ..nucleo.algebra import _cruz


# =============================================================================
#                                     MANO
# =============================================================================
ESC_MANO = 5.0          # la mano real (~0,19 m) se dibuja ~1 unidad de alto


DEDOS = ("indice", "medio", "anular", "menique")


ORDEN_MANO = ["antebrazo", "muneca", "pulgar_1", "pulgar_2", "pulgar_3"]


for _f in DEDOS:
    ORDEN_MANO += [_f + "_1", _f + "_2", _f + "_3"]


_NOM_DEDO = {"indice": "Índice", "medio": "Corazón", "anular": "Anular", "menique": "Meñique",
             "pulgar": "Pulgar"}


NOMBRES_MANO = {"antebrazo": "Antebrazo", "muneca": "Muñeca"}


for _f, _t in _NOM_DEDO.items():
    NOMBRES_MANO[_f + "_1"] = _t + " · base" if _f == "pulgar" else _t + " · nudillo"
    NOMBRES_MANO[_f + "_2"] = _t + " · medio" if _f != "pulgar" else _t + " · articulación"
    NOMBRES_MANO[_f + "_3"] = _t + " · punta"


# Cada dedo: x y posición del nudillo (m, mano izquierda: +x hacia el pulgar),
# largos de las tres falanges y semiejes (ancho, grueso) en la base.
_DEDO = {
    "indice":  dict(x=0.0295, y=0.094, L=(0.041, 0.023, 0.021), a=0.0100, b=0.0092),
    "medio":   dict(x=0.0105, y=0.098, L=(0.045, 0.027, 0.022), a=0.0102, b=0.0094),
    "anular":  dict(x=-0.0105, y=0.093, L=(0.042, 0.026, 0.022), a=0.0096, b=0.0088),
    "menique": dict(x=-0.0295, y=0.080, L=(0.034, 0.020, 0.020), a=0.0082, b=0.0076),
}


# Pulgar: base (CMC) en la palma, hueso apuntando hacia fuera y arriba, y la dirección
# «c» en la que se curva al flexionar (hacia la palma y hacia el meñique).
_PULGAR_BASE = (0.013, 0.002, 0.007)


_PULGAR_L = (0.050, 0.033, 0.028)


_b = _unit((0.72, 0.64, 0.26))


_c0 = (-0.45, 0.0, 0.90)


_dc = sum(_c0[i] * _b[i] for i in range(3))


_c = _unit([_c0[i] - _dc * _b[i] for i in range(3)])


R0_PULGAR = _cols(_cruz(_b, _c), _b, _c)


del _b, _c0, _dc, _c


_LIM_DEDO_1 = {"indice": ((-30, 90), (-12, 12), (-28, 12)),
               "medio": ((-30, 90), (-12, 12), (-16, 16)),
               "anular": ((-30, 90), (-12, 12), (-14, 20)),
               "menique": ((-30, 90), (-14, 14), (-14, 30))}


LIM_MANO = {
    "antebrazo": _LIBRE,
    "muneca": ((-75, 80), (-25, 25), (-35, 25)),
    "pulgar_1": ((-30, 55), (-35, 35), (-35, 65)),
    "pulgar_2": ((-15, 75), (-20, 20), (-15, 15)),
    "pulgar_3": ((-25, 90), (-12, 12), (-10, 10)),
}


for _f in DEDOS:
    LIM_MANO[_f + "_1"] = _LIM_DEDO_1[_f]
    LIM_MANO[_f + "_2"] = ((0, 110), (-8, 8), (-5, 5))
    LIM_MANO[_f + "_3"] = ((-12, 85), (-6, 6), (-4, 4))


PROP_BASE_MANO = {"tam": 1.0, "palma": 1.0, "pancho": 1.0, "grosor": 1.0, "dedos": 1.0,
                  "grosord": 1.0, "pulgar": 1.0, "anteb": 1.5, "estilo": 0.0}


PROPORCIONES_MANO = {
    "Adulta": dict(),
    "Femenina estilizada": dict(dedos=1.12, grosord=0.86, pancho=0.90, grosor=0.88,
                                pulgar=0.95, tam=0.96),
    "Masculina": dict(dedos=1.02, grosord=1.16, pancho=1.12, grosor=1.12, pulgar=1.06,
                      palma=1.04, tam=1.04),
    "Infantil / chibi": dict(estilo=1.0, dedos=0.95, grosord=1.0, pancho=0.95, tam=0.92),
}


AJUSTES_MANO = [
    ("tam", "Tamaño general", 50, 180, "Tamaño de toda la mano"),
    ("palma", "Palma (largo)", 60, 150, "Longitud de la palma"),
    ("pancho", "Palma (ancho)", 60, 150, "Ancho de la palma"),
    ("grosor", "Grosor de carne", 50, 150, "Grosor de la palma y de los dedos (de la palma al dorso)"),
    ("dedos", "Dedos (largo)", 60, 150, "Longitud de los dedos"),
    ("grosord", "Dedos (grosor)", 60, 150, "Grosor de los dedos"),
    ("pulgar", "Pulgar", 60, 150, "Tamaño del pulgar"),
    ("anteb", "Antebrazo (largo)", 0, 250, "Largo del trozo de antebrazo visible"),
    ("estilo", "Estilo caricatura", 0, 100, "0 = realista, 100 = dedos cortos y regordetes"),
]


GRUPOS_MANO = [
    ("Mano", ["tam", "palma", "pancho", "grosor"]),
    ("Dedos", ["dedos", "grosord", "pulgar"]),
    ("Otros", ["anteb", "estilo"]),
]


def _pose_mano(**dedos):
    """Construye {"ang": {...}} a partir de nombre=(rx, ry, rz)."""
    return {"ang": {k: list(v) for k, v in dedos.items()}}


def _dedos_curvados(f, mcp, pip, dip, rz=0.0):
    return {f + "_1": (mcp, 0, rz), f + "_2": (pip, 0, 0), f + "_3": (dip, 0, 0)}


def _pose_ang(*partes):
    ang = {}
    for d in partes:
        ang.update({k: list(v) for k, v in d.items()})
    return {"ang": ang}


def _mano_abierta():
    """Como la referencia: abanico completo, pulgar separado."""
    return _pose_ang({
        "indice_1": (0, 0, -13), "medio_1": (0, 0, -1), "anular_1": (0, 0, 12), "menique_1": (2, 0, 28),
        "pulgar_1": (-6, -1, 11), "pulgar_2": (-4, 0, -9), "pulgar_3": (-4, 0, -10),
        "indice_2": (3, 0, 0), "medio_2": (2, 0, 0), "anular_2": (3, 0, 0), "menique_2": (4, 0, 0),
    })


def _mano_relajada():
    return _pose_ang(
        _dedos_curvados("indice", 16, 26, 12, -5),
        _dedos_curvados("medio", 24, 36, 18, 0),
        _dedos_curvados("anular", 32, 44, 22, 4),
        _dedos_curvados("menique", 38, 48, 26, 10),
        {"pulgar_1": (10, 0, 4), "pulgar_2": (16, 0, 0), "pulgar_3": (18, 0, 0)})


def _mano_suave():
    """Dedos casi juntos y algo curvados, pulgar abierto (referencia CSP)."""
    return _pose_ang(
        _dedos_curvados("indice", 8, 22, 12, -3),
        _dedos_curvados("medio", 14, 28, 16, 0),
        _dedos_curvados("anular", 22, 34, 18, 3),
        _dedos_curvados("menique", 30, 38, 22, 9),
        {"pulgar_1": (4, 0, 0), "pulgar_2": (12, 0, -6), "pulgar_3": (10, 0, 0)})


def _mano_junta():
    return _pose_ang({
        "indice_1": (0, 0, 0), "medio_1": (0, 0, 0), "anular_1": (0, 0, 0), "menique_1": (0, 0, 2),
        "pulgar_1": (6, 0, 38), "pulgar_2": (6, 0, 0), "pulgar_3": (4, 0, 0),
    })


def _mano_puno():
    return _pose_ang(
        _dedos_curvados("indice", 72, 94, 54, -3),
        _dedos_curvados("medio", 76, 100, 56, 0),
        _dedos_curvados("anular", 80, 100, 56, 2),
        _dedos_curvados("menique", 84, 100, 56, 8),
        {"pulgar_1": (2, -35, 24), "pulgar_2": (69, 0, -15), "pulgar_3": (40, 0, 10)})


def _mano_senalar():
    return _pose_ang(
        _dedos_curvados("indice", 0, 0, 0, -4),
        _dedos_curvados("medio", 76, 100, 56, 0),
        _dedos_curvados("anular", 72, 98, 55, 2),
        _dedos_curvados("menique", 66, 96, 52, 8),
        {"pulgar_1": (2, -35, 22), "pulgar_2": (75, 0, -15), "pulgar_3": (34, 0, 10)})


def _mano_paz():
    """V abierta; anular y meñique en arco y el pulgar cruzado por encima."""
    return _pose_ang(
        _dedos_curvados("indice", 0, 0, 0, -14),
        _dedos_curvados("medio", 0, 0, 0, 11),
        _dedos_curvados("anular", 72, 98, 55, 2),
        _dedos_curvados("menique", 66, 96, 52, 8),
        {"pulgar_1": (1, -35, 28), "pulgar_2": (75, 0, -15), "pulgar_3": (30, 0, 10)})


def _mano_pulgar_arriba():
    return _pose_ang(
        _dedos_curvados("indice", 76, 96, 55, -3),
        _dedos_curvados("medio", 76, 100, 56, 0),
        _dedos_curvados("anular", 72, 98, 55, 2),
        _dedos_curvados("menique", 66, 96, 52, 8),
        {"antebrazo": (0, 0, 48), "pulgar_1": (-8, 0, 4), "pulgar_2": (-6, 0, -8), "pulgar_3": (-10, 0, -8)})


def _mano_ok():
    return _pose_ang(
        _dedos_curvados("indice", 42, 74, 58, -28),
        _dedos_curvados("medio", 8, 14, 8, -1),
        _dedos_curvados("anular", 14, 20, 12, 8),
        _dedos_curvados("menique", 20, 26, 16, 18),
        {"pulgar_1": (8, -20, 20), "pulgar_2": (31, 0, 6), "pulgar_3": (-8, 0, 4)})


def _mano_pinza():
    return _pose_ang(
        _dedos_curvados("indice", 49, 56, 85, -28),
        _dedos_curvados("medio", 66, 86, 45, 0),
        _dedos_curvados("anular", 68, 90, 48, 3),
        _dedos_curvados("menique", 66, 90, 48, 8),
        {"pulgar_1": (6, 23, 28), "pulgar_2": (30, 0, 11), "pulgar_3": (-14, 0, 3)})


def _mano_esfera():
    return _pose_ang(
        _dedos_curvados("indice", 38, 44, 26, -12),
        _dedos_curvados("medio", 40, 46, 26, -3),
        _dedos_curvados("anular", 42, 48, 28, 6),
        _dedos_curvados("menique", 44, 50, 30, 16),
        {"pulgar_1": (10, 0, -8), "pulgar_2": (22, 0, 0), "pulgar_3": (18, 0, 0)})


def _mano_garra():
    return _pose_ang(
        _dedos_curvados("indice", 10, 70, 45, -12),
        _dedos_curvados("medio", 12, 74, 48, -3),
        _dedos_curvados("anular", 14, 76, 48, 6),
        _dedos_curvados("menique", 16, 74, 46, 16),
        {"pulgar_1": (14, 0, -10), "pulgar_2": (30, 0, 0), "pulgar_3": (30, 0, 0)})


POSES_MANO = {
    "Abierta": _mano_abierta,
    "Relajada": _mano_relajada,
    "Gesto suave": _mano_suave,
    "Dedos juntos": _mano_junta,
    "Puño": _mano_puno,
    "Señalar": _mano_senalar,
    "Paz": _mano_paz,
    "Pulgar arriba": _mano_pulgar_arriba,
    "OK": _mano_ok,
    "Pinza": _mano_pinza,
    "Sostener esfera": _mano_esfera,
    "Garra": _mano_garra,
}


# --- Poses de la lámina de referencia ----------------------------------------
# Por dedo (índice, corazón, anular, meñique): (nudillo, medio, punta, lateral)
_RECTO = (0, 0, 0, 0)


_CERRADOS = ((76, 96, 55, -3), (76, 100, 56, 0), (72, 98, 55, 2), (66, 96, 52, 8))


_PULGAR_CRUZADO = ((2, -35, 24), (69, 0, -15), (40, 0, 10))


_PULGAR_FUERA = ((-6, -1, 11), (-4, 0, -9), (-4, 0, -10))


def _de_lamina(dedos, pulgar, **extra):
    def crear():
        partes = [_dedos_curvados(f, *v) for f, v in zip(DEDOS, dedos)]
        partes.append({"pulgar_" + str(i + 1): v for i, v in enumerate(pulgar)})
        return _pose_ang(*partes, extra)
    return crear


_C = _CERRADOS


POSES_LAMINA = {
    "Sostener lápiz": _de_lamina(((49, 56, 40, -22), (55, 70, 40, -6), (70, 92, 50, 3), (70, 94, 50, 8)),
                                 ((6, 23, 28), (30, 0, 11), (-5, 0, 3))),
    "Cuernos": _de_lamina(((0, 0, 0, -10), _C[1], _C[2], (0, 0, 0, 18)), _PULGAR_CRUZADO),
    "Llamada": _de_lamina((_C[0], _C[1], _C[2], (0, 4, 4, 28)), _PULGAR_FUERA),
    "Pistola": _de_lamina(((0, 0, 0, -3), (0, 0, 0, 0), _C[2], _C[3]), _PULGAR_FUERA),
    "Tres dedos": _de_lamina(((0, 0, 0, -12), (0, 0, 0, 0), (0, 0, 0, 12), _C[3]), _PULGAR_CRUZADO),
    "Forma de C": _de_lamina(((28, 42, 30, -3), (30, 44, 30, 0), (32, 46, 30, 3), (34, 46, 30, 8)),
                             ((-10, 0, 0), (20, 0, -8), (30, 0, 0))),
    "Medio corazón": _de_lamina(((20, 70, 50, -4), (55, 85, 50, 0), (62, 90, 50, 3), (66, 90, 50, 8)),
                                ((-8, 0, -4), (4, 0, -8), (20, 0, 0))),
    "Sostener bastón": _de_lamina(((58, 78, 45, -3), (64, 82, 46, 0), (70, 86, 48, 3), (74, 90, 50, 8)),
                                  ((10, -25, 22), (35, 0, -8), (30, 0, 6))),
    "Curva desde meñique": _de_lamina(((10, 14, 8, -8), (30, 38, 20, -1), (52, 64, 34, 4), (70, 84, 46, 10)),
                                      ((4, 0, 2), (12, 0, -6), (10, 0, 0))),
    "Mano caída": _de_lamina(((10, 18, 10, -6), (24, 28, 14, 0), (32, 34, 18, 4), (30, 30, 16, 12)),
                             ((14, 0, 10), (12, 0, 0), (10, 0, 0)), muneca=(40, 0, 0)),
    "Abanico curvo": _de_lamina(((-10, 30, 20, -18), (0, 36, 24, -2), (10, 42, 26, 12), (18, 46, 28, 28)),
                                ((-14, 0, -6), (14, 0, -8), (20, 0, -6))),
}


class FiguraMano(FiguraBase):
    """Mano izquierda (o derecha, reflejada) con antebrazo, muñeca y 15 articulaciones
    de dedos."""
    ID = "mano"
    ORDEN = ORDEN_MANO
    NOMBRES = NOMBRES_MANO
    PROP_BASE = PROP_BASE_MANO
    PROPORCIONES = PROPORCIONES_MANO
    POSES = dict(POSES_MANO, **POSES_LAMINA)
    AJUSTES = AJUSTES_MANO
    GRUPOS = GRUPOS_MANO
    SEL_DEF = "indice_1"
    ETIQ_TAB = "Mano"
    TIENE_ALTURA = False
    USA_SIMETRIA = False
    TIENE_SUELO = False
    VISTA_DEF = (0.0, 0.0)
    VISTAS = [("Palma", 0, 0), ("Dorso", 180, 0), ("Lado", 90, 0), ("Arriba", 0, 89),
              ("3/4", 35, 15)]
    GIRO_LIBRE = ()
    DIR_MEJORADA = True
    CONTORNO_UNIDO = True

    def __init__(self, lado=1):
        self.prop = dict(PROP_BASE_MANO)
        self.prop.update(PROPORCIONES_MANO["Adulta"])
        self.lado = lado
        self.rot0 = {"pulgar_1": R0_PULGAR}
        self.ang = {n: [0.0, 0.0, 0.0] for n in self.ORDEN}
        self.raiz_y = 0.0
        self.simetria = False
        self.esq, self.partes, self.guias, self.anclas = {}, [], [], {}
        self.alto = 1.3
        self._construir()
        self.aplicar_pose(self.pose_reposo())

    # --- ganchos
    def limites(self, nombre):
        return LIM_MANO.get(nombre, _LIBRE)

    def pareja(self, nombre):
        return nombre

    def pose_reposo(self):
        return _mano_abierta()

    def k_raiz(self):
        return 1.0

    def centro(self):
        return (0.0, self.alto * 0.5, 0.0)

    def espejo(self):
        """Cambia de mano (izquierda <-> derecha) conservando la pose."""
        self.lado = -self.lado
        self._construir()

    def _extra_a_dict(self, d):
        d["lado"] = self.lado

    def _extra_desde_dict(self, d):
        lado = d.get("lado")
        if lado in (1, -1) and lado != self.lado:
            self.lado = lado
            self._construir()

    def grupo(self, dueno):
        """Piezas que comparten contorno: la palma, y cada dedo (o falange muy doblada)."""
        dedo, _, n = dueno.partition("_")
        if dedo == "pulgar":
            rx, _, rz = self.ang["pulgar_1"]
            doblado = rx > 15 or rz > 20
            return "pulgar" if doblado else ("base" if n == "1" else "pulgar_libre")
        if not n:
            return "base"
        corte = 1
        for i in (2, 3):
            if i <= int(n) and abs(self.ang[dedo + "_" + str(i)][0]) > 35:
                corte = i
        return dedo + str(corte)

    # --- geometría
    def _construir(self):
        p = self.prop
        E = ESC_MANO * p["tam"]
        sx = float(self.lado)
        k = min(1.0, max(0.0, p["estilo"]))
        g = p["grosor"]
        gd = p["grosord"] * (1.0 + 0.40 * k)         # grosor de los dedos
        gz = 0.5 + 0.5 * g                           # grosor palma-dorso
        ld = p["dedos"] * (1.0 - 0.28 * k)           # largo de los dedos
        lp = p["palma"] * (1.0 - 0.06 * k)
        wp = p["pancho"] * (1.0 + 0.04 * k)
        gt = p["pulgar"]
        Ls = 0.065 * p["anteb"]

        esq = {"antebrazo": (None, (0.0, 0.04, 0.0)),
               "muneca": ("antebrazo", (0.0, Ls * E, 0.0))}
        bx, by, bz = _PULGAR_BASE
        esq["pulgar_1"] = ("muneca", (sx * bx * wp * E, by * lp * E, bz * gz * E))
        esq["pulgar_2"] = ("pulgar_1", (0.0, _PULGAR_L[0] * gt * E, 0.0))
        esq["pulgar_3"] = ("pulgar_2", (0.0, _PULGAR_L[1] * gt * E, 0.0))
        for f in DEDOS:
            d = _DEDO[f]
            esq[f + "_1"] = ("muneca", (sx * d["x"] * wp * E, d["y"] * lp * E, 0.0))
            esq[f + "_2"] = (f + "_1", (0.0, d["L"][0] * ld * E, 0.0))
            esq[f + "_3"] = (f + "_2", (0.0, d["L"][1] * ld * E, 0.0))
        self.esq = esq

        partes, guias = [], []
        loft = hacer_loft(partes, guias)

        def bola(j, r):
            partes.append(("b", j, j, _O, r * E, "atras"))

        # --- antebrazo (trozo) y muñeca
        a0, a1 = 0.0305 * (0.6 + 0.4 * wp), 0.0270 * (0.6 + 0.4 * wp)
        b0, b1 = 0.0245 * gz, 0.0190 * gz
        loft("antebrazo", [(0.0, 0.0, 0.0, a0 * E, b0 * E),
                           (0.006 * E, 0.0, 0.0, a0 * E, b0 * E),
                           (Ls * 0.55 * E, 0.0, 0.0, (a0 * 0.5 + a1 * 0.5) * E * 1.02, (b0 + b1) * 0.5 * E),
                           (Ls * E, 0.0, 0.0, a1 * E, b1 * E)], nob0=1)
        partes.append(("e", "muneca", "muneca", _O, (a1 * E, 0.0195 * gz * E, 0.0195 * gz * E), "atras"))

        # --- palma
        # (y, semiancho, semigrueso, desvío en x): el borde superior baja hacia el meñique
        palma = [(-0.010, 0.0240, 0.0180, 0.0), (0.004, 0.0255, 0.0182, 0.0010),
                 (0.018, 0.0310, 0.0176, 0.0018), (0.034, 0.0355, 0.0164, 0.0018),
                 (0.052, 0.0386, 0.0150, 0.0010), (0.068, 0.0402, 0.0138, 0.0004),
                 (0.078, 0.0400, 0.0130, 0.0004), (0.087, 0.0362, 0.0118, 0.0030),
                 (0.094, 0.0300, 0.0100, 0.0065), (0.099, 0.0200, 0.0070, 0.0090)]
        loft("muneca", [(y * lp * E if y > 0 else y * E, sx * oa * E, 0.0,
                         a * wp * E, b * gz * E) for (y, a, b, oa) in palma],
             nob0=1, guia=False)
        # canto carnoso del lado del meñique (suave, apenas sale de la silueta)
        partes.append(("e", "muneca", "muneca", (sx * -0.024 * wp * E, 0.038 * lp * E, 0.001 * E),
                       (0.0135 * wp * E, 0.030 * lp * E, 0.010 * gz * E), "atras"))

        # --- pulgar
        t1, t2, t3 = _PULGAR_L
        gp = gt * gd
        loft("pulgar_1", [(s_ * gt * E, 0.0, 0.0, a_ * gp * E, a_ * 0.80 * gp * gz * E) for s_, a_ in
                          ((-0.004, 0.0150), (t1 * 0.30, 0.0208), (t1 * 0.65, 0.0170),
                           (t1, 0.0122))], guia=False)
        loft("pulgar_2", [(s * E, oa, ob, a * E, b * E) for (s, oa, ob, a, b) in
                          _hueso(t2 * gt, 0.0120 * gp, 0.0108 * gp, 0.0104 * gp * gz, 0.0096 * gp * gz)], guia=False)
        loft("pulgar_3", [(s * E, oa, ob, a * E, b * E) for (s, oa, ob, a, b) in
                          _hueso(t3 * gt, 0.0108 * gp, 0.0092 * gp, 0.0096 * gp * gz, 0.0084 * gp * gz,
                                 punta=True)], guia=False)
        bola("pulgar_2", 0.0118 * gp)
        bola("pulgar_3", 0.0106 * gp)
        partes.append(("c", "pulgar_1", ("muneca", (sx * 0.024 * wp * E, 0.062 * lp * E, 0.0)),
                       0.0095 * gd * E, ("pulgar_2", (0.0, -0.004 * E, 0.0)), 0.0100 * gp * E))

        # --- dedos
        for f in DEDOS:
            d = _DEDO[f]
            a, b = d["a"] * gd, d["b"] * gd * gz
            for i in range(3):
                j = f + "_" + str(i + 1)
                L = d["L"][i] * ld
                loft(j, _perfil(L, a, b, _FALANGE[i], E), guia=False)
                # la bola del nudillo se funde con la palma (si no, se ve como una esfera)
                partes.append(("b", j if i else "muneca", j, _O, a * (0.80, 0.92, 0.84)[i] * E, "atras"))
        def mp(x, y, z):
            return (sx * x * wp * E, y * lp * E, z * gz * E)

        # --- guías: eje naranja (palma y dorso) y anillos grises
        for z, n in ((0.0192, 1.0), (-0.0192, -1.0)):
            _surco(guias, "muneca", [mp(0.0, y, z * k_) for y, k_ in
                                     ((0.0, 1.0), (0.03, 0.9), (0.06, 0.8), (0.098, 0.65))],
                   (0.0, 0.0, n), eje=True)
            _surco(guias, "antebrazo", [(0.0, 0.0, z * gz * E), (0.0, Ls * E, z * gz * E)],
                   (0.0, 0.0, n), eje=True)
        _anillo(guias, "muneca", 0.064 * lp * E, 0.0412 * wp * E, 0.0149 * gz * E)
        _anillo(guias, "muneca", 0.0, 0.0254 * wp * E, 0.0187 * gz * E)
        for f in DEDOS:
            d = _DEDO[f]
            for i_, t in ((2, 0.95), (3, 0.88)):
                _anillo(guias, f + "_" + str(i_), 0.0, d["a"] * gd * t * E, d["b"] * gd * gz * t * E)
        self.partes, self.guias = partes, guias

        anclas = {"antebrazo": ("muneca", _O),
                  "muneca": ("muneca", (0.0, 0.060 * lp * E, 0.0)),
                  "pulgar_1": ("pulgar_2", _O), "pulgar_2": ("pulgar_3", _O),
                  "pulgar_3": ("pulgar_3", (0.0, t3 * gt * E, 0.0))}
        for f in DEDOS:
            L = [v * ld for v in _DEDO[f]["L"]]
            anclas[f + "_1"] = (f + "_2", _O)
            anclas[f + "_2"] = (f + "_3", _O)
            anclas[f + "_3"] = (f + "_3", (0.0, L[2] * E, 0.0))
        self.anclas = anclas

        largo = max(_DEDO[f]["y"] * lp + sum(_DEDO[f]["L"]) * ld for f in DEDOS)
        self.alto = 0.08 + (Ls + largo) * E
