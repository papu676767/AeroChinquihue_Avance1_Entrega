"""Estilos compartidos para las ventanas de AeroChinquihue."""


ESTILO_AEROCHINQUIHUE = """
QMainWindow, QDialog {
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #f5edff, stop: 0.52 #fcf9ff, stop: 1 #eadcff);
}
QWidget {
    color: #35234a;
    font-family: "Segoe UI", "Arial";
    font-size: 10pt;
}
QLabel { background: transparent; }
QTabWidget::pane {
    background: rgba(255, 255, 255, 100);
    border: 1px solid #decbed;
    border-radius: 10px;
    top: -1px;
}
QTabBar::tab {
    color: #694b83;
    background: #f1e8f8;
    border: 1px solid #decbed;
    border-bottom: 0;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 18px;
    margin-right: 4px;
    font-weight: 600;
}
QTabBar::tab:selected {
    color: #ffffff;
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
        stop: 0 #a45bd4, stop: 1 #6332a8);
}
QTabBar::tab:hover:!selected { background: #e8d7f5; }
QGroupBox {
    background: rgba(255, 255, 255, 150);
    border: 1px solid #decbed;
    border-radius: 12px;
    margin-top: 12px;
    padding-top: 8px;
    font-size: 11pt;
    font-weight: 600;
    color: #654080;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
QLabel#tituloPrincipal {
    color: #49226b;
    font-size: 23pt;
    font-weight: 700;
    padding: 8px 2px 0;
}
QLabel#subtituloPrincipal {
    color: #8b5ab0;
    font-size: 12pt;
    font-weight: 600;
    padding-bottom: 5px;
}
QLineEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #ddc9ed;
    border-radius: 8px;
    min-height: 20px;
    padding: 7px 10px;
    selection-background-color: #a66bd0;
}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus,
QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #a66bd0;
}
QComboBox::drop-down { border: 0; width: 24px; }
QPushButton {
    color: #ffffff;
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #a45bd4, stop: 1 #6332a8);
    border: 0;
    border-radius: 9px;
    min-height: 20px;
    padding: 9px 15px;
    font-weight: 600;
}
QPushButton:hover {
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
        stop: 0 #ba7be2, stop: 1 #7948bb);
}
QPushButton:pressed { background: #512782; }
QTableWidget {
    background: rgba(255, 255, 255, 235);
    alternate-background-color: #f8f2fc;
    border: 1px solid #e2d4ee;
    border-radius: 10px;
    gridline-color: #eee5f4;
    selection-background-color: #ead9f7;
    selection-color: #49226b;
    padding: 4px;
}
QHeaderView::section {
    color: #ffffff;
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
        stop: 0 #a45bd4, stop: 1 #6332a8);
    border: 0;
    padding: 9px 6px;
    font-weight: 600;
}
QTableCornerButton::section { background: #8746bb; border: 0; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator {
    width: 17px; height: 17px;
    border: 1px solid #d1b7e3;
    border-radius: 5px;
    background: #ffffff;
}
QCheckBox::indicator:checked { background: #8746bb; border-color: #8746bb; }
QScrollBar:vertical { background: #f2eaf8; width: 12px; margin: 2px; }
QScrollBar::handle:vertical { background: #c1a0db; border-radius: 5px; min-height: 25px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""


def aplicar_estilo(ventana):
    ventana.setStyleSheet(ESTILO_AEROCHINQUIHUE)
