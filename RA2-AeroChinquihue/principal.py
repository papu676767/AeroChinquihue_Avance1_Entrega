import sys
from PyQt6.QtWidgets import QApplication

from controlador.controlador_aerolinea import controlador_aerolinea
from vista.ventana_principal import ventana_principal


def principal():
    app = QApplication(sys.argv)

    controlador = controlador_aerolinea()
    destinos = controlador.cargar_destinos()
    aviones = controlador.cargar_aviones()
    vuelos = controlador.cargar_vuelos_demo(destinos, aviones)

    ventana = ventana_principal(vuelos)
    ventana = ventana_principal(vuelos)
    ventana.cargar_registros()
    ventana.show()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    principal()