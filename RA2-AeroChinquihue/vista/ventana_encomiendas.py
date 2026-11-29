from PyQt6.QtWidgets import (
    QDialog,
    QLabel,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDoubleSpinBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
)

from modelo.encomienda import encomienda


class ventana_encomiendas(QDialog):
    def __init__(self, destinos, encomiendas):
        super().__init__()

        self.destinos = destinos
        self.encomiendas = encomiendas

        self.setWindowTitle("Gestión de encomiendas")
        self.resize(850, 550)

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Registrar envío desde el aeródromo La Paloma"))

        formulario = QFormLayout()

        self.campo_remitente = QLineEdit()
        self.campo_destinatario = QLineEdit()

        self.combo_destino = QComboBox()
        self.combo_destino.addItems(self.destinos.keys())

        self.campo_peso = QDoubleSpinBox()
        self.campo_peso.setRange(0.1, 1000)
        self.campo_peso.setDecimals(2)
        self.campo_peso.setSuffix(" kg")

        formulario.addRow("Remitente:", self.campo_remitente)
        formulario.addRow("Destinatario:", self.campo_destinatario)
        formulario.addRow("Destino:", self.combo_destino)
        formulario.addRow("Peso:", self.campo_peso)

        self.boton_registrar = QPushButton("Calcular y registrar")
        self.boton_registrar.clicked.connect(self.registrar_encomienda)
        formulario.addRow(self.boton_registrar)

        layout.addLayout(formulario)
        layout.addWidget(QLabel("Encomiendas registradas"))

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "Código",
            "Remitente",
            "Destinatario",
            "Destino",
            "Peso",
            "Precio",
        ])
        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.tabla)

        self.boton_eliminar = QPushButton("Eliminar encomienda seleccionada")
        self.boton_eliminar.clicked.connect(self.eliminar_encomienda)
        layout.addWidget(self.boton_eliminar)

        self.mostrar_encomiendas()

    def registrar_encomienda(self):
        remitente = self.campo_remitente.text().strip()
        destinatario = self.campo_destinatario.text().strip()
        nombre_destino = self.combo_destino.currentText()
        peso = self.campo_peso.value()

        if not remitente or not destinatario:
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Ingresa el nombre del remitente y del destinatario.",
            )
            return

        destino_elegido = self.destinos[nombre_destino]
        precio = destino_elegido.calcular_precio_encomienda(peso)

        numero = max(
            (
                int(envio.codigo.split("-")[1])
                for envio in self.encomiendas
            ),
            default=0,
        ) + 1

        codigo = f"ENC-{numero:03d}"

        nuevo_envio = encomienda(
            codigo,
            remitente,
            destinatario,
            destino_elegido,
            peso,
            precio,
        )

        self.encomiendas.append(nuevo_envio)
        self.mostrar_encomiendas()

        QMessageBox.information(
            self,
            "Encomienda registrada",
            f"Código: {nuevo_envio.codigo}\n"
            f"Precio: ${nuevo_envio.precio:,}",
        )

        self.campo_remitente.clear()
        self.campo_destinatario.clear()
        self.campo_peso.setValue(0.1)

    def mostrar_encomiendas(self):
        self.tabla.setRowCount(len(self.encomiendas))

        for fila, envio in enumerate(self.encomiendas):
            datos = [
                envio.codigo,
                envio.remitente,
                envio.destinatario,
                envio.destino.nombre,
                f"{envio.peso_kg} kg",
                f"${envio.precio:,}",
            ]

            for columna, dato in enumerate(datos):
                celda = QTableWidgetItem(str(dato))
                self.tabla.setItem(fila, columna, celda)

    def eliminar_encomienda(self):
        fila = self.tabla.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Selecciona una encomienda",
                "Selecciona una fila de la tabla primero.",
            )
            return

        codigo = self.tabla.item(fila, 0).text()

        envio = next(
            (
                elemento
                for elemento in self.encomiendas
                if elemento.codigo == codigo
            ),
            None,
        )

        if envio is not None:
            self.encomiendas.remove(envio)
            self.mostrar_encomiendas()