"""Pie: datos, poses y geometría."""
from .base import FiguraBase, hacer_loft
from .datos_cuerpo import _LIBRE
from .comunes import _O, _perfil, _surco
from ..nucleo.algebra import rot_x


# =============================================================================
#                                      PIE
# =============================================================================
ESC_PIE = 3.8


SUELO_PIE = -0.095            # y de la planta respecto al tobillo (m)


LARGO_PIERNA = 0.085          # trozo de pierna visible sobre el tobillo (m)


DEDOS_PIE = ("1", "2", "3", "4", "5")


ORDEN_PIE = ["pierna", "tobillo", "antepie"]


for _i in DEDOS_PIE:
    ORDEN_PIE += ["dedo_" + _i + "_1", "dedo_" + _i + "_2"]


_NOM_PIE = {"1": "Dedo gordo", "2": "2.º dedo", "3": "3.er dedo", "4": "4.º dedo", "5": "Meñique"}


NOMBRES_PIE = {"pierna": "Pierna", "tobillo": "Tobillo", "antepie": "Antepié"}


for _i, _t in _NOM_PIE.items():
    NOMBRES_PIE["dedo_" + _i + "_1"] = _t + " · base"
    NOMBRES_PIE["dedo_" + _i + "_2"] = _t + " · punta"


# Dedos del pie izquierdo: x (m, -x = lado del dedo gordo), z de la base, largos de las
# dos falanges y semiejes (ancho, alto).
_DEDO_PIE = {
    "1": dict(x=-0.0230, z=0.122, L=(0.040, 0.036), a=0.0180, b=0.0135),
    "2": dict(x=-0.0030, z=0.134, L=(0.033, 0.026), a=0.0102, b=0.0092),
    "3": dict(x=0.0130, z=0.132, L=(0.030, 0.023), a=0.0096, b=0.0086),
    "4": dict(x=0.0260, z=0.124, L=(0.026, 0.020), a=0.0088, b=0.0078),
    "5": dict(x=0.0365, z=0.110, L=(0.022, 0.017), a=0.0080, b=0.0072),
}


_ANTEPIE_POS = (0.0, -0.065, 0.055)          # articulación del antepié (m)


LIM_PIE = {
    "pierna": _LIBRE,
    "tobillo": ((-35, 50), (-30, 30), (-25, 25)),
    "antepie": ((-45, 30), (-10, 10), (-12, 12)),
}


for _i in DEDOS_PIE:
    LIM_PIE["dedo_" + _i + "_1"] = ((-70, 50), (-8, 8), (-22, 22)) if _i != "1" \
        else ((-75, 45), (-10, 10), (-18, 25))
    LIM_PIE["dedo_" + _i + "_2"] = ((-15, 80), (-6, 6), (-6, 6)) if _i != "1" \
        else ((-20, 75), (-8, 8), (-6, 6))


PROP_BASE_PIE = {"tam": 1.0, "largo": 1.0, "ancho": 1.0, "alto": 1.0, "dedos": 1.0,
                 "grosord": 1.0, "pierna": 1.0, "estilo": 0.0}


PROPORCIONES_PIE = {
    "Adulto": dict(ancho=1.10),
    "Femenino estilizado": dict(largo=1.04, ancho=1.00, alto=0.92, grosord=0.88, dedos=1.05,
                                pierna=0.88, tam=0.96),
    "Masculino": dict(largo=1.05, ancho=1.18, alto=1.06, grosord=1.12, pierna=1.12, tam=1.06),
    "Infantil / chibi": dict(estilo=1.0, largo=0.92, ancho=1.12, tam=0.90),
}


AJUSTES_PIE = [
    ("tam", "Tamaño general", 50, 180, "Tamaño de todo el pie"),
    ("largo", "Pie (largo)", 60, 150, "Longitud del pie"),
    ("ancho", "Pie (ancho)", 60, 150, "Ancho del pie"),
    ("alto", "Empeine (alto)", 60, 150, "Altura del pie sobre el suelo"),
    ("dedos", "Dedos (largo)", 60, 150, "Longitud de los dedos"),
    ("grosord", "Dedos (grosor)", 60, 150, "Grosor de los dedos"),
    ("pierna", "Pierna (grosor)", 60, 150, "Grosor del trozo de pierna"),
    ("estilo", "Estilo caricatura", 0, 100, "0 = realista, 100 = dedos cortos y regordetes"),
]


GRUPOS_PIE = [
    ("Pie", ["tam", "largo", "ancho", "alto"]),
    ("Dedos", ["dedos", "grosord"]),
    ("Otros", ["pierna", "estilo"]),
]


_DEDOS_REF = {"dedo_1_1": (5, 0, 4), "dedo_1_2": (-3, 0, 0),
              "dedo_2_1": (2, 0, 1), "dedo_2_2": (4, 0, 0),
              "dedo_3_1": (2, 0, -1), "dedo_3_2": (5, 0, 0),
              "dedo_4_1": (3, 0, -3), "dedo_4_2": (6, 0, 0),
              "dedo_5_1": (4, 0, -7), "dedo_5_2": (7, 0, 0)}


def _pie_reposo():
    return {"ang": dict(_DEDOS_REF), "apoyar": True}


def _pie_planta():
    """Pie levantado mostrando la suela (usar con la vista «Planta»)."""
    return {"ang": dict(_DEDOS_REF), "raiz_y": 0.30}


def _pie_en_el_aire():
    a = {"tobillo": (22, 0, 6), "antepie": (6, 0, 0)}
    for n, i in enumerate(DEDOS_PIE):
        a["dedo_" + i + "_1"] = (4 + 3 * n, 0, 0)
        a["dedo_" + i + "_2"] = (10 + 5 * n, 0, 0)
    return {"ang": a, "raiz_y": 0.25}


def _pie_empeine_arqueado():
    a = {"tobillo": (-28, 0, 0), "antepie": (-8, 0, 0)}
    for i in DEDOS_PIE:
        a["dedo_" + i + "_1"] = (-35, 0, 0)
        a["dedo_" + i + "_2"] = (-6, 0, 0)
    return {"ang": a, "raiz_y": 0.20}


def _pie_puntillas():
    a = {"tobillo": (50, 0, 0)}
    for i in DEDOS_PIE:
        a["dedo_" + i + "_1"] = (-58, 0, 0)
    return {"ang": a, "apoyar": True}


def _pie_extendido():
    a = {"tobillo": (50, 0, 0), "antepie": (14, 0, 0)}
    for i in DEDOS_PIE:
        a["dedo_" + i + "_1"] = (8, 0, 0)
        a["dedo_" + i + "_2"] = (10, 0, 0)
    return {"ang": a, "raiz_y": 0.30}


def _pie_talon():
    a = {"tobillo": (-22, 0, 0)}
    for i in DEDOS_PIE:
        a["dedo_" + i + "_1"] = (-6, 0, 0)
    return {"ang": a, "apoyar": True}


def _pie_garra():
    a = {}
    for i in DEDOS_PIE:
        a["dedo_" + i + "_1"] = (34, 0, 0)
        a["dedo_" + i + "_2"] = (58, 0, 0)
    return {"ang": a, "apoyar": True}


def _pie_abierto():
    a = {"dedo_1_1": (-14, 0, 16), "dedo_2_1": (-10, 0, 7), "dedo_3_1": (-8, 0, 0),
         "dedo_4_1": (-10, 0, -8), "dedo_5_1": (-12, 0, -16)}
    return {"ang": a, "apoyar": True}


def _pie_gordo_arriba():
    return {"ang": {"dedo_1_1": (-50, 0, 0), "dedo_1_2": (-6, 0, 0)}, "apoyar": True}


def _pie_borde_externo():
    return {"ang": {"tobillo": (0, 0, -18), "dedo_1_1": (0, 0, 3)}, "apoyar": True}


POSES_PIE = {
    "Reposo": _pie_reposo,
    "Planta (referencia)": _pie_planta,
    "Puntillas": _pie_puntillas,
    "En el aire": _pie_en_el_aire,
    "Empeine arqueado": _pie_empeine_arqueado,
    "Pie extendido": _pie_extendido,
    "Talón": _pie_talon,
    "Dedos en garra": _pie_garra,
    "Dedos abiertos": _pie_abierto,
    "Dedo gordo arriba": _pie_gordo_arriba,
    "Borde externo": _pie_borde_externo,
}


class FiguraPie(FiguraBase):
    """Pie izquierdo (o derecho, reflejado) con un trozo de pierna, tobillo, antepié y
    cinco dedos."""
    ID = "pie"
    ORDEN = ORDEN_PIE
    NOMBRES = NOMBRES_PIE
    PROP_BASE = PROP_BASE_PIE
    PROPORCIONES = PROPORCIONES_PIE
    POSES = POSES_PIE
    AJUSTES = AJUSTES_PIE
    GRUPOS = GRUPOS_PIE
    SEL_DEF = "tobillo"
    ETIQ_TAB = "Pie"
    ETIQ_ALTURA = "Altura"
    TIENE_ALTURA = True
    USA_SIMETRIA = False
    TIENE_SUELO = True
    K_SUELO = 0.6
    GRID_N = 6
    SOMBRA = (0.34, 0.66, 0.26)
    ARO = None
    VISTA_DEF = (35.0, 14.0)
    VISTAS = [("Frente", 0, 0), ("Lado", 90, 0), ("Planta", 0, -89), ("Arriba", 0, 89),
              ("3/4", 35, 14)]
    GIRO_LIBRE = ("tobillo", "antepie")
    DIR_MEJORADA = True
    CONTORNO_UNIDO = True

    def __init__(self, lado=1):
        self.prop = dict(PROP_BASE_PIE)
        self.prop.update(PROPORCIONES_PIE["Adulto"])
        self.lado = lado
        self.rot0 = {"dedo_" + i + "_1": rot_x(90.0) for i in DEDOS_PIE}
        self.ang = {n: [0.0, 0.0, 0.0] for n in self.ORDEN}
        self.raiz_y = 0.0
        self.simetria = False
        self.esq, self.partes, self.guias, self.anclas = {}, [], [], {}
        self.puntos_suelo = []
        self.alto = 1.3
        self._construir()
        self.aplicar_pose(self.pose_reposo())

    # --- ganchos
    def grupo(self, dueno):
        """Contorno propio para cada dedo; el resto del pie es una sola pieza."""
        return dueno[:6] if dueno.startswith("dedo_") else "base"

    def limites(self, nombre):
        return LIM_PIE.get(nombre, _LIBRE)

    def pareja(self, nombre):
        return nombre

    def pose_reposo(self):
        return _pie_reposo()

    def k_raiz(self):
        return 1.0

    def centro(self):
        return (0.0, 0.40, 0.25)

    def espejo(self):
        """Cambia de pie (izquierdo <-> derecho) conservando la pose."""
        self.lado = -self.lado
        self._construir()

    def _extra_a_dict(self, d):
        d["lado"] = self.lado

    def _extra_desde_dict(self, d):
        lado = d.get("lado")
        if lado in (1, -1) and lado != self.lado:
            self.lado = lado
            self._construir()

    def aplicar_pose(self, pose):
        super().aplicar_pose(pose)
        if pose.get("apoyar"):
            self.apoyar()

    def apoyar(self):
        """Ajusta la altura para que el punto más bajo del pie toque el suelo."""
        self.raiz_y = 0.0
        fk = self.fk()
        bajo = None
        for j, off, r in self.puntos_suelo:
            y = self.punto(fk, j, off)[1] - r
            bajo = y if bajo is None else min(bajo, y)
        if bajo is not None:
            self.raiz_y = -bajo

    # --- geometría
    def _construir(self):
        p = self.prop
        E = ESC_PIE * p["tam"]
        sx = float(self.lado)
        k = min(1.0, max(0.0, p["estilo"]))
        lf, wf, hf = p["largo"], p["ancho"], p["alto"]
        ld = p["dedos"] * (1.0 - 0.25 * k)
        gd = p["grosord"] * (1.0 + 0.35 * k)
        gl = p["pierna"]
        Hs = SUELO_PIE
        Hy = lambda y: (y - Hs) * hf + Hs               # escala la altura sobre el suelo

        # antepié: articulación a mitad del pie (en el sistema del tobillo)
        ap = (0.0, Hy(_ANTEPIE_POS[1]), _ANTEPIE_POS[2] * lf)
        # la pierna arranca LARGO_PIERNA por encima del tobillo, y éste -Hs sobre el suelo
        esq = {"pierna": (None, (0.0, (LARGO_PIERNA - Hs) * E, 0.0)),
               "tobillo": ("pierna", (0.0, -LARGO_PIERNA * E, 0.0)),
               "antepie": ("tobillo", (0.0, ap[1] * E, ap[2] * E))}
        for i in DEDOS_PIE:
            d = _DEDO_PIE[i]
            yc = Hs + d["b"] * gd * (0.6 + 0.4 * hf)
            esq["dedo_" + i + "_1"] = ("antepie", (sx * d["x"] * wf * E, (yc - ap[1]) * E,
                                                   (d["z"] * lf - ap[2]) * E))
            esq["dedo_" + i + "_2"] = ("dedo_" + i + "_1", (0.0, d["L"][0] * ld * lf * E, 0.0))
        self.esq = esq

        partes, guias = [], []
        loft = hacer_loft(partes, guias)

        # --- pierna (tramo visible) y rótula del tobillo
        ga, gb = 0.0325 * gl * (0.6 + 0.4 * wf), 0.0345 * gl
        loft("pierna", [(0.0, 0.0, -0.012 * E, 0.0360 * gl * E, 0.0385 * gl * E),
                        (-LARGO_PIERNA * 0.5 * E, 0.0, -0.011 * E, 0.0340 * gl * E, 0.0365 * gl * E),
                        (-LARGO_PIERNA * E, 0.0, -0.010 * E, ga * E, gb * E),
                        (-(LARGO_PIERNA + 0.030) * E, 0.0, -0.008 * E, ga * 1.0 * E, gb * 0.98 * E)], nob1=1)
        partes.append(("e", "pierna", "tobillo", (0.0, -0.010 * E, -0.006 * E),
                       (ga * 0.95 * E, 0.035 * E, 0.034 * E), "atras"))

        for lado_, y_ in ((-1.0, 0.004), (1.0, -0.008)):
            partes.append(("e", "pierna", "tobillo", (sx * lado_ * ga * 0.82 * E, y_ * E, -0.010 * E),
                           (0.0085 * gl * E, 0.014 * E, 0.012 * E), "atras"))

        # --- retropié (tobillo): talón, empeine y arco, hasta el antepié
        # (z, semiancho, y superior, y inferior, desplazamiento en x)
        rear = [(-0.0685, 0.016, -0.050, -0.088, 0.0020), (-0.0650, 0.024, -0.035, -0.093, 0.0020),
                (-0.0560, 0.0300, -0.020, -0.095, 0.0020), (-0.0400, 0.0322, -0.005, -0.095, 0.0015),
                (-0.0150, 0.0325, 0.005, -0.095, 0.0020), (0.0100, 0.0275, -0.005, -0.090, 0.0060),
                (0.0350, 0.0262, -0.025, -0.085, 0.0080), (0.0580, 0.0320, -0.045, -0.085, 0.0040)]
        secs = []
        for z, a, top, bot, dx in rear:
            yt, yb = Hy(top), Hy(bot)
            secs.append((z * lf * E, sx * dx * wf * E, (yt + yb) * 0.5 * E, a * wf * E,
                         max(0.003, (yt - yb) * 0.5) * E))
        loft("tobillo", secs, eje="z", nob0=1)

        # --- antepié: de la mitad del pie a la línea de los dedos (cabezas de los metatarsianos)
        # (z, semiancho, y superior, y inferior, desplazamiento en x hacia el dedo gordo)
        fore = [(0.058, 0.0320, -0.045, -0.085, 0.0040), 
                (0.082, 0.0410, -0.052, -0.092, 0.0010),
                (0.102, 0.0470, -0.058, -0.095, -0.0020), 
                (0.118, 0.0485, -0.062, -0.095, -0.0030),
                (0.132, 0.0450, -0.066, -0.094, -0.0035), 
                (0.142, 0.0350, -0.070, -0.092, -0.0030),
                (0.148, 0.0200, -0.074, -0.090, -0.0020),
                (0.150, 0.0080, -0.076, -0.088, -0.0010)]
        secs = []
        for z, a, top, bot, dx in fore:
            yt, yb = Hy(top), Hy(bot)
            secs.append(((z * lf - ap[2]) * E, sx * dx * wf * E, ((yt + yb) * 0.5 - ap[1]) * E,
                         a * wf * E, max(0.003, (yt - yb) * 0.5) * E))
        loft("antepie", secs, eje="z", nob1=2)

        # --- dedos: cuello estrecho y yema redonda
        # Perfiles más aplanados en la base para integrarse con la planta
        base = ((0.0, 1.0, 0.9, 0.0), (0.3, 0.92, 0.85, 0.0), (0.7, 0.84, 0.82, 0.0), (1.0, 0.88, 0.86, 0.0))
        base_g = ((0.0, 1.0, 0.9, 0.0), (0.3, 0.95, 0.88, 0.0), (0.7, 0.90, 0.86, 0.0), (1.0, 0.92, 0.88, 0.0))
        
        # Yemas más anchas y almohadilladas
        yema = ((0.0, 0.88, 0.86, 0.0), (0.2, 0.96, 0.95, -0.02), (0.5, 0.98, 0.96, -0.08),
                (0.75, 0.82, 0.82, -0.12), (0.9, 0.52, 0.52, -0.08), (1.0, 0.15, 0.15, 0.0))
        yema_g = ((0.0, 0.92, 0.88, 0.0), (0.2, 0.98, 0.97, -0.02), (0.5, 1.0, 0.98, -0.08),
                  (0.75, 0.88, 0.86, -0.12), (0.9, 0.58, 0.58, -0.08), (1.0, 0.20, 0.20, 0.0))
        
        for i in DEDOS_PIE:
            d = _DEDO_PIE[i]
            a, b = d["a"] * gd * wf, d["b"] * gd * (0.6 + 0.4 * hf)
            for n, tabla in enumerate((base_g if i == "1" else base, yema_g if i == "1" else yema)):
                j = "dedo_" + i + "_" + str(n + 1)
                L = d["L"][n] * ld * lf
                loft(j, _perfil(L, a, b, tabla, E), guia=False)
                
                # Elipsoide que simula el nudillo. Achatado en Y para no abultar la planta.
                rx = a * (0.95 if n == 0 else 1.0) * E
                ry = b * (0.85 if n == 0 else 1.0) * E
                rz = a * (0.95 if n == 0 else 1.0) * E
                partes.append(("e", j if n else "antepie", j, _O, (rx, ry, rz), "atras"))
        self.partes = partes

        # --- planta: talón, borde externo y almohadillas del antepié
        def pt(j, x, y, z):
            oy, oz = (ap[1], ap[2]) if j == "antepie" else (0.0, 0.0)
            return (sx * x * wf * E, (Hy(y) - oy) * E, (z * lf - oz) * E)

        # --- guías: eje naranja por el empeine y la planta
        guias = []
        for j_, tabla, oy, oz in (("tobillo", rear, 0.0, 0.0), ("antepie", fore, ap[1], ap[2])):
            for col, n in ((2, 1.0), (3, -1.0)):
                _surco(guias, j_, [(0.0, (Hy(r[col]) - oy) * E, (r[0] * lf - oz) * E) for r in tabla],
                       (0.0, n, 0.0), eje=True)
        self.guias = guias

        # --- puntos de apoyo (para «apoyar» el pie en el suelo)
        pts = [("tobillo", (0.0, Hy(-0.095) * E, -0.052 * lf * E), 0.0),
               ("tobillo", (sx * 0.026 * wf * E, Hy(-0.093) * E, -0.045 * lf * E), 0.0),
               ("tobillo", (sx * -0.026 * wf * E, Hy(-0.093) * E, -0.045 * lf * E), 0.0),
               ("tobillo", (sx * 0.032 * wf * E, Hy(-0.092) * E, 0.020 * lf * E), 0.0),
               ("tobillo", (sx * -0.032 * wf * E, Hy(-0.092) * E, 0.020 * lf * E), 0.0)]
        for sgn in (1.0, -1.0):
            pts.append(("antepie", (sx * sgn * 0.043 * wf * E, (Hy(-0.094) - ap[1]) * E,
                                    (0.115 * lf - ap[2]) * E), 0.0))
        for i in DEDOS_PIE:
            d = _DEDO_PIE[i]
            L = [v * ld * lf for v in d["L"]]
            b = d["b"] * gd * (0.6 + 0.4 * hf)
            pts.append(("dedo_" + i + "_2", (0.0, L[1] * 0.85 * E, 0.0), b * 0.80 * E))
            pts.append(("dedo_" + i + "_1", (0.0, 0.0, 0.0), b * E))
        self.puntos_suelo = pts

        anclas = {"pierna": ("tobillo", _O),
                  "tobillo": ("tobillo", (0.0, Hy(-0.070) * E, 0.095 * lf * E)),
                  "antepie": ("dedo_3_1", _O)}
        for i in DEDOS_PIE:
            d = _DEDO_PIE[i]
            L = [v * ld * lf for v in d["L"]]
            anclas["dedo_" + i + "_1"] = ("dedo_" + i + "_2", _O)
            anclas["dedo_" + i + "_2"] = ("dedo_" + i + "_2", (0.0, L[1] * E, 0.0))
        self.anclas = anclas

        self.alto = 1.3
