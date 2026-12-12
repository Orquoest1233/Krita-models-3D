"""Visor interactivo: dibujo, gizmos y ratón."""
import math
from functools import lru_cache
from .qt import (
    Antialiasing,
    Cur_Agarrada,
    Cur_Mano,
    Cur_Mover,
    DashLine,
    Expanding,
    Fmt_ARGB32,
    Fmt_ARGB32_Pre,
    LeftButton,
    MiddleButton,
    NoBrush,
    NoPen,
    QBrush,
    QColor,
    QImage,
    QLinearGradient,
    QPainter,
    QPen,
    QPointF,
    QPolygonF,
    QRadialGradient,
    QWidget,
    RightButton,
    ShiftMod,
    pyqtSignal,
    xy,
)
from ..nucleo.escena import Camara, apuntar, construir_escena, ejes_giro
from ..nucleo.algebra import mT, mvec


_LX, _LY = -0.45, -0.75


_ACENTO = (120, 225, 245)


COLORES = {
    "Gris base": (182, 184, 190),
    "Madera clara": (205, 198, 188),
    "Blanco": (232, 232, 234),
    "Arcilla": (196, 152, 124),
    "Azul": (150, 172, 204),
}


def _col(rgb, f=1.0, a=255):
    return QColor(max(0, min(255, int(rgb[0] * f))),
                  max(0, min(255, int(rgb[1] * f))),
                  max(0, min(255, int(rgb[2] * f))), a)


def _mezcla(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _pen(ancho):
    p = QPen(QColor(55, 58, 65, 145))
    p.setWidthF(ancho)
    p.setCosmetic(True)
    return p


_PEN_NULO = QPen(NoPen)
_BRUSH_NULO = QBrush(NoBrush)


def _pen_oscuro(ancho):
    pen = QPen(QColor(38, 40, 48, 225))
    pen.setWidthF(ancho)
    pen.setCosmetic(True)
    return pen


@lru_cache(maxsize=1024)
def _trio(base, fq, suave):
    """Colores (claro, medio, oscuro) de una pieza. `fq` es el factor de profundidad
    (cuantizado, para que la caché acierte) y `suave` el volumen semitransparente."""
    hi = tuple(min(255.0, c * 1.14 + 18) for c in base)
    lo = tuple(c * 0.62 for c in base)
    if suave:
        return _col(hi, fq, 200), _col(base, fq, 120), _col(base, fq, 0)
    return _col(hi, fq), _col(base, fq), _col(lo, fq)


def _qpolys(pr):
    """QPolygonF de un loft; se crean una sola vez por escena (se usan en borde y relleno)."""
    q = pr.get("_qp")
    if q is None:
        q = [QPolygonF([QPointF(x, y) for x, y in poly]) for poly in pr["polys"]]
        pr["_qp"] = q
    return q


def _dibujar_loft(p, pr, pen, c_hi, c_mid, c_lo, fase=None):
    """Superficie lisa: primero el contorno de todos los tramos y luego el relleno
    sin borde, de modo que solo queda visible la silueta exterior.
    fase: None = ambos pasos; "borde" o "relleno" = solo uno (contorno unificado).
    `pen` es el lápiz del contorno (ya con su grosor); los colores solo se usan en el relleno."""
    qpolys = _qpolys(pr)
    if fase in (None, "borde"):
        n0, n1 = pr.get("nob", (0, 0))
        p.setBrush(_BRUSH_NULO)
        p.setPen(pen)
        for qp in qpolys[n0:len(qpolys) - n1]:
            p.drawPolygon(qp)
        if fase == "borde":
            return
    ex, ey = pr["eje"]
    n = math.hypot(ex, ey)
    nx, ny = (-ey / n, ex / n) if n > 1.5 else (-1.0, 0.0)
    if nx * _LX + ny * _LY < 0:
        nx, ny = -nx, -ny
    p.setPen(_PEN_NULO)
    for qp, poly, m in zip(qpolys, pr["polys"], pr["mids"]):
        hw = max(abs((x - m[0]) * nx + (y - m[1]) * ny) for x, y in poly) or 1.0
        g = QLinearGradient(QPointF(m[0] + nx * hw, m[1] + ny * hw),
                            QPointF(m[0] - nx * hw, m[1] - ny * hw))
        g.setColorAt(0.0, c_hi)
        g.setColorAt(0.45, c_mid)
        g.setColorAt(1.0, c_lo)
        p.setBrush(QBrush(g))
        p.drawPolygon(qp)


def dibujar_prims(p, prims, base, ancho_pen, tinte, unido=False):
    """Pinta las piezas ya ordenadas de lejos a cerca con sombreado suave.
    unido=True: primero los contornos de todas las piezas y luego todos los rellenos,
    así solo se ve la silueta exterior y el modelo parece una sola superficie."""
    if unido and any("grupo" in q for q in prims):
        grupos = {}
        for q in prims:
            grupos.setdefault(q.get("grupo", "base"), []).append(q)
        for g in sorted(grupos.values(), key=lambda g: sum(q["z"] for q in g) / len(g)):
            _dibujar_prims_fase(p, g, base, ancho_pen, tinte, "borde")
            _dibujar_prims_fase(p, g, base, ancho_pen, tinte, "relleno")
    elif unido:
        _dibujar_prims_fase(p, prims, base, ancho_pen, tinte, "borde")
        _dibujar_prims_fase(p, prims, base, ancho_pen, tinte, "relleno")
    else:
        _dibujar_prims_fase(p, prims, base, ancho_pen, tinte, None)


def _dibujar_prims_fase(p, prims, base, ancho_pen, tinte, fase):
    borde = fase == "borde"
    pen = _pen_oscuro(max(2.6, ancho_pen * 4.0)) if borde else _pen(ancho_pen)
    if borde:
        pen_loft = pen
    elif fase is None:
        pen_loft = _pen_oscuro(max(1.2, ancho_pen * 2.0))
    else:
        pen_loft = None
    for pr in prims:
        f = 0.84 + 0.16 * pr["prof"]
        fq = round(f * 64.0) / 64.0
        b = _mezcla(base, _ACENTO, 0.30) if (tinte and pr["sel"]) else base
        tipo = pr["t"]

        if tipo == "l":
            c_hi, c_mid, c_lo = (None, None, None) if borde else _trio(b, fq, False)
            _dibujar_loft(p, pr, pen_loft, c_hi, c_mid, c_lo, fase)
        elif tipo == "e":
            suave = bool(pr.get("sb"))
            if borde and suave:
                continue
            sa, sb = max(pr["a"], 0.5), max(pr["b"], 0.5)
            if borde:
                brush = _BRUSH_NULO
            else:
                c_hi, c_mid, c_lo = _trio(b, fq, suave)
                ca, sn = math.cos(pr["ang"]), math.sin(pr["ang"])
                lx = ca * _LX + sn * _LY
                ly = -sn * _LX + ca * _LY
                ux, uy = sa * lx, sb * ly
                n = math.hypot(ux, uy) or 1.0
                g = QRadialGradient(QPointF(0, 0), 1.0, QPointF(ux / n * 0.38, uy / n * 0.38))
                g.setColorAt(0.0, c_hi)
                g.setColorAt(0.58, c_mid)
                g.setColorAt(1.0, c_lo)
                brush = QBrush(g)
            p.save()
            p.translate(pr["x"], pr["y"])
            p.rotate(math.degrees(pr["ang"]))
            p.scale(sa, sb)
            p.setBrush(brush)
            p.setPen(pen if (borde or not (suave or fase == "relleno")) else _PEN_NULO)
            p.drawEllipse(QPointF(0, 0), 1.0, 1.0)
            p.restore()
        else:
            x1, y1, r1 = pr["x1"], pr["y1"], max(pr["r1"], 0.5)
            x2, y2, r2 = pr["x2"], pr["y2"], max(pr["r2"], 0.5)
            if borde:
                brush = _BRUSH_NULO
            else:
                c_hi, c_mid, c_lo = _trio(b, fq, False)
                mx, my, rm = (x1 + x2) / 2.0, (y1 + y2) / 2.0, max(r1, r2)
                g = QLinearGradient(QPointF(mx + _LX * rm, my + _LY * rm),
                                    QPointF(mx - _LX * rm, my - _LY * rm))
                g.setColorAt(0.0, c_hi)
                g.setColorAt(0.48, c_mid)
                g.setColorAt(1.0, c_lo)
                brush = QBrush(g)
            largo = math.hypot(x2 - x1, y2 - y1)
            if largo <= abs(r1 - r2) + 1e-6:
                formas = [("c", x1, y1, r1)] if r1 >= r2 else [("c", x2, y2, r2)]
            else:
                ang = math.atan2(y2 - y1, x2 - x1)
                be = math.acos(max(-1.0, min(1.0, (r1 - r2) / largo)))
                poly = QPolygonF([
                    QPointF(x1 + r1 * math.cos(ang + be), y1 + r1 * math.sin(ang + be)),
                    QPointF(x2 + r2 * math.cos(ang + be), y2 + r2 * math.sin(ang + be)),
                    QPointF(x2 + r2 * math.cos(ang - be), y2 + r2 * math.sin(ang - be)),
                    QPointF(x1 + r1 * math.cos(ang - be), y1 + r1 * math.sin(ang - be)),
                ])
                formas = [("c", x1, y1, r1), ("c", x2, y2, r2), ("p", poly)]
            for con_borde in ((True,) if borde else (False,) if fase == "relleno" else (True, False)):
                p.setBrush(brush)
                p.setPen(pen if con_borde else _PEN_NULO)
                for fo in formas:
                    if fo[0] == "c":
                        p.drawEllipse(QPointF(fo[1], fo[2]), fo[3], fo[3])
                    else:
                        p.drawPolygon(fo[1])


def _dibujar_guias(p, esc):
    pen_guia = QPen(QColor(60, 62, 70, 95))
    pen_guia.setWidthF(0.9)
    pen_guia.setCosmetic(True)
    pen_eje = QPen(QColor(232, 112, 32, 235))
    pen_eje.setWidthF(1.7)
    pen_eje.setCosmetic(True)
    for x1, y1, x2, y2, _z, eje in esc.get("guias", []):
        p.setPen(pen_eje if eje else pen_guia)
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))


class VistaManiqui(QWidget):
    """Visor interactivo. Izquierdo sobre un punto = girar esa articulación;
    izquierdo en vacío = orbitar; central/derecho = desplazar; rueda = zoom."""

    seleccionCambiada = pyqtSignal(str)
    poseCambiada = pyqtSignal()
    inicioCambio = pyqtSignal()   # justo antes de empezar a mover una articulación

    def __init__(self, figura, parent=None):
        super().__init__(parent)
        self.fig = figura
        self.cam = Camara()
        self.sel = "hombro_i"
        self.etiqueta = ""      # nombre de la articulación seleccionada (se rotula en el visor)
        self.mostrar_ctrl = True
        self.ver_guias = True
        self.limitar = True
        self.base = COLORES["Gris base"]
        self.aspecto = (3, 4)
        self._modo = None
        self._btn = None            # botón que inició el gesto en curso
        self._grab = (0.0, 0.0)
        self._ult = (0.0, 0.0)
        self._press = (0.0, 0.0)    # dónde se pulsó (para el umbral de arrastre)
        self._virt = (0.0, 0.0)     # puntero "virtual" (permite el modo fino con Shift)
        self._hover = None          # articulación bajo el cursor
        self.ver_aros = True        # aros de rotación del punto seleccionado
        self._hover_giz = None      # 0/1/2 = aro X/Y/Z, "mov" = flecha de altura
        self._giz_cache = None
        self._giz_key = None
        self._arr = None            # datos del gesto de arrastre en curso
        self._esc_cache = None
        self._esc_key = None
        self.setMinimumHeight(200)
        self.setMouseTracking(True)
        self.setSizePolicy(Expanding, Expanding)

    def _invalidate(self):
        self._esc_cache = None
        self._giz_cache = None

    def _escena(self, fw, fh):
        sel = self.sel if self.mostrar_ctrl else None
        key = (fw, fh, sel)
        if self._esc_cache is None or self._esc_key != key:
            self._esc_cache = construir_escena(self.fig, self.cam, fw, fh, sel)
            self._esc_key = key
        return self._esc_cache

    def refrescar(self):
        """Invalida la caché y repinta. Llamar tras cualquier cambio del modelo."""
        self._invalidate()
        self.update()

    def set_aspecto(self, w, h):
        if w > 0 and h > 0:
            self.aspecto = (w, h)
            self._invalidate()
            self.update()

    def _marco(self):
        W, H = max(self.width(), 1), max(self.height(), 1)
        asp = self.aspecto[0] / float(self.aspecto[1])
        mw, mh = W * 0.94, H * 0.94
        if mw / mh > asp:
            fh = mh
            fw = fh * asp
        else:
            fw = mw
            fh = fw / asp
        return fw, fh, (W - fw) / 2.0, (H - fh) / 2.0

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(Antialiasing, True)
        p.fillRect(self.rect(), QColor(92, 94, 98))
        fw, fh, ox, oy = self._marco()
        p.fillRect(int(ox), int(oy), int(fw), int(fh), QColor(128, 130, 134))

        esc = self._escena(fw, fh)
        p.save()
        p.setClipRect(int(ox), int(oy), int(fw) + 1, int(fh) + 1)
        p.translate(ox, oy)

        pen_suelo = QPen(QColor(255, 255, 255, 36))
        pen_suelo.setCosmetic(True)
        p.setPen(pen_suelo)
        for x1, y1, x2, y2 in esc["suelo"]:
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        s = esc["sombra"]
        if s is not None:
            p.save()
            p.translate(s["x"], s["y"])
            p.rotate(math.degrees(s["ang"]))
            p.scale(max(s["a"], 0.5), max(s["b"], 0.5))
            p.setPen(QPen(NoPen))
            p.setBrush(QBrush(QColor(0, 0, 0, 75)))
            p.drawEllipse(QPointF(0, 0), 1.0, 1.0)
            p.restore()

        aro = esc.get("aro_suelo")
        if aro is not None and self.mostrar_ctrl:
            p.save()
            p.translate(aro["x"], aro["y"])
            p.rotate(math.degrees(aro["ang"]))
            p.scale(max(aro["a"], 0.5), max(aro["b"], 0.5))
            pen_aro = QPen(QColor(115, 225, 245, 210))
            pen_aro.setWidthF(2.2)
            pen_aro.setCosmetic(True)
            p.setPen(pen_aro)
            p.setBrush(QBrush(NoBrush))
            p.drawEllipse(QPointF(0, 0), 1.0, 1.0)
            p.restore()

        dibujar_prims(p, esc["prims"], self.base, 0.9, self.mostrar_ctrl,
                      getattr(self.fig, "CONTORNO_UNIDO", False))
        if self.ver_guias:
            _dibujar_guias(p, esc)

        giz = self._gizmo(fw, fh)
        if giz is not None:
            self._dibujar_gizmo(p, giz)

        if self.mostrar_ctrl:
            borde = QPen(QColor(25, 28, 34, 220))
            borde.setCosmetic(True)
            pen_ring = QPen(QColor(110, 225, 245, 210))
            pen_ring.setWidthF(2.0)
            pen_ring.setCosmetic(True)
            pen_h = QPen(QColor(255, 255, 255, 170))
            pen_h.setWidthF(1.5)
            pen_h.setCosmetic(True)
            for m in esc["manej"]:
                activo = (m["pivote"] == self.sel)
                if activo:
                    p.setPen(pen_ring)
                    p.setBrush(_BRUSH_NULO)
                    p.drawEllipse(QPointF(m["x"], m["y"]), 14.0, 14.0)
                if m["pivote"] == self._hover and not activo:
                    p.setPen(pen_h)
                    p.setBrush(_BRUSH_NULO)
                    p.drawEllipse(QPointF(m["x"], m["y"]), 10.0, 10.0)
                r = 7.5 if activo else (6.5 if m["pivote"] == self._hover else 5.0)
                p.setPen(borde)
                p.setBrush(QBrush(QColor(120, 225, 245, 245) if activo
                                  else QColor(255, 255, 255, 195)))
                p.drawEllipse(QPointF(m["x"], m["y"]), r, r)
        p.restore()

        marco = QPen(QColor(235, 235, 235, 150), 1.0, DashLine)
        marco.setCosmetic(True)
        p.setPen(marco)
        p.setBrush(QBrush(NoBrush))
        p.drawRect(int(ox), int(oy), int(fw), int(fh))
        if self._arr and self._modo in ("aro", "mov"):
            if self._modo == "aro":
                k = self._arr["k"]
                txt = "%s  %+.0f°" % (self.NOM_EJE[k], self.fig.ang[self.sel][k])
            else:
                txt = "Altura  %+.0f %%" % (self.fig.raiz_y * 100)
            tx, ty = self._ult[0] + 16, self._ult[1] - 14
            p.setPen(QColor(20, 22, 26, 220))
            p.drawText(QPointF(tx + 1, ty + 1), txt)
            p.setPen(QColor(255, 255, 255, 240))
            p.drawText(QPointF(tx, ty), txt)
        if self.mostrar_ctrl and self.etiqueta:
            p.setPen(QColor(20, 22, 26, 200))
            p.drawText(QPointF(ox + 9, oy + 17), self.etiqueta)
            p.setPen(QColor(235, 240, 245, 235))
            p.drawText(QPointF(ox + 8, oy + 16), self.etiqueta)
        p.end()

    def _dibujar_gizmo(self, p, g):
        activo = self._arr["k"] if (self._arr and self._modo == "aro") else None
        mov_activo = bool(self._arr and self._modo == "mov")
        qz = g["qz"]
        for pasada in (0, 1):             # 0 = mitad trasera, 1 = mitad delantera
            for ar in g["aros"]:
                k = ar["k"]
                r, gr, b = self.COL_EJE[k]
                resaltado = (k == activo) or (activo is None and k == self._hover_giz)
                if ar["bloq"]:
                    col, ancho = QColor(150, 150, 150, 70 if pasada == 0 else 110), 1.2
                elif pasada == 0:
                    col, ancho = QColor(r, gr, b, 90 if not resaltado else 150), 1.4
                else:
                    col = QColor(r, gr, b, 255 if resaltado else 215)
                    ancho = 4.0 if resaltado else 2.6
                pen = QPen(col)
                pen.setWidthF(ancho)
                pen.setCosmetic(True)
                p.setPen(pen)
                pts = ar["pts"]
                for i in range(len(pts) - 1):
                    frente = (pts[i][2] + pts[i + 1][2]) * 0.5 >= qz
                    if frente == (pasada == 1):
                        p.drawLine(QPointF(pts[i][0], pts[i][1]), QPointF(pts[i + 1][0], pts[i + 1][1]))
        cx, cy = g["c"]
        p.setPen(QPen(QColor(25, 28, 34, 230)))
        p.setBrush(QBrush(QColor(255, 255, 255, 240)))
        p.drawEllipse(QPointF(cx, cy), 3.0, 3.0)        # centro de rotación
        if g["flecha"] is not None:
            (ax, ay), (bx, by) = g["flecha"]
            r, gr, b = self.COL_EJE[1]
            res = mov_activo or self._hover_giz == "mov"
            pen = QPen(QColor(r, gr, b, 255 if res else 220))
            pen.setWidthF(4.0 if res else 3.0)
            pen.setCosmetic(True)
            p.setPen(pen)
            p.drawLine(QPointF(ax, ay), QPointF(bx, by))
            p.setPen(QPen(QColor(25, 28, 34, 220)))
            p.setBrush(QBrush(QColor(r, gr, b, 255)))
            t = 6.5 if res else 5.5
            p.drawRect(int(bx - t), int(by - t), int(2 * t), int(2 * t))

    def render_imagen(self, w, h):
        """Imagen ARGB32 (sin premultiplicar) con fondo transparente."""
        img = QImage(w, h, Fmt_ARGB32_Pre)
        img.fill(QColor(0, 0, 0, 0))
        p = QPainter(img)
        p.setRenderHint(Antialiasing, True)
        esc = construir_escena(self.fig, self.cam, w, h, None)
        dibujar_prims(p, esc["prims"], self.base, max(0.8, h / 520.0), False,
                      getattr(self.fig, "CONTORNO_UNIDO", False))
        if self.ver_guias:
            _dibujar_guias(p, esc)
        p.end()
        return img.convertToFormat(Fmt_ARGB32)

    RADIO_ASA = 16.0       # radio de captura de un punto (px)
    UMBRAL_ARRASTRE = 4.0  # píxeles que hay que mover antes de empezar a posar
    RADIO_ARO = 46.0       # radio en pantalla de los aros (px)
    GROSOR_ARO = 7.0       # tolerancia para agarrar un aro (px)
    LARGO_FLECHA = 64.0    # largo en pantalla de la flecha de altura (px)

    # colores de los ejes: X rojo (flexión), Y verde (giro), Z azul (lateral)
    COL_EJE = ((236, 80, 100), (120, 205, 60), (70, 140, 240))
    NOM_EJE = ("Flexión (X)", "Giro (Y)", "Lateral (Z)")

    def _asa_en(self, x, y):
        """Asa más cercana al puntero. La articulación ya seleccionada tiene
        ventaja, para no saltar a un punto vecino al agarrarla; a igualdad de
        distancia gana la más cercana a la cámara."""
        fw, fh, ox, oy = self._marco()
        esc = self._escena(fw, fh)
        mejor, dmin = None, self.RADIO_ASA
        for m in esc["manej"]:
            d = math.hypot(m["x"] + ox - x, m["y"] + oy - y)
            if d > self.RADIO_ASA:
                continue
            if m["pivote"] == self.sel:
                d -= 5.0
            if d < dmin or (mejor is not None and abs(d - dmin) < 1.5 and m["z"] > mejor["z"]):
                mejor, dmin = m, d
        return mejor, ox, oy

    # ------------------------------------------------------------ gizmo 3D
    def _gizmo(self, fw, fh):
        """Geometría de los aros de rotación (y de la flecha de altura si el punto
        seleccionado es la raíz) del punto seleccionado, en píxeles del marco."""
        if not (self.mostrar_ctrl and self.ver_aros) or self.sel not in self.fig.esq:
            return None
        key = (fw, fh, self.sel, self.limitar)
        if self._giz_cache is not None and self._giz_key == key:
            return self._giz_cache
        esc = self._escena(fw, fh)
        proj = esc["proj"]
        fig, n = self.fig, self.sel
        fk = fig.fk()
        c_w = fk[n][1]
        qc = proj.vista(c_w)
        sx, sy, _d, esc_px = proj.pantalla(qc)
        Rw = self.RADIO_ARO / esc_px          # radio en unidades del mundo
        ejes = ejes_giro(fig, n, fk)
        lim = fig.limites(n) if self.limitar else None
        aros = []
        for k in range(3):
            a = ejes[k]
            ref = (0.0, 1.0, 0.0) if abs(a[1]) < 0.9 else (1.0, 0.0, 0.0)
            u = [ref[1] * a[2] - ref[2] * a[1], ref[2] * a[0] - ref[0] * a[2],
                 ref[0] * a[1] - ref[1] * a[0]]
            nu = math.sqrt(sum(c * c for c in u)) or 1.0
            u = [c / nu for c in u]
            vv = [a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2],
                  a[0] * u[1] - a[1] * u[0]]
            pts = []
            N = 72
            for i in range(N + 1):
                t = 2.0 * math.pi * i / N
                c, s = math.cos(t), math.sin(t)
                p = [c_w[j] + Rw * (u[j] * c + vv[j] * s) for j in range(3)]
                q = proj.vista(p)
                X, Y, _dd, _s = proj.pantalla(q)
                pts.append((X, Y, q[2]))
            bloqueado = lim is not None and abs(lim[k][1] - lim[k][0]) < 1e-6
            aros.append({"k": k, "pts": pts, "eje": a, "u": u, "v": vv,
                         "bloq": bloqueado})
        giz = {"c": (sx, sy), "qz": qc[2], "c_w": c_w, "Rw": Rw, "aros": aros,
               "signo": ejes[3], "flecha": None}
        if getattr(fig, "TIENE_ALTURA", False) and n == fig.ORDEN[0]:
            tip = [c_w[0], c_w[1] + self.LARGO_FLECHA / esc_px, c_w[2]]
            X, Y, _dd, _s = proj.pantalla(proj.vista(tip))
            if math.hypot(X - sx, Y - sy) > 14.0:
                giz["flecha"] = ((sx, sy), (X, Y))
        self._giz_cache, self._giz_key = giz, key
        return giz

    @staticmethod
    def _dist_seg(px, py, ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

    def _golpe_giz(self, x, y):
        """('aro', k) o ('mov', None) si el puntero está sobre el gizmo; si no, None."""
        fw, fh, ox, oy = self._marco()
        g = self._gizmo(fw, fh)
        if g is None:
            return None
        mx, my = x - ox, y - oy
        if g["flecha"] is not None:
            (ax, ay), (bx, by) = g["flecha"]
            # la parte pegada al punto se la queda el propio punto
            lejos = math.hypot(mx - ax, my - ay) > 16.0
            if lejos and math.hypot(mx - bx, my - by) < 11.0:
                return ("mov", "punta")       # la punta gana a cualquier punto
            if lejos and self._dist_seg(mx, my, ax, ay, bx, by) < 6.0:
                return ("mov", "eje")
        mejor, dmin = None, self.GROSOR_ARO
        for ar in g["aros"]:
            if ar["bloq"]:
                continue
            pts = ar["pts"]
            for i in range(len(pts) - 1):
                d = self._dist_seg(mx, my, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
                if d < dmin - 0.5 or (d < dmin + 0.5 and mejor is not None
                                      and pts[i][2] > mejor[1]):
                    mejor, dmin = (ar["k"], pts[i][2]), d
        if mejor is not None:
            return ("aro", mejor[0])
        return None

    def _golpe_plano(self, proj, mx, my, c_w, a_w):
        """Punto del mundo donde el rayo del puntero corta el plano del aro, o None
        si el plano se ve casi de canto (entonces se usa el método tangencial)."""
        cv = proj.vista(c_w)
        nv = mvec(proj.Rc, a_w)
        ax = (mx - proj.cx) / proj.k
        ay = -(my - proj.cy) / proj.k
        den = nv[0] * ax + nv[1] * ay - nv[2]
        if abs(den) / math.sqrt(ax * ax + ay * ay + 1.0) < 0.22:
            return None
        d = (nv[0] * cv[0] + nv[1] * cv[1] + nv[2] * cv[2] - nv[2] * proj.D) / den
        if d < 0.15:
            return None
        q = [ax * d, ay * d, proj.D - d]
        w = mvec(mT(proj.Rc), q)
        t = proj.target
        return [w[0] + t[0], w[1] + t[1], w[2] + t[2]]

    def _angulo_en_aro(self, ar, c_w, h):
        d = [h[i] - c_w[i] for i in range(3)]
        return math.atan2(sum(d[i] * ar["v"][i] for i in range(3)),
                          sum(d[i] * ar["u"][i] for i in range(3)))

    def _iniciar_aro(self, k, x, y):
        fw, fh, ox, oy = self._marco()
        g = self._gizmo(fw, fh)
        ar = g["aros"][k]
        proj = self._escena(fw, fh)["proj"]
        mx, my = x - ox, y - oy
        h = self._golpe_plano(proj, mx, my, g["c_w"], ar["eje"])
        arr = {"tipo": "aro", "k": k, "ar": ar, "c_w": g["c_w"], "signo": g["signo"],
               "a0": self.fig.ang[self.sel][k], "acum": 0.0, "plano": h is not None}
        if h is not None:
            arr["th"] = self._angulo_en_aro(ar, g["c_w"], h)
        else:
            # aro de canto: el giro se mide por el movimiento a lo largo del aro
            pts = ar["pts"]
            i = min(range(len(pts) - 1), key=lambda j: math.hypot(pts[j][0] - mx, pts[j][1] - my))
            c_w, Rw, a = g["c_w"], g["Rw"], ar["eje"]
            p = [c_w[j] + Rw * (ar["u"][j] * math.cos(2 * math.pi * i / 72)
                                + ar["v"][j] * math.sin(2 * math.pi * i / 72)) for j in range(3)]
            r = [p[j] - c_w[j] for j in range(3)]
            tg = [a[1] * r[2] - a[2] * r[1], a[2] * r[0] - a[0] * r[2], a[0] * r[1] - a[1] * r[0]]
            nt = math.sqrt(sum(c * c for c in tg)) or 1.0
            e = 0.05
            q = [p[j] + e * tg[j] / nt for j in range(3)]
            X0, Y0, _d, _s = proj.pantalla(proj.vista(p))
            X1, Y1, _d, _s = proj.pantalla(proj.vista(q))
            arr["tg"] = (X1 - X0, Y1 - Y0)
            arr["e_rad"] = e / Rw        # radianes que equivalen a ese desplazamiento
        return arr

    def _iniciar_flecha(self, x, y):
        fw, fh, ox, oy = self._marco()
        g = self._gizmo(fw, fh)
        (ax, ay), (bx, by) = g["flecha"]
        ex, ey = bx - ax, by - ay
        L = math.hypot(ex, ey) or 1.0
        return {"tipo": "mov", "ex": ex / L, "ey": ey / L, "L": L,
                "mundo": self.LARGO_FLECHA, "r0": self.fig.raiz_y}

    def _aplicar_aro(self, arr, vx, vy, dvx, dvy, k_fino):
        fw, fh, ox, oy = self._marco()
        if arr["plano"]:
            proj = self._escena(fw, fh)["proj"]
            h = self._golpe_plano(proj, vx - ox, vy - oy, arr["c_w"], arr["ar"]["eje"])
            if h is None:
                return
            th = self._angulo_en_aro(arr["ar"], arr["c_w"], h)
            d = th - arr["th"]
            d = (d + math.pi) % (2 * math.pi) - math.pi
            arr["th"] = th
            arr["acum"] += d * k_fino
        else:
            tx, ty = arr["tg"]
            den = tx * tx + ty * ty
            if den < 1e-6:
                return
            arr["acum"] += (dvx * tx + dvy * ty) / den * arr["e_rad"] * k_fino
        self._fijar_aro(arr)

    def _fijar_aro(self, arr):
        n, k = self.sel, arr["k"]
        self.fig.ang[n][k] = arr["a0"] + arr["signo"] * math.degrees(arr["acum"])
        if self.limitar:
            self.fig.limitar(n)
        else:
            a = self.fig.ang[n][k]
            self.fig.ang[n][k] = (a + 180.0) % 360.0 - 180.0
        self.fig.sincronizar_simetria(n, self.limitar)

    def _aplicar_flecha(self, arr, vx, vy):
        px, py = self._press
        t = ((vx - px) * arr["ex"] + (vy - py) * arr["ey"]) / arr["L"]   # fracción de la flecha
        # la flecha mide LARGO_FLECHA px = 'mundo' unidades según la escala del punto
        fw, fh, ox, oy = self._marco()
        proj = self._escena(fw, fh)["proj"]
        c = proj.vista(self.fig.fk()[self.fig.ORDEN[0]][1])
        esc_px = proj.pantalla(c)[3]
        dy_mundo = t * arr["mundo"] / esc_px
        k = self.fig.k_raiz() or 1.0
        hi = 0.4 if self.fig.ID == "cuerpo" else 1.0
        self.fig.raiz_y = max(-0.8, min(hi, arr["r0"] + dy_mundo / k))

    # ------------------------------------------------------------ ratón
    def mousePressEvent(self, e):
        x, y = xy(e)
        if self._modo is not None:
            return                  # ya hay un gesto en curso: otro botón no lo pisa
        self._ult = (x, y)
        b = e.button()
        if b != LeftButton:
            if b in (MiddleButton, RightButton):
                self._btn = b
                self._modo = "pan"
                self.setCursor(Cur_Mover)
            return
        self._btn = b
        if not self.mostrar_ctrl:
            self._modo = "orbita"
            self.setCursor(Cur_Agarrada)
            return
        asa, ox, oy = self._asa_en(x, y)
        giz = self._golpe_giz(x, y)
        # un punto vecino (no el seleccionado) muy cerca gana al aro
        if giz is not None and giz[1] != "punta" and asa is not None and asa["pivote"] != self.sel:
            if math.hypot(asa["x"] + ox - x, asa["y"] + oy - y) < 9.0:
                giz = None
        if giz is not None:
            tipo, k = giz
            self._press = (x, y)
            self._virt = (x, y)
            self._arr = self._iniciar_aro(k, x, y) if tipo == "aro" else self._iniciar_flecha(x, y)
            self._modo = "pend"
            self.setCursor(Cur_Agarrada)
        elif asa is not None:
            self._press = (x, y)
            self._virt = (x, y)
            self._modo = "pend"
            self._arr = {"tipo": "art"}
            self.setCursor(Cur_Agarrada)
            self._grab = (x - ox - asa["x"], y - oy - asa["y"])
            if asa["pivote"] != self.sel:
                self.sel = asa["pivote"]
                self._invalidate()
                self.seleccionCambiada.emit(self.sel)
            self.update()
        else:
            self._modo = "orbita"
            self.setCursor(Cur_Agarrada)

    def _cursor_hover(self, x, y):
        asa = self._asa_en(x, y)[0] if self.mostrar_ctrl else None
        giz = self._golpe_giz(x, y) if self.mostrar_ctrl else None
        if giz is not None and giz[1] != "punta" and asa is not None and asa["pivote"] != self.sel:
            _fw, _fh, ox, oy = self._marco()
            if math.hypot(asa["x"] + ox - x, asa["y"] + oy - y) < 9.0:
                giz = None
        nuevo = asa["pivote"] if (asa is not None and giz is None) else None
        gnuevo = None if giz is None else (giz[1] if giz[0] == "aro" else "mov")
        if nuevo != self._hover or gnuevo != self._hover_giz:
            self._hover, self._hover_giz = nuevo, gnuevo
            self.update()
        if asa is not None or giz is not None:
            self.setCursor(Cur_Mano)
        else:
            self.unsetCursor()

    def leaveEvent(self, e):
        if (self._hover is not None or self._hover_giz is not None) and self._modo is None:
            self._hover = self._hover_giz = None
            self.update()

    def mouseMoveEvent(self, e):
        x, y = xy(e)
        if self._modo is None:
            self._cursor_hover(x, y)
            return
        dx, dy = x - self._ult[0], y - self._ult[1]
        self._ult = (x, y)
        if self._modo == "pend":
            if math.hypot(x - self._press[0], y - self._press[1]) < self.UMBRAL_ARRASTRE:
                return
            self.inicioCambio.emit()    # el deshacer solo se registra si de verdad se posa
            self._modo = self._arr["tipo"]
            self._virt = (x, y)
            dx = dy = 0.0
        k = 0.25 if (e.modifiers() & ShiftMod) else 1.0   # Shift = control fino
        if self._modo == "orbita":
            self.cam.yaw += dx * 0.5
            self.cam.pitch = max(-89.0, min(89.0, self.cam.pitch + dy * 0.5))
        elif self._modo == "pan":
            fw, fh, ox, oy = self._marco()
            self.cam.pan[0] += dx / fh
            self.cam.pan[1] += dy / fh
        elif self._modo == "art":
            fw, fh, ox, oy = self._marco()
            self._virt = (self._virt[0] + dx * k, self._virt[1] + dy * k)
            r = apuntar(self.fig, self.cam, fw, fh, self.sel,
                        self._virt[0] - ox - self._grab[0], self._virt[1] - oy - self._grab[1])
            if r is not None:
                self.fig.rotar_hacia(self.sel, r[0], r[1], self.limitar)
                self.poseCambiada.emit()
        elif self._modo == "aro":
            # el ángulo se mide sobre el puntero real y el incremento se escala (modo fino)
            self._aplicar_aro(self._arr, x, y, dx, dy, k)
            self.poseCambiada.emit()
        elif self._modo == "mov":
            self._virt = (self._virt[0] + dx * k, self._virt[1] + dy * k)
            self._aplicar_flecha(self._arr, self._virt[0], self._virt[1])
            self.poseCambiada.emit()
        self.refrescar()

    def mouseReleaseEvent(self, e):
        if self._btn is not None and e.button() != self._btn:
            return                  # se soltó otro botón: el gesto sigue
        self._modo = None
        self._btn = None
        self._arr = None
        x, y = xy(e)
        self.unsetCursor()
        self._cursor_hover(x, y)
        self.update()

    def wheelEvent(self, e):
        e.accept()      # la rueda es para el zoom: no debe desplazar el panel
        d = e.angleDelta().y()
        if not d:
            d = e.pixelDelta().y()
        if d:
            self.cam.zoom = max(0.3, min(4.0, self.cam.zoom * (1.1 ** (d / 120.0))))
            self.refrescar()
