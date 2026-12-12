"""FiguraBase: cinemática, simetría y guardado, común a todas las figuras."""
import math
from types import MappingProxyType
from ..nucleo.algebra import (
    ESPEJO_X,
    IDENT,
    euler_a_mat,
    mT,
    mat_a_euler,
    mmul,
    mvec,
    rotacion_minima,
)
from .datos_cuerpo import (
    NOMBRES,
    ORDEN,
    POSES,
    PROPORCIONES,
    PROP_BASE,
    _pose_reposo,
    limites,
    pareja,
)


# ------------------------------------------------------------------ base común
_ESPEJO_X = ESPEJO_X          # alias por compatibilidad


def _envuelve(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


def hacer_loft(partes, guias):
    """Devuelve la función `loft(j, secs, eje, anillos, nob0, nob1)` que añade una
    superficie lisa (pila de secciones (s, oa, ob, a, b) a lo largo del eje del
    hueso) y sus líneas guía (frontal + anillos)."""
    def loft(j, secs, eje="y", anillos=(), nob0=0, nob1=0, guia=True):
        partes.append(("l", j, j, eje, secs, nob0, nob1))
        if eje != "y" or not guia:
            return
        for i in range(len(secs) - 1):
            s0, a0, b0, ra0, rb0 = secs[i]
            s1, a1, b1, ra1, rb1 = secs[i + 1]
            guias.append((j, (a0, s0, b0 + rb0), j, (a1, s1, b1 + rb1), j, (0.0, 0.0, 1.0)))
        for i in anillos:
            s, oa, ob, ra, rb = secs[i]
            ra, rb = max(ra, 1e-6), max(rb, 1e-6)
            pts = []
            for m in range(-6, 7):
                x = ra * 0.98 * m / 6.0
                z = rb * math.sqrt(max(0.0, 1.0 - (x / ra) ** 2))
                pts.append(((oa + x, s, ob + z), (x / (ra * ra), z / (rb * rb))))
            for q in range(len(pts) - 1):
                (pa, na), (pb, nb) = pts[q], pts[q + 1]
                guias.append((j, pa, j, pb, j, (na[0] + nb[0], 0.0, na[1] + nb[1])))
    return loft


class FiguraBase:
    """Lo que comparten todos los modelos (cuerpo, mano, pie): esqueleto de
    articulaciones con ángulos (rx, ry, rz), cinemática directa, arrastre con el ratón,
    límites, poses y (de)serialización. Cada modelo define sus tablas (ORDEN,
    NOMBRES, POSES, PROPORCIONES...) y su método `_construir`."""
    ID = "cuerpo"
    ORDEN = ORDEN
    NOMBRES = NOMBRES
    PROP_BASE = PROP_BASE
    PROPORCIONES = PROPORCIONES
    POSES = POSES
    AJUSTES = ()                  # (clave, etiqueta, mín %, máx %, ayuda) · lo rellena cada modelo
    GRUPOS = ()                   # secciones del panel «Cuerpo»
    SEL_DEF = "hombro_i"          # articulación seleccionada al empezar
    ETIQ_TAB = "Cuerpo"
    ETIQ_ALTURA = "Altura cadera"
    TIENE_ALTURA = True
    USA_SIMETRIA = True
    TIENE_SUELO = True
    K_SUELO = 1.0                 # escala de la cuadrícula del suelo
    GRID_N = 4
    SOMBRA = (0.34, 0.34, 0.0)    # semiejes x, z y desplazamiento en z de la sombra
    ARO = (0.48, 0.48)
    VISTA_DEF = (18.0, 6.0)
    VISTAS = [("Frente", 0, 0), ("Lado", 90, 0), ("Espalda", 180, 0),
              ("Arriba", 0, 89), ("3/4", 30, 10)]
    GIRO_LIBRE = ("tobillo",)     # articulaciones cuyo giro (Y) también sigue al ratón
    DIR_MEJORADA = False          # arrastre por dirección del hueso (permite > 90° de flexión)
    lado = 1                      # 1 = izquierda, -1 = derecha (solo mano y pie)
    rot0 = MappingProxyType({})   # rotación de reposo por articulación (solo lectura; cada
                                  # modelo que la use asigna su propio dict en __init__)

    # --- ganchos que cada modelo puede cambiar
    def limites(self, nombre):
        return limites(nombre)

    def pareja(self, nombre):
        return pareja(nombre)

    def pose_reposo(self):
        return _pose_reposo()

    def k_raiz(self):
        return self.prop["piernas"]

    def centro(self):
        return (0.0, self.alto * 0.5, 0.0)

    def _extra_a_dict(self, d):
        pass

    def _extra_desde_dict(self, d):
        pass

    # --- rotaciones locales (con rotación de reposo y modelo espejado)
    def _local(self, n):
        A = euler_a_mat(*self.ang[n])
        R0 = self.rot0.get(n)
        if R0 is not None:
            A = mmul(R0, A)
        if self.lado < 0:
            A = mmul(_ESPEJO_X, mmul(A, _ESPEJO_X))
        return A

    def _de_local(self, n, Rl):
        """Inversa de `_local`: devuelve la matriz A tal que euler_a_mat(ang) = A."""
        if self.lado < 0:
            Rl = mmul(_ESPEJO_X, mmul(Rl, _ESPEJO_X))
        R0 = self.rot0.get(n)
        if R0 is not None:
            Rl = mmul(mT(R0), Rl)
        return Rl

    def set_prop(self, **kw):
        rangos = {a[0]: (a[2] / 100.0, a[3] / 100.0) for a in self.AJUSTES}
        for k, v in kw.items():
            if k not in self.prop:
                continue
            try:
                v = float(v)
            except (TypeError, ValueError):
                continue
            if not math.isfinite(v):
                continue
            if k in rangos:
                v = max(rangos[k][0], min(rangos[k][1], v))
            self.prop[k] = v
        self._construir()

    def fk(self):
        res = {}
        for n in self.ORDEN:
            padre, off = self.esq[n]
            Rl = self._local(n)
            if padre is None:
                pos = [off[0], off[1] + self.raiz_y * self.k_raiz(), off[2]]
                res[n] = (Rl, pos)
            else:
                Rp, pp = res[padre]
                o = mvec(Rp, off)
                res[n] = (mmul(Rp, Rl), [pp[0] + o[0], pp[1] + o[1], pp[2] + o[2]])
        return res

    @staticmethod
    def punto(fk, joint, off):
        R, p = fk[joint]
        o = mvec(R, off)
        return [p[0] + o[0], p[1] + o[1], p[2] + o[2]]

    def ancla_mundo(self, fk, pivote):
        j, off = self.anclas[pivote]
        return self.punto(fk, j, off)

    def limitar(self, nombre):
        lim = self.limites(nombre)
        a = self.ang[nombre]
        for i in range(3):
            a[i] = max(lim[i][0], min(lim[i][1], a[i]))

    def limitar_todo(self):
        for n in self.ORDEN:
            self.limitar(n)

    def sincronizar_simetria(self, nombre, usar_limites=True):
        """Con la simetría activa, copia en espejo `nombre` a su pareja izq./der."""
        if not self.simetria:
            return
        par = self.pareja(nombre)
        if par == nombre:
            return
        rx_, ry_, rz_ = self.ang[nombre]
        self.ang[par] = [rx_, -ry_, -rz_]
        if usar_limites:
            self.limitar(par)

    def igualar_lados(self, nombre=None, usar_limites=True):
        """Iguala ambos lados tomando como modelo el lado de `nombre`
        (por defecto el izquierdo)."""
        origen = "d" if (nombre or "").endswith("_d") else "i"
        for n in self.ORDEN:
            if n.endswith("_" + origen):
                par = self.pareja(n)
                rx_, ry_, rz_ = self.ang[n]
                self.ang[par] = [rx_, -ry_, -rz_]
                if usar_limites:
                    self.limitar(par)

    def rotar_hacia(self, pivote, v_mundo, t_mundo, usar_limites=True):
        Rd = rotacion_minima(v_mundo, t_mundo)
        fk = self.fk()
        padre = self.esq[pivote][0]
        Rp = fk[padre][0] if padre else IDENT
        Rw_nueva = mmul(Rd, fk[pivote][0])
        A = self._de_local(pivote, mmul(mT(Rp), Rw_nueva))
        if pivote.startswith(self.GIRO_LIBRE):
            nuevo = list(mat_a_euler(A))
        elif self.DIR_MEJORADA:
            nuevo = self._euler_direccion(pivote, A, usar_limites)
        else:
            nuevo = list(mat_a_euler(A))
            nuevo[1] = self.ang[pivote][1]
        self.ang[pivote] = nuevo
        if usar_limites:
            self.limitar(pivote)
        self.sincronizar_simetria(pivote, usar_limites)

    def _euler_direccion(self, n, A, usar_lim):
        """Ángulos (rx, ry, rz) para que el eje del hueso apunte donde indica A,
        conservando el giro (ry). Hay dos representaciones de la misma dirección
        ((rx, rz) y (180° - rx, rz + 180°)); se elige la que respeta los límites y
        está más cerca de la actual, así un dedo puede flexionarse más de 90°."""
        rx0, ry0, rz0 = self.ang[n]
        dx, dy, dz = A[0][1], A[1][1], A[2][1]
        rx1 = math.degrees(math.asin(max(-1.0, min(1.0, dz))))
        rz1 = math.degrees(math.atan2(-dx, dy)) if math.hypot(dx, dy) > 1e-6 else rz0
        lim = self.limites(n) if usar_lim else None
        mejor, cmin = (rx1, rz1), None
        for rx, rz in ((rx1, rz1), (_envuelve(180.0 - rx1), _envuelve(rz1 + 180.0))):
            coste = (rx - rx0) ** 2 + _envuelve(rz - rz0) ** 2
            if lim is not None:
                for v, (a, b) in ((rx, lim[0]), (rz, lim[2])):
                    if v < a:
                        coste += 1000.0 * (a - v)
                    elif v > b:
                        coste += 1000.0 * (v - b)
            if cmin is None or coste < cmin:
                mejor, cmin = (rx, rz), coste
        return [mejor[0], ry0, mejor[1]]

    def aplicar_pose(self, pose):
        for n in self.ORDEN:
            self.ang[n] = [0.0, 0.0, 0.0]
        for n, v in pose["ang"].items():
            if n in self.ang:
                self.ang[n] = [float(x) for x in v]
        self.raiz_y = float(pose.get("raiz_y", 0.0))

    def reiniciar(self):
        self.aplicar_pose(self.pose_reposo())

    def espejo(self):
        nuevo = {}
        for n in self.ORDEN:
            rx_, ry_, rz_ = self.ang[self.pareja(n)]
            nuevo[n] = [rx_, -ry_, -rz_]
        self.ang = nuevo

    def a_dict(self):
        d = {"modelo": self.ID,
             "ang": {n: list(v) for n, v in self.ang.items()},
             "raiz_y": self.raiz_y, "prop": dict(self.prop)}
        self._extra_a_dict(d)
        return d

    def desde_dict(self, d):
        """Carga un estado guardado. Valida todo antes de modificar el modelo y devuelve
        True si se aplicó, o False (sin cambios) si el contenido no era válido."""
        try:
            angs = {}
            for n in self.ORDEN:
                v = d["ang"].get(n)
                if v and len(v) == 3:
                    f = [float(x) for x in v]
                    if all(math.isfinite(x) for x in f):
                        angs[n] = f
            raiz = float(d.get("raiz_y", 0.0))
            if not math.isfinite(raiz):
                raiz = 0.0
            prop = d.get("prop")
            prop = {k: float(v) for k, v in prop.items() if k in self.prop} \
                if isinstance(prop, dict) else None
        except (KeyError, TypeError, ValueError, AttributeError):
            return False
        self._extra_desde_dict(d)
        self.ang.update(angs)
        self.raiz_y = raiz
        if prop:
            self.set_prop(**prop)
        return True
