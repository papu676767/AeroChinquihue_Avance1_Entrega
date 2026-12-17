import json
from datetime import date, timedelta
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QWidget,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QPushButton,
    QMessageBox,
    QCheckBox,
    QDialog,
    QAbstractItemView,
    QTabWidget,
)
from modelo.pasajero import pasajero
from modelo.reserva import reserva
from modelo.pago import pago
from vista.ventana_encomiendas import ventana_encomiendas
from vista.ventana_vuelos import ventana_vuelos
from vista.estilos import aplicar_estilo
from modelo.vuelo import vuelo
from modelo.encomienda import encomienda


class ventana_principal(QMainWindow):
    def __init__(self, vuelos, usuario="", es_admin=False):
        super().__init__()
        self.vuelos = vuelos
        self.usuario = (usuario or "").casefold()
        self.es_admin = es_admin
        self.encomiendas = []
        self.destinos = {
            vuelo.destino.nombre: vuelo.destino
            for vuelo in vuelos
        }
        self.aviones = list({
            vuelo.avion.modelo: vuelo.avion
            for vuelo in vuelos
        }.values())
        self.reservas = []
        self.pasajeros = {}
        self.pagos = []
        self.setWindowTitle("AeroChinquihue")
        self.resize(1650, 940)
        self.setMinimumSize(1400, 780)
        aplicar_estilo(self)

        contenido = QWidget()
        self.setCentralWidget(contenido)

        layout = QVBoxLayout()
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)
        contenido.setLayout(layout)

        titulo = QLabel("Sistema de gestión AeroChinquihue")
        titulo.setObjectName("tituloPrincipal")
        subtitulo = QLabel("Panel de vuelos y reservas")
        subtitulo.setObjectName("subtituloPrincipal")

        layout.addWidget(titulo)
        layout.addWidget(subtitulo)
        self.paginas = QTabWidget()
        self.paginas.setDocumentMode(True)
        layout.addWidget(self.paginas, 1)

        pagina_vuelos = QWidget()
        pagina_vuelos_layout = QVBoxLayout(pagina_vuelos)
        pagina_vuelos_layout.setContentsMargins(14, 14, 14, 14)
        self.paginas.addTab(pagina_vuelos, "Vuelos")

        self.boton_encomiendas = QPushButton("Gestionar encomiendas")
        self.boton_encomiendas.clicked.connect(self.abrir_encomiendas)
        self.boton_vuelos = QPushButton("Gestionar vuelos")
        self.boton_vuelos.clicked.connect(self.abrir_gestion_vuelos)
        self.boton_vuelos.setEnabled(self.es_admin)
        if not self.es_admin:
            self.boton_vuelos.setToolTip("Solo el administrador puede gestionar vuelos.")
        panel_gestion = QGroupBox("Gestión")
        acciones = QHBoxLayout(panel_gestion)
        acciones.setContentsMargins(12, 18, 12, 10)
        acciones.setSpacing(10)
        acciones.addWidget(self.boton_encomiendas)
        acciones.addWidget(self.boton_vuelos)

        panel_vuelos = QGroupBox("Vuelos disponibles")
        panel_vuelos_layout = QVBoxLayout(panel_vuelos)
        panel_vuelos_layout.setContentsMargins(12, 18, 12, 12)
        panel_vuelos_layout.setSpacing(8)
        pagina_vuelos_layout.addWidget(panel_vuelos)

        self.tabla_vuelos = QTableWidget()
        self.tabla_vuelos.setColumnCount(6)
        self.tabla_vuelos.setHorizontalHeaderLabels([
            "Código",
            "Destino",
            "Fecha",
            "Horario",
            "Avión",
            "Asientos disponibles",
        ])

        self.tabla_vuelos.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )
        for columna, ancho in enumerate((90, 150, 105, 90, 145, 170)):
            self.tabla_vuelos.setColumnWidth(columna, ancho)
        self.tabla_vuelos.setMinimumHeight(280)
        self.tabla_vuelos.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.tabla_vuelos.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla_vuelos.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        panel_vuelos_layout.addWidget(self.tabla_vuelos)

        panel_reservas = QGroupBox("Reservas registradas")
        panel_reservas_layout = QVBoxLayout(panel_reservas)
        panel_reservas_layout.setContentsMargins(12, 18, 12, 12)
        panel_reservas_layout.setSpacing(8)
        pagina_reservas = QWidget()
        pagina_reservas_layout = QVBoxLayout(pagina_reservas)
        pagina_reservas_layout.setContentsMargins(14, 14, 14, 14)
        pagina_reservas_layout.addWidget(panel_reservas)
        self.paginas.addTab(pagina_reservas, "Reservas")

        self.tabla_reservas = QTableWidget()
        self.tabla_reservas.setColumnCount(7)
        self.tabla_reservas.setHorizontalHeaderLabels([
            "Código",
            "RUT",
            "Pasajero",
            "Destino",
            "Vuelo",
            "Asiento",
            "Estado",
        ])

        self.tabla_reservas.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )
        for columna, ancho in enumerate((95, 120, 165, 135, 90, 90, 165)):
            self.tabla_reservas.setColumnWidth(columna, ancho)
        self.tabla_reservas.setMinimumHeight(280)
        self.tabla_reservas.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.tabla_reservas.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla_reservas.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        panel_reservas_layout.addWidget(self.tabla_reservas)

        self.boton_cancelar = QPushButton("Cancelar reserva seleccionada")
        self.boton_cancelar.clicked.connect(self.cancelar_reserva)
        panel_reservas_layout.addWidget(self.boton_cancelar)

        pagina_nueva_reserva = QWidget()
        pagina_nueva_reserva_layout = QVBoxLayout(pagina_nueva_reserva)
        pagina_nueva_reserva_layout.setContentsMargins(14, 14, 14, 14)
        panel_reserva_nueva = QGroupBox("Nueva reserva")
        panel_reserva_nueva_layout = QVBoxLayout(panel_reserva_nueva)
        panel_reserva_nueva_layout.setContentsMargins(14, 22, 14, 14)
        panel_reserva_nueva_layout.setSpacing(10)
        pagina_nueva_reserva_layout.addWidget(panel_reserva_nueva)
        self.paginas.addTab(pagina_nueva_reserva, "Nueva reserva")

        formulario = QFormLayout()
        formulario.setHorizontalSpacing(12)
        formulario.setVerticalSpacing(12)

        self.campo_rut = QLineEdit()
        self.campo_nombre = QLineEdit()
        self.campo_telefono = QLineEdit()

        self.combo_vuelo = QComboBox()
        self.combo_asiento = QComboBox()
        self.combo_medio_pago = QComboBox()
        self.combo_medio_pago.addItems([
            "Efectivo",
            "Tarjeta",
            "Transferencia",
        ])

        self.check_emergencia = QCheckBox(
            "Pasajero de personal de emergencia"
        )


        for vuelo in vuelos:
            texto = f"{vuelo.codigo} - {vuelo.destino.nombre}"
            self.combo_vuelo.addItem(texto, vuelo.codigo)

        formulario.addRow("RUT del pasajero:", self.campo_rut)
        formulario.addRow("Nombre:", self.campo_nombre)
        formulario.addRow("Telefono:", self.campo_telefono)
        formulario.addRow("Vuelo:", self.combo_vuelo)
        formulario.addRow("Asiento:", self.combo_asiento)
        formulario.addRow("medio de pago:", self.combo_medio_pago)
        formulario.addRow("Exención:", self.check_emergencia)

        self.boton_reservar = QPushButton("Continuar reserva")
        self.boton_reservar.clicked.connect(self.registrar_reserva)
        formulario.addRow(self.boton_reservar)

        panel_reserva_nueva_layout.addLayout(formulario)
        self.combo_vuelo.currentIndexChanged.connect(self.actualizar_asientos)

        panel_resumen = QGroupBox("Resumen")
        panel_resumen_layout = QVBoxLayout(panel_resumen)
        panel_resumen_layout.setContentsMargins(12, 18, 12, 10)
        self.boton_resumen = QPushButton("Resumen de ventas del día")
        self.boton_resumen.clicked.connect(self.mostrar_resumen_diario)
        panel_resumen_layout.addWidget(self.boton_resumen)
        pagina_resumen = QWidget()
        pagina_resumen_layout = QVBoxLayout(pagina_resumen)
        pagina_resumen_layout.setContentsMargins(14, 14, 14, 14)
        pagina_resumen_layout.addWidget(panel_resumen)
        pagina_resumen_layout.addStretch(1)
        if self.es_admin:
            self.paginas.addTab(pagina_resumen, "Resumen")

        pagina_gestion = QWidget()
        pagina_gestion_layout = QVBoxLayout(pagina_gestion)
        pagina_gestion_layout.setContentsMargins(14, 14, 14, 14)
        pagina_gestion_layout.addWidget(panel_gestion)
        pagina_gestion_layout.addStretch(1)
        if self.es_admin:
            self.paginas.addTab(pagina_gestion, "Gestión")
        self.mostrar_vuelos(vuelos)
        self.mostrar_reservas()
        self.actualizar_asientos()

    def actualizar_asientos(self):
        codigo_vuelo = self.combo_vuelo.currentData()
        vuelo_elegido = next(
            (item for item in self.vuelos if item.codigo == codigo_vuelo), None
        )
        self.combo_asiento.clear()
        if vuelo_elegido:
            self.combo_asiento.addItems(vuelo_elegido.asientos_disponibles())

    def mostrar_vuelos(self, vuelos):
        self.tabla_vuelos.setRowCount(len(vuelos))

        for fila, vuelo in enumerate(vuelos):
            datos = [
                vuelo.codigo,
                vuelo.destino.nombre,
                vuelo.fecha,
                vuelo.horario,
                vuelo.avion.modelo,
                f"{len(vuelo.asientos_disponibles())} / "
                f"{vuelo.avion.capacidad_pasajeros}",
            ]

            for columna, dato in enumerate(datos):
                celda = QTableWidgetItem(str(dato))
                self.tabla_vuelos.setItem(fila, columna, celda)

    def mostrar_reservas(self):
        self.tabla_reservas.setRowCount(len(self.reservas))

        for fila, reserva_actual in enumerate(self.reservas):
            datos = [
                reserva_actual.codigo,
                reserva_actual.pasajero.rut,
                reserva_actual.pasajero.nombre,
                reserva_actual.vuelo.destino.nombre,
                reserva_actual.vuelo.codigo,
                reserva_actual.asiento,
                reserva_actual.estado,
            ]

            for columna, dato in enumerate(datos):
                celda = QTableWidgetItem(str(dato))
                self.tabla_reservas.setItem(fila, columna, celda)                

    def registrar_reserva(self):
        rut = self.campo_rut.text().strip()
        nombre = self.campo_nombre.text().strip()
        telefono = self.campo_telefono.text().strip()

        if not rut or not nombre:
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Debes ingresar el RUT y el nombre del pasajero.",
            )
            return

        codigo_vuelo = self.combo_vuelo.currentData()

        vuelo_elegido = next(
            (vuelo for vuelo in self.vuelos if vuelo.codigo == codigo_vuelo),
            None,
        )

        if vuelo_elegido is None:
            QMessageBox.warning(self, "Error", "Selecciona un vuelo.")
            return

        asientos_libres = vuelo_elegido.asientos_disponibles()

        if not asientos_libres:
            QMessageBox.warning(
                self,
                "Vuelo completo",
                "Ese vuelo no tiene asientos disponibles.",
            )
            return

        rut = rut.strip()
        pasajero_actual = self.pasajeros.get(rut)

        if pasajero_actual is None:
            pasajero_actual = pasajero(rut, nombre, telefono)

        asiento = self.combo_asiento.currentText()
        if not asiento or asiento not in asientos_libres:
            QMessageBox.warning(self, "Asiento no disponible", "Selecciona un asiento libre.")
            self.actualizar_asientos()
            return

        precio = vuelo_elegido.destino.precio_pasaje

        vuelos_de_cuenta = sum(
            1
            for reserva_actual in self.reservas
            if self.usuario
            and reserva_actual.cuenta_usuario == self.usuario
            and reserva_actual.estado != "Cancelada"
        )
        descuento_frecuente = vuelos_de_cuenta > 10
        if descuento_frecuente:
            precio = round(precio * 0.9)

        es_emergencia = self.check_emergencia.isChecked()

        if es_emergencia:
            precio = 0

        respuesta = QMessageBox.question(
            self,
            "Confirmar reserva",
            f"Pasajero: {nombre}\n"
            f"Destino: {vuelo_elegido.destino.nombre}\n"
            f"Precio final: ${precio:,}\n\n"
            "¿Confirmas la reserva?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        vuelo_elegido.reservar_asiento(asiento)

        pasajero_actual.nombre = nombre
        pasajero_actual.telefono = telefono
        pasajero_actual.vuelos_realizados += 1
        self.pasajeros[rut] = pasajero_actual

        codigo_reserva = f"RES-{len(self.reservas) + 1:03d}"

        if es_emergencia:
            estado = "Exenta por emergencia"
        elif precio == 0:
            estado = "Bonificada"
        else:
            estado = "Pagada"

        nueva_reserva = reserva(
            codigo_reserva,
            pasajero_actual,
            vuelo_elegido,
            asiento,
            precio,
            estado,
            self.usuario,
        )

        self.reservas.append(nueva_reserva)

        if precio > 0:
            codigo_pago = f"PAG-{len(self.pagos) + 1:03d}"
            nuevo_pago = pago(
                codigo_pago,
                precio,
                self.combo_medio_pago.currentText(),
            )
            self.pagos.append(nuevo_pago)

        mensaje_reserva = (
            f"Código: {nueva_reserva.codigo}\n"
            f"Pasajero: {pasajero_actual.nombre}\n"
            f"Asiento: {asiento}\n"
            f"Total: ${nueva_reserva.precio_final:,}\n"
            f"Estado: {nueva_reserva.estado}"
        )
        if descuento_frecuente:
            mensaje_reserva += (
                "\n\nDescuento del 10% aplicado al haber realizado "
                "más de 10 vuelos."
            )

        QMessageBox.information(
            self,
            "Reserva registrada",
            mensaje_reserva,
        )

        self.mostrar_vuelos(self.vuelos)
        self.mostrar_reservas()

        self.campo_rut.clear()
        self.campo_nombre.clear()
        self.campo_telefono.clear()
        self.check_emergencia.setChecked(False)    
        self.actualizar_asientos()

    def mostrar_resumen_diario(self):
        if not self.es_admin:
            QMessageBox.warning(
                self,
                "Acceso restringido",
                "Solo el administrador puede revisar el resumen diario.",
            )
            return

        from datetime import date

        hoy = date.today().isoformat()
        ventas = [
            reserva_actual for reserva_actual in self.reservas
            if reserva_actual.vuelo.fecha == hoy
            and reserva_actual.estado == "Pagada"
        ]
        dialogo = QDialog(self)
        dialogo.setWindowTitle(f"Resumen de ventas - {hoy}")
        dialogo.resize(650, 360)
        layout = QVBoxLayout(dialogo)
        total = sum(item.precio_final for item in ventas)
        vuelos_en_servicio = [item for item in self.vuelos if item.fecha == hoy]
        layout.addWidget(QLabel(
            f"Ventas registradas: {len(ventas)}    Total: ${total:,}\n"
            f"Vuelos en servicio: {len(vuelos_en_servicio)}"
        ))
        tabla = QTableWidget(len(ventas), 5)
        tabla.setHorizontalHeaderLabels(["Reserva", "Pasajero", "Destino", "Vuelo", "Monto"])
        tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        for fila, item in enumerate(ventas):
            valores = [item.codigo, item.pasajero.nombre, item.vuelo.destino.nombre,
                       item.vuelo.codigo, f"${item.precio_final:,}"]
            for columna, valor in enumerate(valores):
                tabla.setItem(fila, columna, QTableWidgetItem(str(valor)))
        layout.addWidget(tabla)
        layout.addWidget(QLabel("Vuelos del día y asientos disponibles"))
        tabla_vuelos = QTableWidget(len(vuelos_en_servicio), 4)
        tabla_vuelos.setHorizontalHeaderLabels(
            ["Vuelo", "Destino", "Horario", "Asientos disponibles"]
        )
        tabla_vuelos.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        for fila, item in enumerate(vuelos_en_servicio):
            valores = [
                item.codigo,
                item.destino.nombre,
                item.horario,
                f"{len(item.asientos_disponibles())} / {item.avion.capacidad_pasajeros}",
            ]
            for columna, valor in enumerate(valores):
                tabla_vuelos.setItem(fila, columna, QTableWidgetItem(str(valor)))
        layout.addWidget(tabla_vuelos)
        dialogo.exec()

    def cancelar_reserva(self):
        fila = self.tabla_reservas.currentRow()

        if fila < 0:
            QMessageBox.warning(
                self,
                "Selecciona una reserva",
                "Haz clic en una reserva de la tabla antes de cancelarla.",
            )
            return

        codigo = self.tabla_reservas.item(fila, 0).text()

        reserva_actual = next(
            (
                reserva
                for reserva in self.reservas
                if reserva.codigo == codigo
            ),
            None,
        )

        if reserva_actual is None or reserva_actual.estado == "Cancelada":
            QMessageBox.warning(
                self,
                "No se puede cancelar",
                "esa reserva no esta activa.",
            )
            return

        if (
            not self.es_admin
            and reserva_actual.cuenta_usuario != self.usuario
        ):
            QMessageBox.warning(
                self,
                "Acceso restringido",
                "Solo puedes cancelar reservas solicitadas desde tu cuenta.",
            )
            return

        respuesta = QMessageBox.question(
            self,
            "Confirmar cancelación",
            f"¿Quieres cancelar la reserva {codigo}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        reserva_actual.vuelo.liberar_asiento(reserva_actual.asiento)
        self.reservas.remove(reserva_actual)

        reserva_actual.pasajero.vuelos_realizados = max(
            0,
            reserva_actual.pasajero.vuelos_realizados - 1,
        )

        self.mostrar_reservas()
        self.mostrar_vuelos(self.vuelos)

    def abrir_encomiendas(self):
        if not self.es_admin:
            QMessageBox.warning(
                self,
                "Acceso restringido",
                "Solo el administrador puede gestionar encomiendas.",
            )
            return

        ventana = ventana_encomiendas(
            self.destinos,
            self.encomiendas,
            self.vuelos,
        )
        ventana.exec()

    def abrir_gestion_vuelos(self):
        if not self.es_admin:
            QMessageBox.warning(
                self,
                "Acceso restringido",
                "Solo el administrador puede gestionar vuelos.",
            )
            return

        ventana = ventana_vuelos(
            self.destinos,
            self.aviones,
            self.vuelos,
        )
        ventana.exec()

        self.mostrar_vuelos(self.vuelos)

        vuelo_seleccionado = self.combo_vuelo.currentData()
        self.combo_vuelo.clear()

        for vuelo in self.vuelos:
            if vuelo.tiene_disponibilidad():
                texto = f"{vuelo.codigo} - {vuelo.destino.nombre}"
                self.combo_vuelo.addItem(texto, vuelo.codigo)

        indice = self.combo_vuelo.findData(vuelo_seleccionado)
        self.combo_vuelo.setCurrentIndex(indice)

    def closeEvent(self, event):
        carpeta_proyecto = Path(__file__).resolve().parents[1]
        carpeta_datos = carpeta_proyecto / "datos"
        carpeta_datos.mkdir(exist_ok=True)

        archivo = carpeta_datos / "registros.json"

        datos = {
            "vuelos": [
                {
                    "codigo": vuelo.codigo,
                    "destino": vuelo.destino.nombre,
                    "fecha": vuelo.fecha,
                    "horario": vuelo.horario,
                    "avion": vuelo.avion.modelo,
                    "asientos_reservados": vuelo.asientos_reservados,
                }
                for vuelo in self.vuelos
            ],
            "pasajeros": [
                {
                    "rut": pasajero_actual.rut,
                    "nombre": pasajero_actual.nombre,
                    "telefono": pasajero_actual.telefono,
                    "vuelos_realizados": pasajero_actual.vuelos_realizados,
                }
                for pasajero_actual in self.pasajeros.values()
            ],
            "reservas": [
                {
                    "codigo": reserva_actual.codigo,
                    "rut_pasajero": reserva_actual.pasajero.rut,
                    "codigo_vuelo": reserva_actual.vuelo.codigo,
                    "asiento": reserva_actual.asiento,
                    "precio_final": reserva_actual.precio_final,
                    "estado": reserva_actual.estado,
                    "cuenta_usuario": reserva_actual.cuenta_usuario,
                }
                for reserva_actual in self.reservas
            ],
            "pagos": [
                {
                    "codigo": pago_actual.codigo,
                    "monto": pago_actual.monto,
                    "medio_pago": pago_actual.medio_pago,
                    "estado": pago_actual.estado,
                }
                for pago_actual in self.pagos
            ],
            "encomiendas": [
                {
                    "codigo": envio.codigo,
                    "remitente": envio.remitente,
                    "destinatario": envio.destinatario,
                    "destino": envio.destino.nombre,
                    "peso_kg": envio.peso_kg,
                    "precio": envio.precio,
                    "fecha_entrega": envio.fecha_entrega,
                    "codigo_vuelo": envio.codigo_vuelo,
                }
                for envio in self.encomiendas
            ],
        }

        archivo.write_text(
            json.dumps(datos, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )

        event.accept()

    def cargar_registros(self):
        carpeta_proyecto = Path(__file__).resolve().parents[1]
        archivo = carpeta_proyecto / "datos" / "registros.json"

        if not archivo.exists():
            return

        try:
            datos = json.loads(archivo.read_text(encoding="utf-8"))
            if not any(datos.get(clave) for clave in ("reservas", "encomiendas", "pagos")):
                fecha_demo = (date.today() + timedelta(days=1)).isoformat()
                for vuelo_guardado in datos.get("vuelos", []):
                    if vuelo_guardado.get("fecha", "") < date.today().isoformat():
                        vuelo_guardado["fecha"] = fecha_demo

            mapa_aviones = {
                avion.modelo: avion
                for avion in self.aviones
            }

            vuelos_guardados = []

            for dato in datos.get("vuelos", []):
                vuelo_guardado = vuelo(
                    dato["codigo"],
                    self.destinos[dato["destino"]],
                    dato["fecha"],
                    dato["horario"],
                    mapa_aviones[dato["avion"]],
                    dato.get("asientos_reservados", []),
                )
                vuelos_guardados.append(vuelo_guardado)

            if vuelos_guardados:
                self.vuelos[:] = vuelos_guardados

            mapa_vuelos = {
                vuelo_actual.codigo: vuelo_actual
                for vuelo_actual in self.vuelos
            }

            self.pasajeros = {
                dato["rut"]: pasajero(
                    dato["rut"],
                    dato["nombre"],
                    dato["telefono"],
                    dato.get("vuelos_realizados", 0),
                )
                for dato in datos.get("pasajeros", [])
            }

            self.reservas = []

            for dato in datos.get("reservas", []):
                if dato.get("estado") == "Cancelada":
                    vuelo_cancelado = mapa_vuelos.get(dato["codigo_vuelo"])
                    if vuelo_cancelado is not None:
                        vuelo_cancelado.liberar_asiento(dato["asiento"])
                    continue

                pasajero_actual = self.pasajeros.get(dato["rut_pasajero"])
                vuelo_actual = mapa_vuelos.get(dato["codigo_vuelo"])

                if pasajero_actual is None or vuelo_actual is None:
                    continue

                reserva_guardada = reserva(
                    dato["codigo"],
                    pasajero_actual,
                    vuelo_actual,
                    dato["asiento"],
                    dato["precio_final"],
                    dato["estado"],
                    dato.get("cuenta_usuario", "").casefold(),
                )
                self.reservas.append(reserva_guardada)

            self.pagos = [
                pago(
                    dato["codigo"],
                    dato["monto"],
                    dato["medio_pago"],
                    dato["estado"],
                )
                for dato in datos.get("pagos", [])
            ]

            self.encomiendas = [
                encomienda(
                    dato["codigo"],
                    dato["remitente"],
                    dato["destinatario"],
                    self.destinos[dato["destino"]],
                    dato["peso_kg"],
                    dato["precio"],
                    dato["fecha_entrega"],
                    dato.get("codigo_vuelo", ""),
                )
                for dato in datos.get("encomiendas", [])
            ]

            self.mostrar_vuelos(self.vuelos)
            self.mostrar_reservas()

            self.combo_vuelo.clear()

            for vuelo_actual in self.vuelos:
                if vuelo_actual.tiene_disponibilidad():
                    texto = (
                        f"{vuelo_actual.codigo} - "
                        f"{vuelo_actual.destino.nombre}"
                    )
                    self.combo_vuelo.addItem(
                        texto,
                        vuelo_actual.codigo,
                    )

        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
            QMessageBox.warning(
                self,
                "No se pudieron cargar los registros",
                f"Revisa el archivo datos/registros.json.\n{error}",
            )
