"""Datos del cuerpo: articulaciones, proporciones, límites y poses."""



# ------------------------------------------------------------------ esqueleto
ORDEN = [
    "pelvis", "cintura", "pecho", "cuello", "cabeza",
    "hombro_i", "codo_i", "muneca_i", "hombro_d", "codo_d", "muneca_d",
    "cadera_i", "rodilla_i", "tobillo_i", "cadera_d", "rodilla_d", "tobillo_d",
]


NOMBRES = {
    "pelvis": "Pelvis", "cintura": "Cintura", "pecho": "Pecho",
    "cuello": "Cuello", "cabeza": "Cabeza",
    "hombro_i": "Hombro izq.", "codo_i": "Codo izq.", "muneca_i": "Muñeca izq.",
    "hombro_d": "Hombro der.", "codo_d": "Codo der.", "muneca_d": "Muñeca der.",
    "cadera_i": "Cadera izq.", "rodilla_i": "Rodilla izq.", "tobillo_i": "Tobillo izq.",
    "cadera_d": "Cadera der.", "rodilla_d": "Rodilla der.", "tobillo_d": "Tobillo der.",
}


PROP_BASE = {"cabeza": 1.0, "torso": 1.0, "brazos": 1.0, "piernas": 1.0, "grosor": 1.0,
             "busto": 0.0, "chibi": 0.0, "hombros": 1.0, "grosorp": 1.0,
             "cabancho": 1.0, "orejas": 0.0,
             "cintura": 1.0, "caderas": 1.0, "grosorb": 1.0, "manos": 1.0,
             "pies": 1.0, "cuello": 1.0,
             "varon": 0.0, "bruto": 0.0, "musculo": 0.0, "gluteos": 0.0,
             "glutancho": 1.0, "glutfondo": 1.0, "glutalto": 1.0}


# cabeza/torso/brazos/piernas/grosor: multiplicadores globales.
# busto: 0 (plano) a ~1.2 · chibi: 0 (realista) a 1 (chibi) · hombros: ancho de hombros
# grosorp: grosor de piernas · cabancho: ancho de cabeza · orejas: tamaño (0 = sin orejas)
# cintura/caderas: ancho de esas zonas · grosorb: grosor de brazos · manos/pies: tamaño
# gluteos: volumen general de los glúteos (0 = sin glúteos extra) · glutancho / glutfondo /
# glutalto: los estiran de lado a lado, hacia atrás y en vertical (1.0 = tal cual).
# cuello: largo y grosor del cuello. Todos son multiplicadores (1.0 = normal).
PROPORCIONES = {
    # ~6,5 cabezas, hombros estrechos, cintura marcada, piernas largas y finas (ref. anime)
    "Joven femenina": dict(cabeza=1.09, torso=1.05, brazos=0.98, piernas=0.95, grosor=1.00,
                           busto=1.36, chibi=0.0, hombros=0.80, grosorp=0.82,
                           cabancho=1.00, orejas=1.0),
    # ~6,5 cabezas, joven masculino esbelto: sin busto, hombros más anchos que la cadera,
    # cintura recta, piernas finas y manos algo grandes (ref. maniquí anime masculino)
    "Joven masculino": dict(cabeza=1.09, torso=1.05, brazos=1.00, piernas=1.02, grosor=0.97,
                            busto=0.0, chibi=0.0, hombros=1.00, grosorp=0.92,
                            cabancho=0.93, orejas=0.6, cintura=1.0, caderas=0.95,
                            grosorb=0.97, manos=1.10, pies=1.0,
                            varon=1.0, musculo=0.20),
    # ~4 cabezas, cabeza grande y redondeada, cuerpo esbelto, piernas largas, brazos cortos
    # con manos grandes y pies pequeños (ref. chibi 2)
    "Chibi 2": dict(cabeza=1.65, torso=0.95, brazos=0.80, piernas=0.92, grosor=1.00,
                    busto=0.0, chibi=0.40, hombros=1.08, grosorp=1.12,
                    cabancho=0.92, orejas=1.0, cintura=0.95, caderas=1.05,
                    grosorb=1.00, manos=1.30, pies=0.90),
    # ~6,5 cabezas, bruto musculoso: cabeza pequeña, cuello y trapecios enormes, hombros y
    # brazos gigantes, cintura relativamente estrecha, piernas cortas y gruesas, manos y
    # pies enormes (ref. «Macho bajito»)
    "Macho bajito": dict(cabeza=0.86, torso=1.12, brazos=0.80, piernas=0.70, grosor=1.14,
                         busto=0.4, chibi=0.25, hombros=1.45, grosorp=1.05,
                         cabancho=0.95, orejas=0.5, cintura=1.0, caderas=0.95,
                         grosorb=1.45, manos=1.60, pies=1.50, cuello=1.50,
                         bruto=1.0, musculo=1.20),
    # ~6 cabezas, figura curvilínea («thicc»): busto grande, cintura marcada, caderas muy
    # anchas, muslos gruesos que se tocan, piernas algo cortas, hombros estrechos y
    # brazos suaves (ref. cosplay + maniquí curvy)
    "Curvilínea": dict(cabeza=1.05, torso=0.98, brazos=0.94, piernas=0.84, grosor=1.06,
                       busto=1.50, chibi=0.0, hombros=0.84, grosorp=1.34,
                       cabancho=0.98, orejas=0.8, cintura=0.82, caderas=1.24,
                       grosorb=1.12, manos=0.95, pies=0.92, cuello=0.95, gluteos=1.0),
    # ~5,9 cabezas, cabeza ovalada sin orejas, curvas suaves de maniquí (ref. maniquí)
    "Adulto femenino": dict(cabeza=1.17, torso=0.94, brazos=0.97, piernas=0.95, grosor=1.00,
                            busto=0.65, chibi=0.0, hombros=1.00, grosorp=1.00,
                            cabancho=0.76, orejas=0.0),
    # ~2,6 cabezas, cabezota cuadrada, barriguita, brazos y piernas cortos (ref. chibi)
    "Chibi femenina": dict(cabeza=2, torso=0.65, brazos=0.56, piernas=0.44, grosor=0.92,
                           busto=0.0, chibi=1.0, hombros=1.00, grosorp=1.00,
                           cabancho=1.00, orejas=1.0),
}


_LIBRE = ((-180, 180), (-180, 180), (-180, 180))


LIMITES = {
    "pelvis": _LIBRE,
    "cintura": ((-40, 60), (-45, 45), (-30, 30)),
    "pecho": ((-35, 45), (-45, 45), (-25, 25)),
    "cuello": ((-45, 50), (-70, 70), (-35, 35)),
    "cabeza": ((-50, 45), (-80, 80), (-40, 40)),
    "hombro": ((-180, 80), (-90, 90), (-30, 180)),
    "codo": ((-150, 0), (-90, 90), (-5, 5)),
    "muneca": ((-70, 70), (-80, 80), (-40, 40)),
    "cadera": ((-130, 40), (-60, 60), (-30, 80)),
    "rodilla": ((0, 150), (-10, 10), (-5, 5)),
    "tobillo": ((-35, 50), (-30, 30), (-25, 25)),
}


def limites(nombre):
    base = nombre.split("_")[0] if "_" in nombre else nombre
    lim = LIMITES.get(base, _LIBRE)
    if nombre.endswith("_d"):
        lim = (lim[0],
               (-lim[1][1], -lim[1][0]),
               (-lim[2][1], -lim[2][0]))
    return lim


def pareja(nombre):
    if nombre.endswith("_i"):
        return nombre[:-2] + "_d"
    if nombre.endswith("_d"):
        return nombre[:-2] + "_i"
    return nombre


# ------------------------------------------------------------------ poses
def _sim(d, base, rx=0.0, ry=0.0, rz=0.0):
    d[base + "_i"] = (rx, ry, rz)
    d[base + "_d"] = (rx, -ry, -rz)


def _pose_reposo():
    a = {}
    _sim(a, "hombro", 0, 0, 8)
    _sim(a, "codo", -10, 0, 0)
    _sim(a, "cadera", 0, 0, -3)
    return {"ang": a, "raiz_y": 0.0}


def _pose_a():
    a = {}
    _sim(a, "hombro", 0, 0, 40)
    _sim(a, "codo", -10, 0, 0)
    return {"ang": a, "raiz_y": 0.0}


def _pose_t():
    a = {}
    _sim(a, "hombro", 0, 0, 90)
    return {"ang": a, "raiz_y": 0.0}


def _pose_brazos_arriba():
    a = {}
    _sim(a, "hombro", 0, 0, 165)
    _sim(a, "codo", -5, 0, 0)
    return {"ang": a, "raiz_y": 0.0}


def _pose_caminar():
    a = {
        "cadera_i": (-22, 0, 3), "rodilla_i": (6, 0, 0), "tobillo_i": (-10, 0, 0),
        "cadera_d": (18, 0, -3), "rodilla_d": (28, 0, 0), "tobillo_d": (15, 0, 0),
        "hombro_i": (22, 0, 5), "codo_i": (-12, 0, 0),
        "hombro_d": (-25, 0, -5), "codo_d": (-25, 0, 0),
        "cintura": (3, 0, 0),
    }
    return {"ang": a, "raiz_y": -0.01}


def _pose_correr():
    a = {
        "cadera_i": (-75, 0, 4), "rodilla_i": (95, 0, 0), "tobillo_i": (10, 0, 0),
        "cadera_d": (35, 0, -4), "rodilla_d": (80, 0, 0), "tobillo_d": (25, 0, 0),
        "hombro_i": (40, 0, 8), "codo_i": (-90, 0, 0),
        "hombro_d": (-50, 0, -8), "codo_d": (-95, 0, 0),
        "cintura": (10, 0, 0), "pecho": (6, 0, 0),
    }
    return {"ang": a, "raiz_y": 0.0}


def _pose_sentado():
    a = {}
    _sim(a, "cadera", -90, 0, 4)
    _sim(a, "rodilla", 90, 0, 0)
    _sim(a, "hombro", -30, 0, 5)
    _sim(a, "codo", -50, 0, 0)
    return {"ang": a, "raiz_y": -0.42}


POSES = {
    "Reposo": _pose_reposo,
    "Pose A": _pose_a,
    "Pose T": _pose_t,
    "Caminando": _pose_caminar,
    "Corriendo": _pose_correr,
    "Sentado": _pose_sentado,
    "Brazos arriba": _pose_brazos_arriba,
}


# Poses dinámicas de referencia: ángulos (rx, ry, rz) por articulación y altura de la
# cadera (para que los pies toquen el suelo; en los saltos va por encima).
# Lo que no aparece vale (0, 0, 0). Se ven bien con los límites de articulación activos.
_DINAMICAS = {
    "Contrapposto": ({
        "pelvis": (0, 0, 7),
        "cintura": (0, 0, -4),
        "pecho": (0, 0, -4),
        "cuello": (0, 0, 4),
        "hombro_i": (0, 0, 10),
        "codo_i": (-12, 0, 0),
        "hombro_d": (0, 0, -10),
        "codo_d": (-12, 0, 0),
        "cadera_i": (-14, 0, 5),
        "rodilla_i": (28, 0, 0),
        "tobillo_i": (-14, 0, 0),
        "cadera_d": (0, 0, -10),
    }, 0.011),
    "Mano en la cadera": ({
        "pelvis": (0, 0, 7),
        "cintura": (0, 0, -4),
        "pecho": (0, 0, -4),
        "cuello": (0, 0, 4),
        "hombro_i": (0, -90, 35),
        "codo_i": (-70, 0, 0),
        "hombro_d": (0, 0, -10),
        "codo_d": (-12, 0, 0),
        "cadera_i": (-14, 0, 5),
        "rodilla_i": (28, 0, 0),
        "tobillo_i": (-14, 0, 0),
        "cadera_d": (0, 0, -10),
    }, 0.011),
    "Brazos tras la cabeza": ({
        "cabeza": (-5, 0, 0),
        "hombro_i": (-20, 90, 130),
        "codo_i": (-140, 0, 0),
        "hombro_d": (-20, -90, -130),
        "codo_d": (-140, 0, 0),
        "cadera_i": (-4, 0, 4),
        "rodilla_i": (8, 0, 0),
        "cadera_d": (0, 0, -6),
    }, 0.009),
    "Saludando": ({
        "pelvis": (0, 0, 3),
        "cintura": (0, 0, -2),
        "cabeza": (0, 0, -6),
        "hombro_i": (0, 0, 10),
        "codo_i": (-12, 0, 0),
        "hombro_d": (0, -90, -80),
        "codo_d": (-100, 0, 0),
        "muneca_d": (0, 0, 15),
        "cadera_i": (0, 0, 2),
        "cadera_d": (0, 0, -3),
    }, 0.006),
    "Mirando atrás": ({
        "cintura": (0, 25, 0),
        "pecho": (0, 20, 0),
        "cuello": (0, 30, 0),
        "cabeza": (0, 25, 0),
        "hombro_i": (22, 0, 5),
        "codo_i": (-12, 0, 0),
        "hombro_d": (-25, 0, -5),
        "codo_d": (-25, 0, 0),
        "cadera_i": (-22, 0, 3),
        "rodilla_i": (6, 0, 0),
        "tobillo_i": (-10, 0, 0),
        "cadera_d": (18, 0, -3),
        "rodilla_d": (28, 0, 0),
        "tobillo_d": (15, 0, 0),
    }, -0.048),
    "Brazos cruzados": ({
        "cabeza": (4, 0, 0),
        "hombro_i": (-35, -90, 30),
        "codo_i": (-105, 0, 0),
        "hombro_d": (-35, 90, -30),
        "codo_d": (-105, 0, 0),
        "cadera_i": (-3, 0, 3),
        "cadera_d": (0, 0, -3),
    }, 0.0),
    "Manos al frente": ({
        "cabeza": (8, 0, 0),
        "hombro_i": (-20, -90, 0),
        "codo_i": (-90, 0, 0),
        "hombro_d": (-20, 90, 0),
        "codo_d": (-90, 0, 0),
        "cadera_i": (-3, 0, 3),
        "cadera_d": (0, 0, -3),
    }, 0.0),
    "Agachada": ({
        "cintura": (18, 0, 0),
        "pecho": (8, 0, 0),
        "cabeza": (-18, 0, 0),
        "hombro_i": (-50, 0, 5),
        "codo_i": (-40, 0, 0),
        "hombro_d": (-50, 0, -5),
        "codo_d": (-40, 0, 0),
        "cadera_i": (-115, 0, 12),
        "rodilla_i": (135, 0, 0),
        "tobillo_i": (-20, 0, 0),
        "cadera_d": (-115, 0, -12),
        "rodilla_d": (135, 0, 0),
        "tobillo_d": (-20, 0, 0),
    }, -0.627),
    "Arrodillada": ({
        "cintura": (6, 0, 0),
        "cabeza": (-6, 0, 0),
        "hombro_i": (-55, 0, 8),
        "codo_i": (-25, 0, 0),
        "hombro_d": (0, 0, -10),
        "codo_d": (-15, 0, 0),
        "cadera_i": (-90, 0, 4),
        "rodilla_i": (90, 0, 0),
        "cadera_d": (5, 0, -4),
        "rodilla_d": (100, 0, 0),
        "tobillo_d": (45, 0, 0),
    }, -0.42),
    "Zancada": ({
        "cintura": (8, 0, 0),
        "pecho": (4, 0, 0),
        "cabeza": (-8, 0, 0),
        "hombro_i": (35, 0, 15),
        "codo_i": (-60, 0, 0),
        "hombro_d": (-45, 0, -15),
        "codo_d": (-60, 0, 0),
        "cadera_i": (-75, 0, 5),
        "rodilla_i": (95, 0, 0),
        "tobillo_i": (-20, 0, 0),
        "cadera_d": (30, 0, -5),
        "rodilla_d": (50, 0, 0),
        "tobillo_d": (50, 0, 0),
    }, -0.336),
    "Patada alta": ({
        "cintura": (-18, 0, 0),
        "pecho": (-10, 0, 0),
        "cabeza": (10, 0, 0),
        "hombro_i": (0, 0, 70),
        "codo_i": (-15, 0, 0),
        "hombro_d": (10, 0, -140),
        "codo_d": (-10, 0, 0),
        "cadera_i": (-118, 0, 8),
        "rodilla_i": (8, 0, 0),
        "tobillo_i": (30, 0, 0),
        "cadera_d": (12, 0, -4),
        "rodilla_d": (15, 0, 0),
    }, 0.012),
    "Salto": ({
        "cintura": (-5, 0, 0),
        "cabeza": (-8, 0, 0),
        "hombro_i": (-10, 0, 150),
        "codo_i": (-15, 0, 0),
        "hombro_d": (-10, 0, -150),
        "codo_d": (-15, 0, 0),
        "cadera_i": (-35, 0, 8),
        "rodilla_i": (85, 0, 0),
        "tobillo_i": (40, 0, 0),
        "cadera_d": (-35, 0, -8),
        "rodilla_d": (85, 0, 0),
        "tobillo_d": (40, 0, 0),
    }, 0.19),
    "Salto en estrella": ({
        "cabeza": (-6, 0, 0),
        "hombro_i": (0, 0, 135),
        "codo_i": (-5, 0, 0),
        "hombro_d": (0, 0, -135),
        "codo_d": (-5, 0, 0),
        "cadera_i": (-10, 0, 40),
        "rodilla_i": (10, 0, 0),
        "tobillo_i": (10, 0, 0),
        "cadera_d": (-10, 0, -40),
        "rodilla_d": (10, 0, 0),
        "tobillo_d": (10, 0, 0),
    }, 0.101),
    "Puñetazo": ({
        "pelvis": (0, -25, 0),
        "cintura": (6, -20, 0),
        "pecho": (4, -10, 0),
        "cabeza": (0, 25, 0),
        "hombro_i": (-88, 0, 5),
        "codo_i": (-3, 0, 0),
        "hombro_d": (-20, -90, -40),
        "codo_d": (-120, 0, 0),
        "cadera_i": (-45, 0, 4),
        "rodilla_i": (50, 0, 0),
        "tobillo_i": (-5, 0, 0),
        "cadera_d": (25, 0, -4),
        "rodilla_d": (25, 0, 0),
        "tobillo_d": (35, 0, 0),
    }, -0.109),
    "Estirándose": ({
        "pelvis": (0, 0, 4),
        "cintura": (0, 0, -20),
        "pecho": (0, 0, -15),
        "cabeza": (0, 0, 8),
        "hombro_i": (0, 0, 170),
        "codo_i": (-5, 0, 0),
        "hombro_d": (0, 0, -170),
        "codo_d": (-5, 0, 0),
        "cadera_i": (0, 0, 8),
        "cadera_d": (0, 0, -10),
    }, 0.003),
}


def _fabrica_pose(nombre):
    def crear():
        ang, raiz = _DINAMICAS[nombre]
        return {"ang": {k: list(v) for k, v in ang.items()}, "raiz_y": raiz}
    return crear


for _n in _DINAMICAS:
    POSES[_n] = _fabrica_pose(_n)