"""Panel de Krita: pestañas, historial, capas y exportación."""
import json
import time
from krita import DockWidget, Krita
from .qt import (
    AlignCenter,
    Fmt_ARGB32,
    Ignored,
    Msg_No,
    Msg_Yes,
    NoFrame,
    Preferred,
    QApplication,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QTimer,
    QVBoxLayout,
    QWidget,
    Vertical,
)
from .vista import COLORES, VistaManiqui
from ..figuras.cuerpo import Figura
from ..figuras.mano import FiguraMano
from ..figuras.pie import FiguraPie
from .widgets import _Combo, _SliderNum, _Spin


NOMBRE_CAPA = "Maniquí 3D"


_TXT_SIN_DOC = "Abre un documento para insertar el maniquí como capa."


# (texto, factor respecto al lienzo; -1 = ancho personalizado en px)
TAMANOS = [
    ("Lienzo completo", 1.0),
    ("75 %", 0.75),
    ("50 %", 0.5),
    ("25 %", 0.25),
    ("Personalizado", -1.0),
]


PX_GRANDE = 25000000      # a partir de aquí se pregunta antes de renderizar


# (clave, etiqueta, mínimo %, máximo %, ayuda)
AJUSTES = [
    ("cabeza", "Cabeza (tamaño)", 50, 250, "Tamaño global de la cabeza"),
    ("cabancho", "Cabeza (ancho)", 50, 150, "Ancho de la cabeza"),
    ("orejas", "Orejas", 0, 200, "0 = sin orejas"),
    ("cuello", "Cuello", 50, 200, "Largo (y algo de grosor) del cuello"),
    ("hombros", "Hombros", 50, 150, "Ancho de hombros"),
    ("busto", "Busto", 0, 200, "0 = plano"),
    ("torso", "Torso (largo)", 30, 150, "Altura del tronco"),
    ("cintura", "Cintura", 50, 150, "Ancho de la cintura"),
    ("caderas", "Caderas", 60, 160, "Ancho de las caderas"),
    ("gluteos", "Glúteos", 0, 200, "Volumen y proyección hacia atrás"),
    ("glutancho", "Glúteos (ancho)", 50, 200, "Ensancha los glúteos de lado a lado"),
    ("glutfondo", "Glúteos (hacia atrás)", 30, 250, "Cuánto sobresalen hacia atrás"),
    ("glutalto", "Glúteos (alto)", 50, 200, "Altura de los glúteos"),
    ("brazos", "Brazos (largo)", 30, 150, "Longitud de los brazos"),
    ("grosorb", "Brazos (grosor)", 50, 150, "Grosor de los brazos"),
    ("manos", "Manos", 50, 180, "Tamaño de las manos"),
    ("piernas", "Piernas (largo)", 30, 150, "Longitud de las piernas"),
    ("grosorp", "Piernas (grosor)", 50, 150, "Grosor de las piernas"),
    ("pies", "Pies", 50, 180, "Tamaño de los pies"),
    ("grosor", "Grosor general", 50, 150, "Grosor de todo el cuerpo"),
    ("chibi", "Estilo chibi", 0, 100, "0 = realista, 100 = chibi"),
    ("varon", "Tronco masculino", 0, 100, "Hombros anchos, cintura recta, sin curvas"),
    ("bruto", "Tronco de bruto", 0, 100, "Pecho, espalda y trapecios enormes"),
    ("musculo", "Músculo (extremidades)", 0, 150, "Volumen de brazos y piernas"),
]


# secciones del panel «Cuerpo»
GRUPOS = [
    ("Cabeza", ["cabeza", "cabancho", "orejas", "cuello"]),
    ("Tronco", ["hombros", "busto", "torso", "cintura", "caderas", "gluteos", "glutancho", "glutfondo", "glutalto"]),
    ("Brazos", ["brazos", "grosorb", "manos"]),
    ("Piernas", ["piernas", "grosorp", "pies"]),
    ("General", ["grosor", "chibi", "varon", "bruto", "musculo"]),
]


# El cuerpo completo usa los ajustes de arriba; la mano y el pie traen los suyos.
Figura.AJUSTES = AJUSTES


Figura.GRUPOS = GRUPOS


# (texto, id, clase)
MODELOS = [
    ("Cuerpo completo", "cuerpo", Figura),
    ("Mano", "mano", FiguraMano),
    ("Pie", "pie", FiguraPie),
]


def _buscar_nodo(nodo, nombre):
    for h in nodo.childNodes():
        if h.name() == nombre:
            return h
        r = _buscar_nodo(h, nombre)
        if r is not None:
            return r
    return None


def _buscar_capa(doc, nombre):
    """Busca la capa por nombre. Usa findChild (rápido) con fallback a recursión."""
    try:
        n = doc.rootNode().findChild(nombre)
        if n is not None:
            return n
    except Exception:
        pass
    return _buscar_nodo(doc.rootNode(), nombre)


class ManiquiDocker(DockWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Maniquí 3D")
        self.fig = Figura()
        self.figs = {self.fig.ID: self.fig}      # un modelo por tipo, se conservan al cambiar
        self._hists, self._cams = {}, {}
        self.vista = VistaManiqui(self.fig)

        raiz = QWidget()
        lay = QVBoxLayout(raiz)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(4)

        self._hist, self._rehacer = [], []     # deshacer / rehacer de la pose
        self._t_cambio = 0.0
        self._tok_msg = 0

        # --- zona fija (visor + vistas): no se desplaza con el panel
        top = QWidget()
        tl = QVBoxLayout(top)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(4)

        # --- modelo (cuerpo completo, mano o pie)
        self.combo_modelo = _Combo()
        for texto, mid, _cls in MODELOS:
            self.combo_modelo.addItem(texto, mid)
        self.combo_modelo.setToolTip("Qué modelo posar: el cuerpo completo o solo una mano o un pie")
        tl.addLayout(self._fila_combo("Modelo", self.combo_modelo))

        # --- visor + ayuda
        tl.addWidget(self.vista, 1)
        ayuda = QLabel("Arrastra un punto para girar · vacío = orbitar · "
                       "botón derecho = mover · rueda = zoom")
        ayuda.setWordWrap(True)
        ayuda.setAlignment(AlignCenter)
        ayuda.setStyleSheet("color: palette(mid); font-size: 8pt;")
        tl.addWidget(ayuda)

        # --- vistas rápidas (cambian según el modelo)
        self.fv = QHBoxLayout()
        self.fv.setSpacing(2)
        self._rellena_vistas()
        tl.addLayout(self.fv)

        # --- interruptores siempre a mano
        ft = QHBoxLayout()
        ft.setSpacing(2)
        self.chk_ctrl = self._interruptor(
            "Puntos", "Muestra u oculta los puntos de control", True)
        self.chk_lim = self._interruptor(
            "Límites", "Limita las articulaciones como un cuerpo real", True)
        self.chk_sim = self._interruptor(
            "Simetría", "Al mover un brazo o una pierna, el otro lado se mueve en espejo", False)
        self.chk_aros = self._interruptor(
            "Aros", "Aros de rotación del punto seleccionado: rojo = Flexión (X), "
            "verde = Giro (Y), azul = Lateral (Z). Arrastra un aro para girar en ese eje; "
            "Shift = ajuste fino", True)
        self.chk_guias = self._interruptor(
            "Guías", "Muestra u oculta la línea naranja y los anillos (también al exportar)", True)
        for b in (self.chk_ctrl, self.chk_aros, self.chk_guias, self.chk_lim, self.chk_sim):
            ft.addWidget(b)
        tl.addLayout(ft)

        # --- pestañas
        self.tabs = QTabWidget()
        self.tabs.addTab(self._pagina_pose(), "Pose")
        self.tabs.addTab(self._pagina_cuerpo(), "Cuerpo")
        self.tabs.addTab(self._pagina_vista(), "Vista")
        inner = QWidget()
        il = QVBoxLayout(inner)
        il.setContentsMargins(0, 0, 0, 0)
        il.addWidget(self.tabs)
        il.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(NoFrame)
        scroll.setWidget(inner)
        scroll.setMinimumHeight(140)

        # el usuario reparte el alto entre visor y controles arrastrando el separador
        self.split = QSplitter(Vertical)
        self.split.setChildrenCollapsible(False)
        self.split.setHandleWidth(7)
        self.split.addWidget(top)
        self.split.addWidget(scroll)
        self.split.setStretchFactor(0, 3)
        self.split.setStretchFactor(1, 2)
        lay.addWidget(self.split, 1)

        # --- salida
        ftm = QHBoxLayout()
        ftm.setSpacing(4)
        etm = QLabel("Tamaño de capa")
        etm.setToolTip("Tamaño con el que se dibuja el maniquí al insertarlo o actualizarlo.\n"
                       "Si es menor que el lienzo, la capa queda centrada.")
        ftm.addWidget(etm, 0)
        self.combo_tam = _Combo()
        self._nombres_tam = []
        for texto, f in TAMANOS:
            self.combo_tam.addItem(texto, f)
            self._nombres_tam.append(texto)
        self.combo_tam.setToolTip("Una capa más pequeña que el lienzo ocupa menos memoria y se "
                                  "dibuja más rápido")
        ftm.addWidget(self.combo_tam, 1)
        self.spin_tam = _Spin()
        self.spin_tam.setRange(16, 16384)
        self.spin_tam.setSuffix(" px")
        self.spin_tam.setToolTip("Ancho de la capa en píxeles (el alto sigue la proporción del lienzo)")
        self.spin_tam.setVisible(False)
        self._tam_editado = False
        ftm.addWidget(self.spin_tam, 0)
        lay.addLayout(ftm)
        self.btn_nueva = QPushButton("Insertar como capa nueva")
        self.btn_nueva.setToolTip("Crea una capa con el maniquí a la resolución del documento")
        self.btn_nueva.setStyleSheet("font-weight: bold; padding: 5px;")
        self.btn_act = QPushButton("Actualizar capa")
        self.btn_act.setToolTip("Vuelve a dibujar el maniquí en la capa «{}» insertada antes, "
                                "con el tamaño elegido"
                                .format(NOMBRE_CAPA))
        self.btn_copiar = QPushButton("Copiar")
        self.btn_copiar.setToolTip("Copia la imagen al portapapeles")
        self.btn_exportar = QPushButton("PNG…")
        self.btn_exportar.setToolTip("Guarda una imagen PNG con el maniquí")
        lay.addWidget(self.btn_nueva)
        fo = QHBoxLayout()
        fo.setSpacing(2)
        for b in (self.btn_act, self.btn_copiar, self.btn_exportar):
            fo.addWidget(b)
        lay.addLayout(fo)
        self.lbl_estado = QLabel("")
        self.lbl_estado.setWordWrap(True)
        self.lbl_estado.setAlignment(AlignCenter)
        self.lbl_estado.setStyleSheet("font-size: 8pt;")
        self.lbl_estado.setMinimumHeight(16)
        lay.addWidget(self.lbl_estado)

        self.setWidget(raiz)

        # --- conexiones
        self.combo_modelo.activated.connect(self._elige_modelo)
        self.combo_pose.activated.connect(self._elige_pose)
        self.combo_prop.activated.connect(self._elige_prop)
        self.combo_color.activated.connect(self._elige_color)
        self.combo_art.currentIndexChanged.connect(self._elige_articulacion)
        self.tabs.currentChanged.connect(self._ajusta_tab)
        self.b_rprop.clicked.connect(lambda: self._elige_prop(self.combo_prop.currentIndex()))
        self.chk_ctrl.toggled.connect(self._toggle_ctrl)
        self.chk_lim.toggled.connect(self._toggle_lim)
        self.chk_guias.toggled.connect(self._toggle_guias)
        self.chk_aros.toggled.connect(self._toggle_aros)
        self.chk_sim.toggled.connect(self._toggle_sim)
        self.btn_undo.clicked.connect(self._deshacer)
        self.btn_redo.clicked.connect(self._rehacer_cambio)
        self.b_reset.clicked.connect(self._reiniciar)
        self.b_esp.clicked.connect(self._espejo)
        self.b_guardar.clicked.connect(self._guardar_pose)
        self.b_cargar.clicked.connect(self._cargar_pose)
        self.combo_tam.currentIndexChanged.connect(self._cambia_tam)
        self.spin_tam.valueChanged.connect(self._cambia_spin_tam)
        self.btn_nueva.clicked.connect(lambda: self._insertar(nueva=True))
        self.btn_act.clicked.connect(lambda: self._insertar(nueva=False))
        self.btn_copiar.clicked.connect(self._copiar)
        self.btn_exportar.clicked.connect(self._exportar)
        self.vista.seleccionCambiada.connect(self._selecciono_en_visor)
        self.vista.poseCambiada.connect(self._sync)
        self.vista.inicioCambio.connect(self._guardar_estado)

        try:
            Krita.instance().notifier().imageCreated.connect(self._nuevo_doc)
        except Exception:
            pass

        self._ajusta_tab(0)
        self._actualizar_aspecto()
        self._elige_articulacion()
        self._sync_prop()
        self._botones_hist()

    # ------------------------------------------------------------ construcción de la UI
    def _interruptor(self, texto, ayuda, activo):
        b = QPushButton(texto)
        b.setCheckable(True)
        b.setChecked(activo)
        b.setToolTip(ayuda)
        return b

    @staticmethod
    def _fila_combo(texto, combo):
        f = QHBoxLayout()
        f.setSpacing(6)
        f.addWidget(QLabel(texto), 0)
        f.addWidget(combo, 1)
        return f

    def _pagina_pose(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 6, 4, 4)
        v.setSpacing(4)

        self.combo_pose = _Combo()
        self.combo_pose.addItems(list(self.fig.POSES.keys()))
        self.combo_pose.setToolTip("Pose predefinida")
        self.combo_pose.setCurrentIndex(-1)
        try:
            self.combo_pose.setPlaceholderText("Elegir pose…")
        except Exception:
            pass
        v.addLayout(self._fila_combo("Pose", self.combo_pose))

        self.combo_art = _Combo()
        for n in self.fig.ORDEN:
            self.combo_art.addItem(self.fig.NOMBRES[n], n)
        self.combo_art.setToolTip("Articulación a editar (también puedes tocar su punto)")
        v.addLayout(self._fila_combo("Editar", self.combo_art))

        grid = QGridLayout()
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(2)
        self.sl = []
        for i, texto in enumerate(("Flexión (X)", "Giro (Y)", "Lateral (Z)")):
            etq = QLabel(texto)
            etq.setToolTip("Mismo color que su aro en el visor")
            r_, g_, b_ = self.vista.COL_EJE[i]
            etq.setStyleSheet("border-left: 3px solid rgb(%d,%d,%d); padding-left: 3px;" % (r_, g_, b_))
            grid.addWidget(etq, i, 0)
            s = _SliderNum(lambda val, k=i: self._cambia_angulo(k, val), sufijo="°", defecto=0)
            grid.addWidget(s, i, 1)
            self.sl.append(s)
        self.lbl_altura = QLabel(self.fig.ETIQ_ALTURA)
        grid.addWidget(self.lbl_altura, 3, 0)
        self.sl_altura = _SliderNum(self._cambia_altura, -80, 40, " %", defecto=0)
        grid.addWidget(self.sl_altura, 3, 1)
        grid.setColumnStretch(1, 1)
        v.addLayout(grid)

        fh = QHBoxLayout()
        fh.setSpacing(2)
        self.btn_undo = QPushButton("↶ Deshacer")
        self.btn_undo.setToolTip("Deshace el último cambio de pose o proporciones")
        self.btn_redo = QPushButton("↷ Rehacer")
        fh.addWidget(self.btn_undo)
        fh.addWidget(self.btn_redo)
        v.addLayout(fh)

        fb = QHBoxLayout()
        fb.setSpacing(2)
        self.b_reset = QPushButton("Reiniciar pose")
        self.b_esp = QPushButton("Espejo")
        self.b_esp.setToolTip("Intercambia izquierda y derecha")
        fb.addWidget(self.b_reset)
        fb.addWidget(self.b_esp)
        v.addLayout(fb)

        fg = QHBoxLayout()
        fg.setSpacing(2)
        self.b_guardar = QPushButton("Guardar pose…")
        self.b_guardar.setToolTip("Guarda la pose actual en un archivo JSON")
        self.b_cargar = QPushButton("Cargar pose…")
        self.b_cargar.setToolTip("Carga una pose guardada desde un archivo JSON")
        fg.addWidget(self.b_guardar)
        fg.addWidget(self.b_cargar)
        v.addLayout(fg)
        v.addStretch(1)
        return w

    def _pagina_cuerpo(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 6, 4, 4)
        v.setSpacing(4)

        self.combo_prop = _Combo()
        self.combo_prop.addItems(list(self.fig.PROPORCIONES.keys()))
        self.combo_prop.setToolTip("Tipo de cuerpo: fija todas las proporciones de golpe")
        self.combo_prop.setCurrentIndex(0)
        v.addLayout(self._fila_combo("Tipo", self.combo_prop))

        self.cont_prop = QVBoxLayout()
        self.cont_prop.setContentsMargins(0, 0, 0, 0)
        v.addLayout(self.cont_prop)
        self._construye_sliders_prop()

        self.b_rprop = QPushButton("Restablecer proporciones")
        self.b_rprop.setToolTip("Vuelve a los valores del tipo de cuerpo elegido arriba")
        v.addWidget(self.b_rprop)
        v.addStretch(1)
        return w

    def _construye_sliders_prop(self):
        """(Re)crea los sliders de proporciones del modelo actual."""
        while self.cont_prop.count():
            it = self.cont_prop.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        caja = QWidget()
        info = {a[0]: a for a in self.fig.AJUSTES}
        grid = QGridLayout(caja)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(2)
        self.sl_prop = {}
        fila = 0
        for titulo, claves in self.fig.GRUPOS:
            cab = QLabel("<b>{}</b>".format(titulo))
            cab.setStyleSheet("margin-top: 4px;")
            grid.addWidget(cab, fila, 0, 1, 2)
            fila += 1
            for clave in claves:
                _c, texto, vmin, vmax, ayuda_ = info[clave]
                et = QLabel(texto)
                et.setToolTip(ayuda_)
                grid.addWidget(et, fila, 0)
                s = _SliderNum(lambda val, c=clave: self._cambia_prop(c, val), vmin, vmax,
                               " %", defecto=lambda c=clave: self._defecto_prop(c))
                s.slider.setToolTip(ayuda_ + "\nDoble clic: restablecer")
                grid.addWidget(s, fila, 1)
                self.sl_prop[clave] = s
                fila += 1
        grid.setColumnStretch(1, 1)
        self.cont_prop.addWidget(caja)

    def _rellena_vistas(self):
        while self.fv.count():
            it = self.fv.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        for texto, yaw, pitch in self.fig.VISTAS:
            b = QPushButton(texto)
            b.clicked.connect(lambda _=False, y=yaw, p=pitch: self._ir_vista(y, p))
            self.fv.addWidget(b)
        bc = QPushButton("Centrar")
        bc.setToolTip("Restablece zoom y desplazamiento")
        bc.clicked.connect(self._centrar)
        self.fv.addWidget(bc)

    def _elige_modelo(self, i):
        self._cambia_modelo(self.combo_modelo.itemData(i))

    def _cambia_modelo(self, mid):
        """Cambia entre cuerpo, mano y pie. Cada modelo conserva su pose, su cámara
        y su historial de deshacer."""
        clases = {m[1]: m[2] for m in MODELOS}
        if mid not in clases:
            return
        i = self.combo_modelo.findData(mid)
        if i >= 0 and self.combo_modelo.currentIndex() != i:
            self.combo_modelo.setCurrentIndex(i)
        if mid == self.fig.ID:
            return
        cam = self.vista.cam
        self._hists[self.fig.ID] = (self._hist, self._rehacer)
        self._cams[self.fig.ID] = (cam.yaw, cam.pitch, cam.zoom, list(cam.pan))
        if mid not in self.figs:
            self.figs[mid] = clases[mid]()
        self.fig = self.figs[mid]
        self.vista.fig = self.fig
        self._hist, self._rehacer = self._hists.get(mid, ([], []))
        yaw, pitch, zoom, pan = self._cams.get(mid, self.fig.VISTA_DEF + (1.0, [0.0, 0.0]))
        cam.yaw, cam.pitch, cam.zoom, cam.pan = float(yaw), float(pitch), zoom, list(pan)
        self.vista.sel = self.fig.SEL_DEF
        self._rellena_modelo()
        self._sync_prop()
        self._sync()
        self._botones_hist()
        self.vista.refrescar()

    def _rellena_modelo(self):
        """Adapta los controles al modelo actual."""
        f = self.fig
        self.combo_pose.clear()
        self.combo_pose.addItems(list(f.POSES.keys()))
        self.combo_pose.setCurrentIndex(-1)
        self.combo_art.blockSignals(True)
        self.combo_art.clear()
        for n in f.ORDEN:
            self.combo_art.addItem(f.NOMBRES[n], n)
        self.combo_art.setCurrentIndex(self.combo_art.findData(f.SEL_DEF))
        self.combo_art.blockSignals(False)
        self.combo_prop.blockSignals(True)
        self.combo_prop.clear()
        self.combo_prop.addItems(list(f.PROPORCIONES.keys()))
        self.combo_prop.setCurrentIndex(0)
        self.combo_prop.blockSignals(False)
        self._construye_sliders_prop()
        self.tabs.setTabText(1, f.ETIQ_TAB)
        self.lbl_altura.setText(f.ETIQ_ALTURA)
        self.lbl_altura.setVisible(f.TIENE_ALTURA)
        self.sl_altura.setVisible(f.TIENE_ALTURA)
        self.sl_altura.poner_rango(-80, 40 if f.ID == "cuerpo" else 100)
        self.chk_sim.setVisible(f.USA_SIMETRIA)
        self.chk_sim.blockSignals(True)
        self.chk_sim.setChecked(bool(f.simetria))
        self.chk_sim.blockSignals(False)
        if f.ID == "cuerpo":
            self.b_esp.setToolTip("Intercambia izquierda y derecha")
        else:
            self.b_esp.setToolTip("Cambia entre izquierda y derecha conservando la pose")
        self._rellena_vistas()

    def _pagina_vista(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 6, 4, 4)
        v.setSpacing(4)

        self.combo_color = _Combo()
        self.combo_color.addItems(list(COLORES.keys()))
        self.combo_color.setToolTip("Color del maniquí")
        v.addLayout(self._fila_combo("Color", self.combo_color))

        grid = QGridLayout()
        grid.setHorizontalSpacing(6)
        grid.addWidget(QLabel("Perspectiva"), 0, 0)
        self.sl_persp = _SliderNum(self._cambia_persp, 0, 100, " %", defecto=28)
        grid.addWidget(self.sl_persp, 0, 1)
        grid.setColumnStretch(1, 1)
        v.addLayout(grid)
        self.sl_persp.poner(self.vista.cam.persp * 100)
        v.addStretch(1)
        return w

    def _ajusta_tab(self, i):
        """Que el alto del panel lo marque solo la pestaña visible, no la más alta."""
        for j in range(self.tabs.count()):
            self.tabs.widget(j).setSizePolicy(
                QSizePolicy(Preferred, Preferred if j == i else Ignored))
        self.tabs.updateGeometry()

    # ------------------------------------------------------------ historial y avisos
    def _snap(self):
        return json.loads(json.dumps(self.fig.a_dict()))

    def _guardar_estado(self, estado=None):
        """Guarda el estado actual (o el dado) para poder deshacer."""
        estado = estado if estado is not None else self._snap()
        if self._hist and self._hist[-1] == estado:
            return
        self._hist.append(estado)
        del self._hist[:-60]
        self._rehacer = []
        self._botones_hist()

    def _antes(self):
        """Antes de un cambio continuo (slider): un solo paso por gesto."""
        t = time.monotonic()
        if t - self._t_cambio > 0.6:
            self._guardar_estado()
        self._t_cambio = t

    def _botones_hist(self):
        self.btn_undo.setEnabled(bool(self._hist))
        self.btn_redo.setEnabled(bool(self._rehacer))

    def _restaurar(self, estado):
        self.fig.desde_dict(estado)
        self._sync_prop()
        self._sync()
        self.vista.refrescar()
        self._botones_hist()

    def _deshacer(self):
        if not self._hist:
            return
        self._rehacer.append(self._snap())
        self._restaurar(self._hist.pop())
        self._msg("Cambio deshecho")

    def _rehacer_cambio(self):
        if not self._rehacer:
            return
        self._hist.append(self._snap())
        self._restaurar(self._rehacer.pop())
        self._msg("Cambio rehecho")

    def _msg(self, texto, ms=3500):
        """Mensaje breve en la parte baja del panel (ms = 0: se queda)."""
        self._tok_msg += 1
        tok = self._tok_msg
        self.lbl_estado.setText(texto)
        if ms:
            QTimer.singleShot(ms, lambda: self._borra_msg(tok))

    def _borra_msg(self, tok):
        if tok == self._tok_msg:
            self.lbl_estado.setText("")

    def _defecto_prop(self, clave):
        base = dict(self.fig.PROP_BASE, **self.fig.PROPORCIONES.get(self.combo_prop.currentText(), {}))
        return base.get(clave, 1.0) * 100.0

    def _nuevo_doc(self, *_):
        QTimer.singleShot(0, self._actualizar_aspecto)

    # ------------------------------------------------------------ Krita
    def canvasChanged(self, canvas):
        self._actualizar_aspecto()

    def _doc(self):
        try:
            return Krita.instance().activeDocument()
        except Exception:
            return None

    def _actualizar_aspecto(self):
        doc = self._doc()
        tiene = doc is not None
        for b in (self.btn_nueva, self.btn_act, self.btn_copiar, self.btn_exportar):
            b.setEnabled(tiene)
        if doc is not None:
            try:
                self.vista.set_aspecto(doc.width(), doc.height())
            except Exception:
                pass
            if self.lbl_estado.text() == _TXT_SIN_DOC:
                self.lbl_estado.setText("")
            if not self._tam_editado:
                self.spin_tam.blockSignals(True)
                self.spin_tam.setValue(max(16, doc.width() // 2))
                self.spin_tam.blockSignals(False)
        elif not self.lbl_estado.text():
            self._msg(_TXT_SIN_DOC, 0)
        self._actualizar_tamanos()

    # ------------------------------------------------------------ tamaño de la capa
    def _tam_render(self, dw, dh):
        """Tamaño (ancho, alto) con el que se dibuja el maniquí; mantiene la proporción."""
        f = self.combo_tam.currentData()
        if f is None or f <= 0:
            w = max(16, int(self.spin_tam.value()))
            return w, max(1, int(round(w * dh / float(dw))))
        return max(1, int(round(dw * f))), max(1, int(round(dh * f)))

    def _actualizar_tamanos(self):
        """Muestra en cada opción las dimensiones resultantes para el documento activo."""
        doc = self._doc()
        for i, base in enumerate(self._nombres_tam):
            texto = base
            if doc is not None and doc.width() > 0:
                f = self.combo_tam.itemData(i)
                if f is None or f <= 0:
                    w = max(16, int(self.spin_tam.value()))
                    h = max(1, int(round(w * doc.height() / float(doc.width()))))
                else:
                    w = max(1, int(round(doc.width() * f)))
                    h = max(1, int(round(doc.height() * f)))
                texto = "{}  ({} × {})".format(base, w, h)
            self.combo_tam.setItemText(i, texto)

    def _cambia_tam(self, *_):
        f = self.combo_tam.currentData()
        self.spin_tam.setVisible(f is not None and f <= 0)

    def _cambia_spin_tam(self, *_):
        self._tam_editado = True
        self._actualizar_tamanos()

    @staticmethod
    def _limpiar_capa(nodo):
        """Deja la capa transparente para que el nuevo dibujo no se mezcle con el anterior."""
        try:
            b = nodo.bounds()
            bw, bh = b.width(), b.height()
            if bw > 0 and bh > 0:
                nodo.setPixelData(bytes(bw * bh * 4), b.x(), b.y(), bw, bh)
        except Exception:
            pass

    # ------------------------------------------------------------ controles
    def _sel(self):
        return self.vista.sel

    def _sync(self):
        n = self._sel()
        lim = self.fig.limites(n)
        for i in range(3):
            if self.vista.limitar:
                self.sl[i].poner_rango(lim[i][0], lim[i][1])
            else:
                self.sl[i].poner_rango(-180, 180)
            self.sl[i].poner(self.fig.ang[n][i])
        self.sl_altura.poner(self.fig.raiz_y * 100)
        self.vista.etiqueta = self.fig.NOMBRES[n]

    def _elige_articulacion(self, *_):
        n = self.combo_art.currentData()
        if n:
            self.vista.sel = n
            self._sync()
            self.vista.refrescar()

    def _selecciono_en_visor(self, nombre):
        i = self.combo_art.findData(nombre)
        if i >= 0:
            self.combo_art.blockSignals(True)
            self.combo_art.setCurrentIndex(i)
            self.combo_art.blockSignals(False)
        self._sync()

    def _cambia_angulo(self, k, v):
        self._antes()
        n = self._sel()
        self.fig.ang[n][k] = float(v)
        if self.vista.limitar:
            self.fig.limitar(n)
        self.fig.sincronizar_simetria(n, self.vista.limitar)
        self.vista.refrescar()

    def _cambia_altura(self, v):
        self._antes()
        self.fig.raiz_y = v / 100.0
        self.vista.refrescar()

    def _cambia_persp(self, v):
        self.vista.cam.persp = v / 100.0
        self.vista.refrescar()

    def _elige_pose(self, i):
        nombre = self.combo_pose.itemText(i)
        if nombre in self.fig.POSES:
            self._guardar_estado()
            self.fig.aplicar_pose(self.fig.POSES[nombre]())
            self._sync()
            self.vista.refrescar()

    def _elige_prop(self, i):
        nombre = self.combo_prop.itemText(i)
        if nombre in self.fig.PROPORCIONES:
            self._guardar_estado()
            # parte de los valores base para que los ajustes nuevos también se restablezcan
            self.fig.set_prop(**dict(self.fig.PROP_BASE, **self.fig.PROPORCIONES[nombre]))
            self._sync_prop()
            self.vista.refrescar()

    def _cambia_prop(self, clave, v):
        self._antes()
        self.fig.set_prop(**{clave: v / 100.0})
        self.vista.refrescar()

    def _sync_prop(self):
        for clave, s in self.sl_prop.items():
            s.poner(self.fig.prop.get(clave, self.fig.PROP_BASE.get(clave, 1.0)) * 100.0)

    def _elige_color(self, i):
        c = COLORES.get(self.combo_color.itemText(i))
        if c:
            self.vista.base = c
            self.vista.update()

    def _toggle_ctrl(self, v):
        self.vista.mostrar_ctrl = v
        self.vista.refrescar()

    def _toggle_aros(self, v):
        self.vista.ver_aros = v
        self.vista.refrescar()

    def _toggle_guias(self, v):
        self.vista.ver_guias = v
        self.vista.refrescar()

    def _toggle_lim(self, v):
        self.vista.limitar = v
        if v:
            self._guardar_estado()
            self.fig.limitar_todo()
        self._sync()
        self.vista.refrescar()

    def _toggle_sim(self, v):
        self.fig.simetria = v
        if v:
            self._guardar_estado()
            # el lado de la articulación seleccionada sirve de modelo para el otro
            self.fig.igualar_lados(self._sel(), self.vista.limitar)
        self._sync()
        self.vista.refrescar()

    def _ir_vista(self, yaw, pitch):
        self.vista.cam.vista(yaw, pitch)
        self.vista.refrescar()

    def _centrar(self):
        self.vista.cam.centrar()
        self.vista.refrescar()

    def _reiniciar(self):
        self._guardar_estado()
        self.fig.reiniciar()
        self.combo_pose.setCurrentIndex(-1)
        self._sync()
        self.vista.refrescar()

    def _espejo(self):
        self._guardar_estado()
        self.fig.espejo()
        if self.vista.limitar:
            self.fig.limitar_todo()
        self._sync()
        self.vista.refrescar()

    def _guardar_pose(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar pose", "pose.json", "JSON (*.json)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.fig.a_dict(), f, indent=2)
            self._msg("Pose guardada")
        except Exception as e:
            QMessageBox.warning(self, "Maniquí 3D",
                                "No se pudo guardar la pose:\n{}".format(e))

    def _cargar_pose(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Cargar pose", "", "JSON (*.json)")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            # una pose de mano o de pie cambia al modelo correspondiente
            mid = data.get("modelo", "cuerpo") if isinstance(data, dict) else "cuerpo"
            if mid not in self.figs and mid not in {m[1] for m in MODELOS}:
                raise ValueError("modelo desconocido: {!r}".format(mid))
            modelo_previo = self.fig.ID
            if mid != self.fig.ID:
                self._cambia_modelo(mid)
            antes = self._snap()
            if not self.fig.desde_dict(data):
                if modelo_previo != self.fig.ID:
                    self._cambia_modelo(modelo_previo)
                raise ValueError("el archivo no contiene una pose válida")
            if self.vista.limitar:
                self.fig.limitar_todo()
            self._guardar_estado(antes)
            self.combo_pose.setCurrentIndex(-1)
            self._sync_prop()
            self._sync()
            self.vista.refrescar()
        except Exception as e:
            QMessageBox.warning(self, "Maniquí 3D",
                                "No se pudo cargar la pose:\n{}".format(e))

    # ------------------------------------------------------------ salida
    def _aviso(self, texto):
        QMessageBox.warning(self, "Maniquí 3D", texto)

    def _bytes_imagen(self, w, h):
        img = self.vista.render_imagen(w, h)
        ptr = img.constBits()
        n = img.bytesPerLine() * h
        try:
            ptr.setsize(n)
        except AttributeError:
            pass
        try:
            return bytes(ptr)
        except TypeError:
            return ptr.asstring(n)

    def _insertar(self, nueva):
        doc = self._doc()
        if doc is None:
            self._aviso("Abre o crea un documento primero.")
            return
        if doc.colorModel() != "RGBA" or doc.colorDepth() != "U8":
            self._aviso("De momento solo funciona con documentos RGBA de 8 bits por canal.")
            return
        dw, dh = doc.width(), doc.height()
        w, h = self._tam_render(dw, dh)
        x0, y0 = (dw - w) // 2, (dh - h) // 2      # centrada en el lienzo
        if w * h > PX_GRANDE:
            r = QMessageBox.question(
                self, "Maniquí 3D",
                "La capa sería muy grande ({} x {} px). Renderizar puede tardar "
                "y usar mucha memoria.\n\nPuedes elegir un tamaño menor en «Tamaño de capa».\n\n"
                "¿Continuar?".format(w, h),
                Msg_Yes | Msg_No, Msg_No)
            if r != Msg_Yes:
                return
        datos = self._bytes_imagen(w, h)

        nodo = None if nueva else _buscar_capa(doc, NOMBRE_CAPA)
        if nodo is not None and nodo.type() != "paintlayer":
            nodo = None
        creada = nodo is None
        if nodo is None:
            activo = doc.activeNode()
            nodo = doc.createNode(NOMBRE_CAPA, "paintlayer")
            padre = activo.parentNode() if activo is not None else None
            if padre is None:
                padre = doc.rootNode()
            padre.addChildNode(nodo, activo)

        try:
            doc.beginUndoGroup()
        except Exception:
            pass
        try:
            if not creada:
                self._limpiar_capa(nodo)
            nodo.setPixelData(datos, x0, y0, w, h)
        finally:
            try:
                doc.endUndoGroup()
            except Exception:
                pass
        doc.refreshProjection()
        self._msg("Capa «{}» {} ({} × {} px)".format(
            NOMBRE_CAPA, "insertada" if creada else "actualizada", w, h))

    def _tam_exportacion(self, largo=1400):
        """(ancho, alto) con el lado mayor = `largo` y la proporción del lienzo."""
        asp = self.vista.aspecto
        if asp[0] >= asp[1]:
            return largo, max(1, int(round(largo * asp[1] / float(asp[0]))))
        return max(1, int(round(largo * asp[0] / float(asp[1])))), largo

    def _copiar(self):
        w, h = self._tam_exportacion()
        img = self.vista.render_imagen(w, h)
        QApplication.clipboard().setImage(img)
        self._msg("Imagen copiada al portapapeles")

    def _exportar(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar maniquí", "maniqui.png", "PNG (*.png)")
        if not path:
            return
        w, h = self._tam_exportacion()
        img = self.vista.render_imagen(w, h)
        try:
            if not img.save(path):
                self._aviso("No se pudo guardar el PNG.")
            else:
                self._msg("PNG guardado")
        except Exception as e:
            self._aviso("No se pudo guardar el PNG:\n{}".format(e))