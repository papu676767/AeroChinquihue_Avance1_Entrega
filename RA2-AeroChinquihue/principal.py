import sys
from PyQt6.QtWidgets import QApplication

from controlador.controlador_aerolinea import controlador_aerolinea
from vista.ventana_principal import ventana_principal
from vista.ventana_acceso import ventana_acceso


def principal():
    app = QApplication(sys.argv)

    acceso = ventana_acceso()
    if acceso.exec() != ventana_acceso.DialogCode.Accepted:
        return

    controlador = controlador_aerolinea()
    destinos = controlador.cargar_destinos()
    aviones = controlador.cargar_aviones()
    vuelos = controlador.cargar_vuelos_demo(destinos, aviones)

    ventana = ventana_principal(
        vuelos,
        usuario=acceso.usuario_autenticado,
        es_admin=acceso.es_admin,
    )
    ventana.cargar_registros()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    principal()
