"""Geometría del cuerpo completo."""
import math
from .base import FiguraBase, hacer_loft
from .datos_cuerpo import ORDEN, PROPORCIONES, PROP_BASE, _pose_reposo


# ------------------------------------------------------------------ perfiles
# Cada tabla describe la silueta como una pila de secciones elípticas.
# "A" = adulto/joven (anatomía realista estilizada), "C" = chibi. La figura mezcla
# ambas con la proporción `chibi` (0..1), así los tres modelos comparten código.

def _mez(a, b, k):
    return a + (b - a) * k


def _suave(w):
    w = max(0.0, min(1.0, w))
    return w * w * (3.0 - 2.0 * w)


def _factor_zona(u, cad, cin):
    """Multiplicador de ancho del tronco a la altura u: caderas (u <= 0.04, se funde
    hasta la cintura) y cintura (campana centrada en u = 0.16). Transiciones suaves."""
    wc = _suave((0.17 - u) / 0.15)
    wn = _suave(1.0 - abs(u - 0.16) / 0.11)
    return (1.0 + (cad - 1.0) * wc) * (1.0 + (cin - 1.0) * wn)


def _prof(fz):
    """Las caderas y la cintura cambian sobre todo el ANCHO del tronco; el fondo
    (de delante a atrás) solo un poco, para que no salga una cuña hacia atrás."""
    return 1.0 + (fz - 1.0) * 0.30


def _densa(tabla):
    """Inserta una fila interpolada (Catmull-Rom) entre cada par de filas: la silueta
    del tronco sale curva y no poligonal. Las filas originales se conservan."""
    n = len(tabla)
    out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = tabla[max(i - 1, 0)], tabla[i], tabla[i + 1], tabla[min(i + 2, n - 1)]
        out.append(tuple(p1))
        out.append(tuple((-a + 9 * b + 9 * c - d) / 16.0 for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(tabla[-1]))
    return out


def _mezt(ta, tc, k):
    return [tuple(_mez(x, y, k) for x, y in zip(fa, fc)) for fa, fc in zip(ta, tc)]


# Tronco: (u = altura sobre la pelvis / torso, semieje x, semieje z, desplazamiento z)
_TORSO_A = [
    (-0.130, 0.060, 0.060, 0.000),
    (-0.095, 0.125, 0.088, -0.012),
    (-0.045, 0.163, 0.105, -0.016),   # caderas / glúteos: lo más ancho
    (0.040, 0.158, 0.100, -0.008),
    (0.080, 0.138, 0.092, 0.000),
    (0.160, 0.106, 0.078, 0.004),     # cintura
    (0.250, 0.116, 0.088, 0.006),
    (0.320, 0.126, 0.094, 0.008),     # pecho
    (0.385, 0.134, 0.088, 0.002),
    (0.425, 0.138, 0.070, -0.002),    # hombros
    (0.455, 0.095, 0.058, -0.004),
    (0.475, 0.040, 0.040, -0.004),    # base del cuello (trapecio)
]


_TORSO_C = [
    (-0.130, 0.060, 0.060, 0.000),
    (-0.095, 0.108, 0.090, 0.000),
    (-0.045, 0.130, 0.108, 0.000),
    (0.040, 0.140, 0.114, 0.004),
    (0.080, 0.141, 0.116, 0.006),
    (0.160, 0.140, 0.116, 0.008),     # barriguita redonda
    (0.250, 0.132, 0.108, 0.008),
    (0.320, 0.122, 0.094, 0.004),
    (0.385, 0.108, 0.082, 0.000),
    (0.425, 0.098, 0.070, -0.002),
    (0.455, 0.062, 0.052, -0.004),
    (0.475, 0.036, 0.036, -0.004),
]


# Cabeza: (f = altura relativa 0 barbilla … 1 coronilla, semieje x, desplazamiento z)
_CAB_A = [
    (0.00, 0.022, 0.060), (0.03, 0.040, 0.056), (0.08, 0.062, 0.045),
    (0.16, 0.080, 0.030), (0.26, 0.092, 0.018), (0.38, 0.099, 0.008),
    (0.52, 0.102, 0.002), (0.66, 0.101, -0.002), (0.80, 0.091, -0.004),
    (0.90, 0.072, -0.004), (0.96, 0.045, -0.003), (1.00, 0.012, -0.002),
]


_CAB_C = [
    (0.00, 0.040, 0.040), (0.04, 0.070, 0.036), (0.10, 0.088, 0.030),
    (0.20, 0.096, 0.018), (0.35, 0.100, 0.008), (0.55, 0.102, 0.002),
    (0.75, 0.100, -0.002), (0.88, 0.088, -0.004), (0.93, 0.075, -0.004),
    (0.96, 0.058, -0.003), (0.98, 0.040, -0.003), (1.00, 0.015, -0.002),
]


# Brazo (y/longitud, radio)
_BRAZO_A = [(0.015, 0.040), (0.0, 0.041), (-0.06, 0.040), (-0.13, 0.036), (-0.20, 0.032), (-0.27, 0.028)]


_BRAZO_C = [(0.015, 0.031), (0.0, 0.031), (-0.06, 0.030), (-0.13, 0.028), (-0.20, 0.026), (-0.27, 0.024)]


_ANTEB_A = [(0.0, 0.028), (-0.05, 0.0295), (-0.10, 0.0275), (-0.17, 0.0225), (-0.24, 0.0185)]


_ANTEB_C = [(0.0, 0.024), (-0.05, 0.0245), (-0.10, 0.0235), (-0.17, 0.021), (-0.24, 0.018)]


# Mano (y/longitud, semieje x fino, semieje z ancho): palma hacia el cuerpo
_MANO_A = [(0.0, 0.0095, 0.0185), (-0.03, 0.0115, 0.026), (-0.07, 0.0115, 0.0275),
           (-0.105, 0.010, 0.0255), (-0.135, 0.0085, 0.020), (-0.155, 0.006, 0.011),
           (-0.165, 0.003, 0.005)]


_MANO_C = [(0.0, 0.012, 0.016), (-0.03, 0.014, 0.022), (-0.07, 0.014, 0.024),
           (-0.105, 0.0125, 0.022), (-0.135, 0.010, 0.017), (-0.155, 0.007, 0.010),
           (-0.165, 0.003, 0.005)]


# Pierna (y/longitud, semieje x, semieje z, desplazamiento z)
_MUSLO_A = [(0.04, 0.078, 0.086, 0.0), (0.0, 0.080, 0.088, 0.002), (-0.06, 0.080, 0.086, 0.004),
            (-0.14, 0.073, 0.078, 0.006), (-0.24, 0.060, 0.064, 0.004),
            (-0.33, 0.049, 0.052, 0.002), (-0.42, 0.041, 0.043, 0.0)]


_MUSLO_C = [(0.04, 0.050, 0.050, 0.0), (0.0, 0.049, 0.049, 0.0), (-0.06, 0.048, 0.048, 0.0),
            (-0.14, 0.046, 0.046, 0.0), (-0.24, 0.043, 0.043, 0.0),
            (-0.33, 0.040, 0.041, 0.0), (-0.42, 0.037, 0.038, 0.0)]


_PANT_A = [(0.0, 0.042, 0.045, 0.0), (-0.06, 0.043, 0.047, -0.004), (-0.14, 0.040, 0.047, -0.009),
           (-0.24, 0.032, 0.037, -0.006), (-0.34, 0.025, 0.028, -0.002), (-0.40, 0.021, 0.023, 0.0)]


_PANT_C = [(0.0, 0.037, 0.038, 0.0), (-0.06, 0.037, 0.038, 0.0), (-0.14, 0.036, 0.037, 0.0),
           (-0.24, 0.033, 0.034, 0.0), (-0.34, 0.030, 0.031, 0.0), (-0.40, 0.028, 0.029, 0.0)]


# Pie (z desde el tobillo, semiancho, altura de la cara superior); la planta va a -0.105
_PIE_A = [(-0.055, 0.013, -0.088), (-0.040, 0.023, -0.058), (-0.015, 0.028, -0.040),
          (0.020, 0.029, -0.056), (0.060, 0.030, -0.066), (0.100, 0.036, -0.078),
          (0.130, 0.036, -0.088), (0.155, 0.027, -0.094), (0.168, 0.013, -0.099)]


_PIE_C = [(-0.045, 0.015, -0.085), (-0.032, 0.026, -0.062), (-0.010, 0.031, -0.046),
          (0.020, 0.032, -0.060), (0.055, 0.034, -0.070), (0.090, 0.038, -0.080),
          (0.115, 0.038, -0.088), (0.135, 0.030, -0.094), (0.147, 0.015, -0.099)]


# ------------------------------------------------------------------ figura
class Figura(FiguraBase):
    """Maniquí de cuerpo completo: esqueleto + piezas (lofts, elipsoides y cápsulas)."""

    def __init__(self):
        self.prop = dict(PROP_BASE)
        self.prop.update(PROPORCIONES["Joven femenina"])
        self.ang = {n: [0.0, 0.0, 0.0] for n in ORDEN}
        self.raiz_y = 0.0
        self.simetria = False    # si es True, un lado copia (en espejo) al otro
        self.esq = {}
        self.partes = []
        self.guias = []
        self.anclas = {}
        self.alto = 1.7
        self._construir()
        self.aplicar_pose(_pose_reposo())

    def _construir(self):
        p = self.prop
        t, c, b, l, g = p["torso"], p["cabeza"], p["brazos"], p["piernas"], p["grosor"]
        b = max(b, 1e-3)                 # se usa como divisor más abajo
        bs = max(0.0, p.get("busto", 0.0))
        k = min(1.0, max(0.0, p.get("chibi", 0.0)))
        hs = p.get("hombros", 1.0)       # ancho de hombros relativo
        gp = p.get("grosorp", 1.0)       # grosor de las piernas relativo
        cw = p.get("cabancho", 1.0)      # ancho de la cabeza relativo
        ore = p.get("orejas", 0.0)
        cin = p.get("cintura", 1.0)      # ancho de cintura
        cad = p.get("caderas", 1.0)      # ancho de caderas
        gb = p.get("grosorb", 1.0)       # grosor de brazos
        mn = p.get("manos", 1.0)         # tamaño de manos
        pf = p.get("pies", 1.0)          # tamaño de pies
        cu = p.get("cuello", 1.0)        # largo (y algo de grosor) del cuello
        gl = max(0.0, p.get("gluteos", 0.0))   # volumen de los glúteos
        g_a = max(0.3, p.get("glutancho", 1.0))   # glúteos: ancho (de lado a lado)
        g_f = max(0.3, p.get("glutfondo", 1.0))   # glúteos: fondo (hacia atrás)
        g_h = max(0.3, p.get("glutalto", 1.0))    # glúteos: alto
        # Con cabezas grandes el cuello se acorta (la barbilla casi apoya en los hombros)
        n_cab = 0.07 / max(1.0, c) * cu
        hx = _mez(0.150, 0.105, k) * g * hs

        esq = {
            "pelvis": (None, (0.0, 0.95 * l, 0.0)),
            "cintura": ("pelvis", (0.0, 0.08 * t, 0.0)),
            "pecho": ("cintura", (0.0, 0.17 * t, 0.0)),
            "cuello": ("pecho", (0.0, 0.21 * t, 0.0)),
            "cabeza": ("cuello", (0.0, n_cab, 0.0)),
        }
        for s, suf in ((1, "i"), (-1, "d")):
            esq["hombro_" + suf] = ("pecho", (s * hx, 0.18 * t, 0.0))
            esq["codo_" + suf] = ("hombro_" + suf, (0.0, -0.27 * b, 0.0))
            esq["muneca_" + suf] = ("codo_" + suf, (0.0, -0.24 * b, 0.0))
            esq["cadera_" + suf] = ("pelvis", (s * 0.088 * g * (1.0 + (cad - 1.0) * 0.8), -0.025 * l, 0.0))
            esq["rodilla_" + suf] = ("cadera_" + suf, (0.0, -0.42 * l, 0.0))
            esq["tobillo_" + suf] = ("rodilla_" + suf, (0.0, -0.40 * l, 0.0))
        self.esq = esq

        O = (0.0, 0.0, 0.0)
        partes, guias = [], []
        loft = hacer_loft(partes, guias)

        # --- Tronco: tres lofts (pelvis / cintura / pecho) que comparten secciones en
        #     las uniones, así la silueta es continua incluso al doblar la cintura.
        torso = _densa(_mezt(_TORSO_A, _TORSO_C, k))
        fp, fc, fe = [], [], []
        for (u, ax, az, cz) in torso:
            fh = 1.0 + (hs - 1.0) * max(0.0, min(1.0, (u - 0.25) / 0.17))
            fz = _factor_zona(u, cad, cin)
            ax_, az_ = ax * g * fh * fz, az * g * _prof(fz)   # caderas/cintura casi no cambian el fondo
            if gl > 0.02:
                # espalda baja → glúteo en una sola curva: más fondo por detrás
                eb = 0.030 * gl * g_f * g * _suave(1.0 - abs(u + 0.01) / 0.17)
                az_ += eb * 0.5
                cz = cz - eb * 0.5
            if bs > 0.05:
                az_ *= 1.0 + 0.10 * min(bs, 1.6) * _suave(1.0 - abs(u - 0.32) / 0.11)
            if u <= 0.08 + 1e-9:
                fp.append((u, (u * (l if u < 0 else t), 0.0, cz, ax_, az_)))
            if 0.08 - 1e-9 <= u <= 0.25 + 1e-9:
                fc.append((u, ((u - 0.08) * t, 0.0, cz, ax_, az_)))
            if u >= 0.25 - 1e-9:
                fe.append((u, ((u - 0.25) * t, 0.0, cz, ax_, az_)))

        def idx(lista, u):
            return [i for i, (uu, _s) in enumerate(lista) if abs(uu - u) < 1e-6]

        loft("pelvis", [s for _u, s in fp], anillos=idx(fp, -0.045), nob0=1)
        loft("cintura", [s for _u, s in fc], anillos=idx(fc, 0.16))
        loft("pecho", [s for _u, s in fe], anillos=idx(fe, 0.32))
        # Rótulas de unión (sin borde) para no abrir huecos al doblar
        for jn, u in (("cintura", 0.08), ("pecho", 0.25)):
            fila = [r for r in torso if abs(r[0] - u) < 1e-6][0]
            fz = _factor_zona(u, cad, cin)
            partes.append(("e", jn, jn, O, (fila[1] * g * 0.97 * fz, 0.04 * t + 0.01,
                                            fila[2] * g * 0.97 * _prof(fz)), "atras"))

        # Cuello
        cq = math.sqrt(cu)
        na_, nb_ = _mez(0.040, 0.030, k) * g * cq, _mez(0.037, 0.028, k) * g * cq
        loft("cuello", [(-0.025 * t, 0.0, 0.0, na_ * 1.9, nb_ * 1.5),
                        (0.0, 0.0, 0.0, na_ * 1.30, nb_ * 1.15),
                        (0.35 * n_cab, 0.0, 0.0, na_ * 0.88, nb_ * 0.88),
                        (n_cab + 0.012, 0.0, 0.0, na_ * 0.82, nb_ * 0.82)], nob0=1)

        # Cabeza (sin rostro): cráneo ovalado/cuadrado + mentón
        cab = _mezt(_CAB_A, _CAB_C, k)
        sec_cab = [(f * 0.243 * c, 0.0, cz * c, ax * c * cw, ax * 1.05 * c) for (f, ax, cz) in cab]
        loft("cabeza", sec_cab, anillos=[6 if k < 0.5 else 5])
        if ore > 0.01:
            for s in (1.0, -1.0):
                partes.append(("e", "cabeza", "cabeza",
                               (s * 0.099 * c * cw, 0.114 * c, -0.004 * c),
                               (0.011 * c * ore * (1 + 0.5 * k), 0.028 * c * ore * (1 + 0.4 * k),
                                0.017 * c * ore * (1 + 0.4 * k))))

        # Busto: un loft por lado con perfil de casquete redondo (como una esfera caída):
        # arriba se funde con el pecho y abajo marca el contorno.
        if bs > 0.05:
            sc = min(1.45, 0.55 + 0.47 * bs)
            ry = 0.060 * sc ** 0.6
            filas = []
            for q in range(11):
                tq = -1.0 + 0.2 * q
                r = max(0.14, math.sqrt(max(0.0, 1.0 - tq * tq)))
                if tq < 0:
                    r *= 1.0 + 0.18 * tq        # parte alta más suave
                filas.append((0.060 - ry * tq, 0.090 + 0.004 * tq, 0.047 * sc * r, 0.056 * sc * r))
            for s_ in (1.0, -1.0):
                loft("pecho", [(y * t, s_ * 0.062 * g, zc * g, a_ * g, b_ * g)
                               for y, zc, a_, b_ in filas], nob0=1, guia=False)

        # Glúteos: un loft por lado anclado a la pelvis, de la cadera al pliegue bajo la
        # nalga; arriba queda a ras de la pelvis y abajo se funde con el muslo.
        if gl > 0.02:
            chd = 1.0 + (cad - 1.0) * 0.8
            kz = (0.55 + 0.45 * gl) * g_f
            # perfil redondo (casquete elíptico): lóbulos grandes que bajan hasta el muslo,
            # donde su borde inferior marca el pliegue
            filas = []
            for q in range(11):
                tq = -1.0 + 0.2 * q
                r = max(0.14, math.sqrt(max(0.0, 1.0 - tq * tq)))
                filas.append((-0.060 - 0.130 * g_h * tq, 0.094 * g_a, 0.092, 0.094 * g_a * r, 0.104 * r))
            for s_ in (1.0, -1.0):
                loft("pelvis", [(y * l, s_ * ox * g * chd, -zc * g * kz,
                                 ax * g * chd, bz * g * kz) for y, ox, zc, ax, bz in filas],
                     nob0=1, guia=False)

        # --- Extremidades
        brazo = _mezt(_BRAZO_A, _BRAZO_C, k)
        anteb = _mezt(_ANTEB_A, _ANTEB_C, k)
        mano = _mezt(_MANO_A, _MANO_C, k)
        muslo = _mezt(_MUSLO_A, _MUSLO_C, k)
        pant = _mezt(_PANT_A, _PANT_C, k)
        pie = _mezt(_PIE_A, _PIE_C, k)
        fl = l * (1.0 + 0.45 * k) * pf

        for suf in ("i", "d"):
            s = 1.0 if suf == "i" else -1.0
            h, co, mu = "hombro_" + suf, "codo_" + suf, "muneca_" + suf
            ca, ro, to = "cadera_" + suf, "rodilla_" + suf, "tobillo_" + suf

            # Brazo
            gg = g * gb
            r0 = brazo[1][1]
            tapa = [(r0 * gg * math.sin(ph) / b, r0 * math.cos(ph))
                    for ph in (math.radians(78), math.radians(58), math.radians(32))]
            loft(h, [(y * b, 0.0, 0.0, r * gg, r * gg * 0.95) for y, r in tapa + brazo])
            loft(co, [(y * b, 0.0, 0.0, r * gg, r * gg * 0.95) for y, r in anteb])
            loft(mu, [(y * b * mn, 0.0, 0.0, ax * g * mn, bz * g * mn) for y, ax, bz in mano])
            partes += [
                ("b", h, h, O, _mez(0.041, 0.033, k) * gg, "atras"),
                ("b", co, co, O, _mez(0.028, 0.024, k) * gg, "atras"),
                ("b", mu, mu, O, _mez(0.0165, 0.015, k) * g * mn, "atras"),
                # Pulgar
                ("c", mu, (mu, (-s * 0.012 * g * mn, -0.030 * b * mn, 0.014 * g * mn)), 0.0095 * g * mn,
                 (mu, (-s * 0.016 * g * mn, -0.072 * b * mn, 0.026 * g * mn)), 0.0070 * g * mn),
            ]
            guias.append((h, (0.0, -0.03 * b, 0.040 * gg), co, (0.0, 0.0, 0.028 * gg), h, (0.0, 0.0, 1.0)))
            guias.append((co, (0.0, -0.02 * b, 0.028 * gg), mu, (0.0, 0.0, 0.019 * g * mn), co, (0.0, 0.0, 1.0)))

            # Pierna
            if gl > 0.02:
                # parte alta del muslo algo más profunda por detrás: continúa el glúteo
                muslo = [(y, ax * (1.0 + 0.07 * gl * wm), az * (1.0 + 0.10 * gl * wm), cz - 0.010 * gl * wm)
                         for y, ax, az, cz in muslo
                         for wm in (max(0.0, 1.0 - ((y + 0.04) / 0.14) ** 2),)]
            loft(ca, [(y * l, 0.0, cz, ax * g * gp, az * g * gp) for y, ax, az, cz in muslo],
                 anillos=[3], nob0=2)
            loft(ro, [(y * l, 0.0, cz, ax * g * gp, az * g * gp) for y, ax, az, cz in pant])
            fondo = -0.105 * l
            loft(to, [(z * fl, 0.0, (top * l + fondo) / 2.0, a * g * pf, max(0.003, (top * l - fondo) / 2.0))
                      for z, a, top in pie], eje="z")
            partes += [
                ("b", ca, ca, O, _mez(0.078, 0.050, k) * g * gp, "atras"),
                ("b", ro, ro, O, _mez(0.042, 0.037, k) * g * gp, "atras"),
                ("b", to, to, O, _mez(0.022, 0.027, k) * g, "atras"),
            ]

        self.partes = partes
        self.guias = guias

        anclas = {
            "pelvis": ("cintura", O), "cintura": ("pecho", O),
            "pecho": ("cuello", O), "cuello": ("cabeza", O),
            "cabeza": ("cabeza", (0.0, 0.18 * c, 0.0)),
        }
        for suf in ("i", "d"):
            anclas["hombro_" + suf] = ("codo_" + suf, O)
            anclas["codo_" + suf] = ("muneca_" + suf, O)
            anclas["muneca_" + suf] = ("muneca_" + suf, (0.0, -0.15 * b, 0.0))
            anclas["cadera_" + suf] = ("rodilla_" + suf, O)
            anclas["rodilla_" + suf] = ("tobillo_" + suf, O)
            anclas["tobillo_" + suf] = ("tobillo_" + suf, (0.0, -0.04 * l, 0.15 * l))
        self.anclas = anclas

        self.alto = 0.95 * l + (0.08 + 0.17 + 0.21) * t + n_cab + 0.243 * c