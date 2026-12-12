"""Álgebra 3D (vectores y matrices 3x3). Sin Qt."""
import math


# ------------------------------------------------------------------ álgebra 3x3
def mmul(a, b):
    return [[a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]
             for j in range(3)] for i in range(3)]


def mvec(m, v):
    return [m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
            m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
            m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2]]


def mT(m):
    return [[m[j][i] for j in range(3)] for i in range(3)]


IDENT = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
ESPEJO_X = [[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


def rot_x(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def rot_y(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def rot_z(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def euler_a_mat(rx, ry, rz):
    """R = Rz · Rx · Ry (grados). El giro (ry) se aplica primero sobre el eje del
    propio hueso, así que nunca mueve la dirección del miembro: solo lo gira."""
    return mmul(rot_z(rz), mmul(rot_x(rx), rot_y(ry)))


def mat_a_euler(m):
    """Inversa de euler_a_mat. Devuelve (rx, ry, rz) en grados."""
    sa = max(-1.0, min(1.0, m[2][1]))
    rx = math.asin(sa)
    if abs(sa) < 0.99999:
        ry = math.atan2(-m[2][0], m[2][2])
        rz = math.atan2(-m[0][1], m[1][1])
    else:
        rz = 0.0
        ry = math.atan2(m[0][2], m[0][0])
    return math.degrees(rx), math.degrees(ry), math.degrees(rz)


def rot_eje(eje, ang):
    """Rotación de `ang` radianes alrededor de un eje unitario (Rodrigues)."""
    x, y, z = eje
    c, s = math.cos(ang), math.sin(ang)
    t = 1.0 - c
    return [[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
            [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
            [t * x * z - s * y, t * y * z + s * x, t * z * z + c]]


def _norma(v):
    return math.hypot(v[0], v[1], v[2])


def _cruz(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def rotacion_minima(v, t):
    """Rotación más corta que lleva la dirección v a la dirección t."""
    nv, nt = _norma(v), _norma(t)
    if nv < 1e-9 or nt < 1e-9:
        return IDENT
    v = [c / nv for c in v]
    t = [c / nt for c in t]
    eje = _cruz(v, t)
    s = _norma(eje)
    c = _dot(v, t)
    if s < 1e-9:
        if c > 0:
            return IDENT
        aux = [1.0, 0.0, 0.0] if abs(v[0]) < 0.9 else [0.0, 1.0, 0.0]
        eje = _cruz(v, aux)
        s = _norma(eje)
        return rot_eje([e / s for e in eje], math.pi)
    return rot_eje([e / s for e in eje], math.atan2(s, c))
