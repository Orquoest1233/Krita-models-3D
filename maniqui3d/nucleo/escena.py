"""Cámara, proyección, escena 2D y manipulación en pantalla. Sin Qt."""
import math
from ..figuras.base import FiguraBase
from .algebra import ESPEJO_X, IDENT, _norma, mT, mmul, mvec, rot_x, rot_y, rot_z


# ------------------------------------------------------------------ cámara
class Camara:
    def __init__(self):
        self.yaw = 18.0
        self.pitch = 6.0
        self.zoom = 1.0
        self.persp = 0.28
        self.pan = [0.0, 0.0]

    def matriz(self):
        return mmul(rot_x(self.pitch), rot_y(self.yaw))

    def distancia(self):
        return 20.0 - 17.2 * self.persp

    def vista(self, yaw, pitch):
        self.yaw, self.pitch = float(yaw), float(pitch)

    def centrar(self):
        self.zoom = 1.0
        self.pan = [0.0, 0.0]


class Proyeccion:
    def __init__(self, fig, cam, w, h):
        self.Rc = cam.matriz()
        self.D = cam.distancia()
        ppm = h * 0.82 / fig.alto * cam.zoom
        self.k = ppm * self.D
        self.cx = w / 2.0 + cam.pan[0] * h
        self.cy = h / 2.0 + cam.pan[1] * h
        self.target = tuple(fig.centro())

    def vista(self, p):
        t = self.target
        return mvec(self.Rc, (p[0] - t[0], p[1] - t[1], p[2] - t[2]))

    def pantalla(self, q):
        d = self.D - q[2]
        if d < 0.15:
            d = 0.15
        s = self.k / d
        return self.cx + q[0] * s, self.cy - q[1] * s, d, s


# ------------------------------------------------------------------ escena
def _elipse(proj, R, semi, centro, dueno, prof_bias=0.0):
    cv = proj.vista(centro)
    sx, sy, d, s = proj.pantalla(cv)
    M = [[R[i][j] * semi[j] for j in range(3)] for i in range(3)]
    Mv = mmul(proj.Rc, M)
    u = [Mv[0][j] * s for j in range(3)]
    v = [-Mv[1][j] * s for j in range(3)]
    suu = u[0] * u[0] + u[1] * u[1] + u[2] * u[2]
    svv = v[0] * v[0] + v[1] * v[1] + v[2] * v[2]
    suv = u[0] * v[0] + u[1] * v[1] + u[2] * v[2]
    tr = (suu + svv) / 2.0
    df = (suu - svv) / 2.0
    rad = math.sqrt(df * df + suv * suv)
    return {"t": "e", "x": sx, "y": sy,
            "a": math.sqrt(max(tr + rad, 0.0)), "b": math.sqrt(max(tr - rad, 0.0)),
            "ang": 0.5 * math.atan2(suv, df),
            "z": cv[2] + prof_bias, "dueno": dueno}


_NL = 20


_CS = [(math.cos(2 * math.pi * i / _NL), math.sin(2 * math.pi * i / _NL)) for i in range(_NL)]


def _hull(pts):
    """Envolvente convexa (cadena monótona) de una lista de puntos (x, y)."""
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cruz(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo = []
    for q in pts:
        while len(lo) >= 2 and cruz(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    up = []
    for q in reversed(pts):
        while len(up) >= 2 and cruz(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def _prim_loft(proj, fk, parte):
    """Proyecta un loft. La proyección es afín: se combina una sola vez la rotación de la
    cámara con la del hueso y cada punto se obtiene sumando los ejes escalados."""
    _, dueno, j, eje, secs = parte[:5]
    nob = (parte[5], parte[6]) if len(parte) > 6 else (0, 0)
    R, pj = fk[j]
    Mv = mmul(proj.Rc, R)
    pv = proj.vista(pj)
    c0 = (Mv[0][0], Mv[1][0], Mv[2][0])
    c1 = (Mv[0][1], Mv[1][1], Mv[2][1])
    c2 = (Mv[0][2], Mv[1][2], Mv[2][2])
    # ejes locales (ancho, grueso, avance) -> columnas de Mv
    ua, ub, us = (c0, c2, c1) if eje == "y" else (c0, c1, c2)
    D, k, cx, cy = proj.D, proj.k, proj.cx, proj.cy
    anillos, cens, zs = [], [], []
    for (s, oa, ob, a, b) in secs:
        qx = pv[0] + oa * ua[0] + ob * ub[0] + s * us[0]
        qy = pv[1] + oa * ua[1] + ob * ub[1] + s * us[1]
        qz = pv[2] + oa * ua[2] + ob * ub[2] + s * us[2]
        d = D - qz
        if d < 0.15:
            d = 0.15
        sc = k / d
        cens.append((cx + qx * sc, cy - qy * sc))
        zs.append(qz)
        pts = []
        for ca, sa in _CS:
            fa, fb = a * ca, b * sa
            d = D - (qz + fa * ua[2] + fb * ub[2])
            if d < 0.15:
                d = 0.15
            sc = k / d
            pts.append((cx + (qx + fa * ua[0] + fb * ub[0]) * sc,
                        cy - (qy + fa * ua[1] + fb * ub[1]) * sc))
        anillos.append(pts)
    polys, mids = [], []
    for i in range(len(secs) - 1):
        polys.append(_hull(anillos[i] + anillos[i + 1]))
        mids.append(((cens[i][0] + cens[i + 1][0]) / 2.0, (cens[i][1] + cens[i + 1][1]) / 2.0))
    return {"t": "l", "polys": polys, "mids": mids,
            "eje": (cens[-1][0] - cens[0][0], cens[-1][1] - cens[0][1]),
            "nob": nob, "z": sum(zs) / len(zs), "dueno": dueno}


def construir_escena(fig, cam, w, h, seleccion=None):
    proj = Proyeccion(fig, cam, w, h)
    fk = fig.fk()
    prims = []
    for parte in fig.partes:
        tipo, dueno = parte[0], parte[1]
        if tipo == "l":
            prims.append(_prim_loft(proj, fk, parte))
        elif tipo == "e":
            _, _, j, off, semi = parte[:5]
            R = fk[j][0]
            pr_ = _elipse(proj, R, semi, FiguraBase.punto(fk, j, off), dueno)
            if len(parte) > 5:
                if parte[5] == "sb":
                    pr_["sb"] = True
                else:
                    pr_["orden"] = -1e3
            prims.append(pr_)
        elif tipo == "b":
            _, _, j, off, r = parte[:5]
            pr_ = _elipse(proj, IDENT, (r, r, r), FiguraBase.punto(fk, j, off),
                          dueno, prof_bias=0.02)
            if len(parte) > 5:
                pr_["orden"] = -1e3      # se pinta antes que todo: solo rellena huecos
            prims.append(pr_)
        else:
            _, _, (ja, oa), ra, (jb, ob), rb = parte
            qa = proj.vista(FiguraBase.punto(fk, ja, oa))
            qb = proj.vista(FiguraBase.punto(fk, jb, ob))
            xa, ya, _da, sa = proj.pantalla(qa)
            xb, yb, _db, sb = proj.pantalla(qb)
            prims.append({"t": "c", "x1": xa, "y1": ya, "r1": ra * sa,
                          "x2": xb, "y2": yb, "r2": rb * sb,
                          "z": (qa[2] + qb[2]) / 2.0, "dueno": dueno})

    agrupar = getattr(fig, "grupo", None)
    if agrupar:
        for q in prims:
            q["grupo"] = agrupar(q["dueno"])

    guias_2d = []
    for g_ in fig.guias:
        ja, oa, jb, ob = g_[:4]
        if len(g_) > 4:
            nw = mvec(fk[g_[4]][0], g_[5])
            nl = _norma(nw)
            if nl < 1e-12 or mvec(proj.Rc, nw)[2] / nl < 0.10:
                continue
        qa = proj.vista(FiguraBase.punto(fk, ja, oa))
        qb = proj.vista(FiguraBase.punto(fk, jb, ob))
        xa, ya, _da, _sa = proj.pantalla(qa)
        xb, yb, _db, _sb = proj.pantalla(qb)
        guias_2d.append((xa, ya, xb, yb, max(qa[2], qb[2]), len(g_) > 6))

    pel = [q for q in prims if q["t"] == "l" and q["dueno"] == "pelvis"]
    if pel:
        zp = pel[0]["z"]
        for q in prims:
            if q["t"] == "l" and q["dueno"].startswith("cadera") and abs(q["z"] - zp) < 0.05:
                q["orden"] = zp - 1e-4
    prims.sort(key=lambda p: p.get("orden", p["z"]))
    if prims:
        z0, z1 = min(p["z"] for p in prims), max(p["z"] for p in prims)
        rango = (z1 - z0) or 1.0
        for p in prims:
            p["prof"] = (p["z"] - z0) / rango
            p["sel"] = (p["dueno"] == seleccion)

    manej = []
    for piv in fig.ORDEN:
        q = proj.vista(fig.ancla_mundo(fk, piv))
        x, y, d, s = proj.pantalla(q)
        manej.append({"pivote": piv, "x": x, "y": y, "z": q[2]})

    raiz = fk[fig.ORDEN[0]][1]
    suelo, sombra, aro_suelo = [], None, None
    if fig.TIENE_SUELO:
        n, paso = fig.GRID_N, 0.25 * fig.K_SUELO
        for i in range(-n, n + 1):
            a = proj.pantalla(proj.vista((i * paso, 0.0, -n * paso)))
            b = proj.pantalla(proj.vista((i * paso, 0.0, n * paso)))
            suelo.append((a[0], a[1], b[0], b[1]))
            a = proj.pantalla(proj.vista((-n * paso, 0.0, i * paso)))
            b = proj.pantalla(proj.vista((n * paso, 0.0, i * paso)))
            suelo.append((a[0], a[1], b[0], b[1]))
        sx, sz, dz = fig.SOMBRA
        sombra = _elipse(proj, IDENT, (sx, 0.001, sz), (raiz[0], 0.0, raiz[2] + dz), "suelo")
        if fig.ARO is not None:
            aro_suelo = _elipse(proj, IDENT, (fig.ARO[0], 0.001, fig.ARO[1]),
                                (raiz[0], 0.0, raiz[2]), "aro")

    return {
        "prims": prims,
        "guias": guias_2d,
        "manej": manej,
        "suelo": suelo,
        "sombra": sombra,
        "aro_suelo": aro_suelo,
        "proj": proj,
    }


def apuntar(fig, cam, w, h, pivote, mx, my):
    """Para arrastrar: devuelve (v, t) en el mundo, donde v es la dirección actual
    pivote→ancla y t la dirección hacia el ratón (con la misma profundidad)."""
    proj = Proyeccion(fig, cam, w, h)
    fk = fig.fk()
    pp = fk[pivote][1]
    anc = fig.ancla_mundo(fk, pivote)
    v_w = [anc[i] - pp[i] for i in range(3)]
    largo = _norma(v_w)
    if largo < 1e-9:
        return None
    pv = proj.vista(pp)
    av = proj.vista(anc)
    d_a = max(proj.D - av[2], 0.15)
    ob = [(mx - proj.cx) * d_a / proj.k, -(my - proj.cy) * d_a / proj.k, av[2]]
    t_v = [ob[0] - pv[0], ob[1] - pv[1], ob[2] - pv[2]]
    nt = _norma(t_v)
    if nt < 1e-9:
        return None
    t_v = [c * largo / nt for c in t_v]
    t_w = mvec(mT(proj.Rc), t_v)
    return v_w, t_w


def ejes_giro(fig, n, fk=None):
    """Ejes de giro de la articulación `n` en el mundo, como (ex, ey, ez, signo).
    ex/ey/ez son los ejes de Flexión (rx), Giro (ry) y Lateral (rz); sumar `d`
    grados a ang[n][k] gira la articulación `signo * d` grados (mano derecha)
    alrededor del eje k. `signo` es -1 en los modelos espejados (mano/pie derechos).
    `fk` permite reutilizar una cinemática ya calculada."""
    if fk is None:
        fk = fig.fk()
    padre = fig.esq[n][0]
    Rp = fk[padre][0] if padre else IDENT
    rx, ry, rz = fig.ang[n]
    M = ESPEJO_X if fig.lado < 0 else IDENT
    R0 = fig.rot0.get(n) or IDENT
    B = mmul(Rp, mmul(M, R0))
    Rz, Rx = rot_z(rz), rot_x(rx)

    def un(v):
        l = _norma(v) or 1.0
        return [c / l for c in v]
    ex = un(mvec(B, mvec(Rz, [1.0, 0.0, 0.0])))
    ey = un(mvec(B, mvec(Rz, mvec(Rx, [0.0, 1.0, 0.0]))))
    ez = un(mvec(B, [0.0, 0.0, 1.0]))
    return ex, ey, ez, (-1.0 if fig.lado < 0 else 1.0)