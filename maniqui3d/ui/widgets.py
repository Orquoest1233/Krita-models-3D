"""Controles propios (ignoran la rueda para no mover valores al desplazar)."""
from .qt import (
    Horizontal,
    QComboBox,
    QHBoxLayout,
    QSlider,
    QSpinBox,
    QWidget,
    StrongFocus,
)


class _Slider(QSlider):
    """La rueda solo actúa si el slider tiene el foco (así no se cambia un valor
    por error al desplazar el panel). Doble clic = restablecer."""

    def __init__(self):
        super().__init__(Horizontal)
        self.setFocusPolicy(StrongFocus)
        self.restablecer = None

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()

    def mouseDoubleClickEvent(self, e):
        if self.restablecer is not None:
            self.restablecer()
        else:
            super().mouseDoubleClickEvent(e)


class _Spin(QSpinBox):
    def __init__(self):
        super().__init__()
        self.setFocusPolicy(StrongFocus)

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()


class _Combo(QComboBox):
    def __init__(self):
        super().__init__()
        self.setFocusPolicy(StrongFocus)

    def wheelEvent(self, e):
        if self.hasFocus():
            super().wheelEvent(e)
        else:
            e.ignore()


class _SliderNum(QWidget):
    """Slider + caja numérica sincronizados. Emite cambios solo por acción del usuario."""

    def __init__(self, callback, minimo=-180, maximo=180, sufijo="", defecto=None):
        super().__init__()
        self._cb = callback
        self._defecto = defecto      # número o función que devuelve el valor por defecto
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self.slider = _Slider()
        self.spin = _Spin()
        self.spin.setSuffix(sufijo)
        self.spin.setFixedWidth(64)
        self.poner_rango(minimo, maximo)
        lay.addWidget(self.slider, 1)
        lay.addWidget(self.spin, 0)
        self.slider.valueChanged.connect(self._desde_slider)
        self.spin.valueChanged.connect(self._desde_spin)
        if defecto is not None:
            self.slider.restablecer = self.restablecer
            self.slider.setToolTip("Doble clic: restablecer")

    def restablecer(self):
        v = self._defecto() if callable(self._defecto) else self._defecto
        if v is None:
            return
        v = int(round(max(self.slider.minimum(), min(self.slider.maximum(), v))))
        if v != self.slider.value():
            self.slider.setValue(v)      # dispara el callback una sola vez

    def poner_rango(self, a, b):
        a, b = int(a), int(b)
        if self.slider.minimum() == a and self.slider.maximum() == b:
            return                      # sin cambios: evita trabajo en cada movimiento del ratón
        for w in (self.slider, self.spin):
            w.blockSignals(True)
            w.setRange(a, b)
            w.blockSignals(False)
        # el recorte del rango pudo cambiar el valor sin avisar: deja ambos coherentes
        self.spin.blockSignals(True)
        self.spin.setValue(self.slider.value())
        self.spin.blockSignals(False)

    def poner(self, v):
        """Cambia el valor sin disparar el callback."""
        v = int(round(v))
        for w in (self.slider, self.spin):
            if w.value() == v:
                continue
            w.blockSignals(True)
            w.setValue(v)
            w.blockSignals(False)

    def _desde_slider(self, v):
        self.spin.blockSignals(True)
        self.spin.setValue(v)
        self.spin.blockSignals(False)
        self._cb(v)

    def _desde_spin(self, v):
        self.slider.blockSignals(True)
        self.slider.setValue(v)
        self.slider.blockSignals(False)
        self._cb(v)
