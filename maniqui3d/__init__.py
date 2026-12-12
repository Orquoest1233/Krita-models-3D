"""Maniquí 3D – referencia articulada para posar y pasar al lienzo."""
from krita import DockWidgetFactory, DockWidgetFactoryBase, Krita

from .ui.docker import ManiquiDocker

Krita.instance().addDockWidgetFactory(DockWidgetFactory(
    "maniqui3d_dock",
    DockWidgetFactoryBase.DockRight,
    ManiquiDocker,
))
