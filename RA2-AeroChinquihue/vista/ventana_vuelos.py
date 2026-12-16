from PyQt6.QtCore import QDate, QTime
from PyQt6.QtWidgets import (
    QDialog,
    QLabel,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QTimeEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)

from modelo.vuelo import vuelo
from vista.estilos import aplicar_estilo


class ventana_vuelos(QDialog):
    def __init__(self, destinos, aviones, vuelos):
        super().__init__()

        self.destinos = destinos
        self.aviones = aviones
        self.vuelos = vuelos

        self.setWindowTitle("Gestión de vuelos")
        self.resize(850, 550)
        aplicar_estilo(self)

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 24, 26, 24)
        layout.setSpacing(12)
        self.setLayout(layout)

        layout.addWidget(QLabel("Programar un vuelo extraordinario"))

        formulario = QFormLayout()

        self.campo_codigo = QLineEdit()
        self.combo_destino = QComboBox()
        self.combo_destino.addItems(self.destinos.keys())

        self.campo_fecha = QDateEdit()
        self.campo_fecha.setCalendarPopup(True)
        self.campo_fecha.setDate(QDate.currentDate())

        self.campo_horario = QTimeEdit()
        self.campo_horario.setTime(QTime(9, 0))
        self.campo_horario.setDisplayFormat("HH:mm")

        self.combo_avion = QComboBox()
        for avion in self.aviones:
            self.combo_avion.addItem(avion.modelo)

        formulario.addRow("Código del vuelo:", self.campo_codigo)
        formulario.addRow("Destino:", self.combo_destino)
        formulario.addRow("Fecha:", self.campo_fecha)
        formulario.addRow("Horario:", self.campo_horario)
        formulario.addRow("Avión:", self.combo_avion)

        self.boton_crear = QPushButton("Crear vuelo")
        self.boton_crear.clicked.connect(self.crear_vuelo)
        formulario.addRow(self.boton_crear)
        self.boton_actualizar = QPushButton("Actualizar vuelo seleccionado")
        self.boton_actualizar.clicked.connect(self.actualizar_vuelo)
        formulario.addRow(self.boton_actualizar)

        layout.addLayout(formulario)
        layout.addWidget(QLabel("Vuelos programados"))

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "Código",
            "Destino",
            "Fecha",
            "Horario",
            "Avión",
            "Asientos disponibles",
        ])
        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.tabla)

        self.tabla.itemSelectionChanged.connect(self.seleccionar_vuelo)

        self.boton_eliminar = QPushButton("Eliminar vuelo seleccionado")
        self.boton_eliminar.clicked.connect(self.eliminar_vuelo)
        layout.addWidget(self.boton_eliminar)

        self.mostrar_vuelos()

    def crear_vuelo(self):
        codigo = self.campo_codigo.text().strip()

        if not codigo:
            QMessageBox.warning(
                self,
                "Falta el código",
                "Ingresa un código para el vuelo.",
            )
            return

        existe = any(vuelo.codigo == codigo for vuelo in self.vuelos)

        if existe:
            QMessageBox.warning(
                self,
                "Código repetido",
                "Ya existe un vuelo con ese código.",
            )
            return

        nombre_destino = self.combo_destino.currentText()
        destino_elegido = self.destinos[nombre_destino]

        fecha = self.campo_fecha.date().toString("yyyy-MM-dd")
        horario = self.campo_horario.time().toString("HH:mm")
        avion_elegido = self.aviones[self.combo_avion.currentIndex()]

        nuevo_vuelo = vuelo(
            codigo,
            destino_elegido,
            fecha,
            horario,
            avion_elegido,
            [],
        )

        self.vuelos.append(nuevo_vuelo)
        self.mostrar_vuelos()

        QMessageBox.information(
            self,
            "Vuelo creado",
            f"Se agregó el vuelo {codigo} con destino a "
            f"{nombre_destino}.",
        )

        self.campo_codigo.clear()

    def mostrar_vuelos(self):
        self.tabla.setRowCount(len(self.vuelos))

        for fila, vuelo_actual in enumerate(self.vuelos):
            datos = [
                vuelo_actual.codigo,
                vuelo_actual.destino.nombre,
                vuelo_actual.fecha,
                vuelo_actual.horario,
                vuelo_actual.avion.modelo,
                (
                    f"{len(vuelo_actual.asientos_disponibles())} / "
                    f"{vuelo_actual.avion.capacidad_pasajeros}"
                ),
            ]

            for columna, dato in enumerate(datos):
                celda = QTableWidgetItem(str(dato))
                self.tabla.setItem(fila, columna, celda)
    def seleccionar_vuelo(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            return

        codigo = self.tabla.item(fila, 0).text()

        vuelo_actual = next(
            (vuelo for vuelo in self.vuelos if vuelo.codigo == codigo),
            None,
        )

        if vuelo_actual is None:
            return

        self.campo_codigo.setText(vuelo_actual.codigo)
        self.campo_codigo.setReadOnly(True)

        self.combo_destino.setCurrentText(vuelo_actual.destino.nombre)

        fecha = QDate.fromString(vuelo_actual.fecha, "yyyy-MM-dd")
        if fecha.isValid():
            self.campo_fecha.setDate(fecha)

        horario = QTime.fromString(vuelo_actual.horario, "HH:mm")
        if horario.isValid():
            self.campo_horario.setTime(horario)

        self.combo_avion.setCurrentText(vuelo_actual.avion.modelo)

    def actualizar_vuelo(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Selecciona un vuelo",
                "Selecciona una fila de la tabla antes de actualizar.",
            )
            return

        codigo = self.tabla.item(fila, 0).text()

        vuelo_actual = next(
            (vuelo for vuelo in self.vuelos if vuelo.codigo == codigo),
            None,
        )

        if vuelo_actual is None:
            return

        destino_nuevo = self.destinos[self.combo_destino.currentText()]
        avion_nuevo = self.aviones[self.combo_avion.currentIndex()]

        tiene_reservas = len(vuelo_actual.asientos_reservados) > 0

        if tiene_reservas and (
            destino_nuevo != vuelo_actual.destino
            or avion_nuevo != vuelo_actual.avion
        ):
            QMessageBox.warning(
                self,
                "Vuelo con reservas",
                "No cambies el destino ni el avión de un vuelo "
                "que ya tiene asientos reservados.",
            )
            return

        vuelo_actual.destino = destino_nuevo
        vuelo_actual.fecha = self.campo_fecha.date().toString("yyyy-MM-dd")
        vuelo_actual.horario = self.campo_horario.time().toString("HH:mm")
        vuelo_actual.avion = avion_nuevo

        self.mostrar_vuelos()

        QMessageBox.information(
            self,
            "Vuelo actualizado",
            f"Se actualizaron los datos del vuelo {codigo}.",
        )

    def eliminar_vuelo(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Selecciona un vuelo",
                "Selecciona una fila de la tabla antes de eliminar.",
            )
            return

        codigo = self.tabla.item(fila, 0).text()

        vuelo_actual = next(
            (vuelo for vuelo in self.vuelos if vuelo.codigo == codigo),
            None,
        )

        if vuelo_actual is None:
            return

        if vuelo_actual.asientos_reservados:
            QMessageBox.warning(
                self,
                "Vuelo con reservas",
                "No puedes eliminar un vuelo que tiene asientos reservados.",
            )
            return

        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Eliminar el vuelo {codigo}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        self.vuelos.remove(vuelo_actual)
        self.mostrar_vuelos()

        self.campo_codigo.clear()
        self.campo_codigo.setReadOnly(False)
