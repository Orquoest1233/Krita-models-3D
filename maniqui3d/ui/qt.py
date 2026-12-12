"""Compatibilidad PyQt5 / PyQt6: el resto del plugin importa todo de aquí."""
try:
    from PyQt5.QtCore import Qt, QPointF, pyqtSignal, QTimer
    from PyQt5.QtGui import (
        QPainter, QColor, QPen, QBrush, QPolygonF, QRadialGradient,
        QLinearGradient, QImage,
    )
    from PyQt5.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
        QComboBox, QSlider, QSpinBox, QCheckBox, QScrollArea, QSizePolicy,
        QMessageBox, QApplication, QFrame, QFileDialog, QTabWidget, QSplitter,
    )
    QT = 5
    LeftButton, MiddleButton, RightButton = Qt.LeftButton, Qt.MiddleButton, Qt.RightButton
    Antialiasing = QPainter.Antialiasing
    NoPen, DashLine, NoBrush = Qt.NoPen, Qt.DashLine, Qt.NoBrush
    Fmt_ARGB32 = QImage.Format_ARGB32
    Fmt_ARGB32_Pre = QImage.Format_ARGB32_Premultiplied
    Horizontal, Vertical = Qt.Horizontal, Qt.Vertical
    Expanding, Minimum = QSizePolicy.Expanding, QSizePolicy.Minimum
    NoFrame = QFrame.NoFrame
    AlignCenter = Qt.AlignCenter
    Msg_Yes, Msg_No = QMessageBox.Yes, QMessageBox.No
    Ignored, Preferred = QSizePolicy.Ignored, QSizePolicy.Preferred
    StrongFocus = Qt.StrongFocus
    Cur_Mano, Cur_Agarrada, Cur_Mover = Qt.PointingHandCursor, Qt.ClosedHandCursor, Qt.SizeAllCursor
    ShiftMod = Qt.ShiftModifier
except ImportError:
    from PyQt6.QtCore import Qt, QPointF, pyqtSignal, QTimer
    from PyQt6.QtGui import (
        QPainter, QColor, QPen, QBrush, QPolygonF, QRadialGradient,
        QLinearGradient, QImage,
    )
    from PyQt6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
        QComboBox, QSlider, QSpinBox, QCheckBox, QScrollArea, QSizePolicy,
        QMessageBox, QApplication, QFrame, QFileDialog, QTabWidget, QSplitter,
    )
    QT = 6
    LeftButton = Qt.MouseButton.LeftButton
    MiddleButton = Qt.MouseButton.MiddleButton
    RightButton = Qt.MouseButton.RightButton
    Antialiasing = QPainter.RenderHint.Antialiasing
    NoPen, DashLine = Qt.PenStyle.NoPen, Qt.PenStyle.DashLine
    NoBrush = Qt.BrushStyle.NoBrush
    Fmt_ARGB32 = QImage.Format.Format_ARGB32
    Fmt_ARGB32_Pre = QImage.Format.Format_ARGB32_Premultiplied
    Horizontal, Vertical = Qt.Orientation.Horizontal, Qt.Orientation.Vertical
    Expanding, Minimum = QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum
    NoFrame = QFrame.Shape.NoFrame
    AlignCenter = Qt.AlignmentFlag.AlignCenter
    Msg_Yes, Msg_No = QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No
    Ignored, Preferred = QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred
    StrongFocus = Qt.FocusPolicy.StrongFocus
    Cur_Mano = Qt.CursorShape.PointingHandCursor
    Cur_Agarrada = Qt.CursorShape.ClosedHandCursor
    Cur_Mover = Qt.CursorShape.SizeAllCursor
    ShiftMod = Qt.KeyboardModifier.ShiftModifier


def xy(event):
    """Posición del evento como (x, y) float, en PyQt5 y PyQt6."""
    try:
        p = event.position()
        return p.x(), p.y()
    except AttributeError:
        return float(event.x()), float(event.y())