import hashlib
import json
from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from vista.estilos import aplicar_estilo


class ventana_acceso(QDialog):
    ADMIN_USUARIO = "admin"
    ADMIN_CONTRASENA = "1234"

    def __init__(self):
        super().__init__()
        self.usuario_autenticado = None
        self.es_admin = False
        self.archivo_usuarios = (
            Path(__file__).resolve().parents[1] / "datos" / "usuarios.json"
        )

        self.setWindowTitle("Acceso - AeroChinquihue")
        self.setFixedSize(430, 360)
        aplicar_estilo(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        titulo = QLabel("Bienvenido a AeroChinquihue")
        titulo.setObjectName("tituloPrincipal")
        titulo.setWordWrap(True)
        layout.addWidget(titulo)

        self.pestanas = QTabWidget()
        layout.addWidget(self.pestanas)

        pagina_ingreso = QWidget()
        formulario_ingreso = QFormLayout(pagina_ingreso)
        self.usuario_ingreso = QLineEdit()
        self.usuario_ingreso.setPlaceholderText("Nombre de usuario")
        self.contrasena_ingreso = QLineEdit()
        self.contrasena_ingreso.setPlaceholderText("Contraseña")
        self.contrasena_ingreso.setEchoMode(QLineEdit.EchoMode.Password)
        formulario_ingreso.addRow("Usuario:", self.usuario_ingreso)
        formulario_ingreso.addRow("Contraseña:", self.contrasena_ingreso)
        self.boton_ingresar = QPushButton("Iniciar sesión")
        self.boton_ingresar.clicked.connect(self.iniciar_sesion)
        formulario_ingreso.addRow(self.boton_ingresar)
        self.pestanas.addTab(pagina_ingreso, "Iniciar sesión")

        pagina_crear = QWidget()
        formulario_crear = QFormLayout(pagina_crear)
        self.usuario_nuevo = QLineEdit()
        self.usuario_nuevo.setPlaceholderText("Elige un nombre de usuario")
        self.contrasena_nueva = QLineEdit()
        self.contrasena_nueva.setPlaceholderText("Mínimo 4 caracteres")
        self.contrasena_nueva.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirmar_contrasena = QLineEdit()
        self.confirmar_contrasena.setPlaceholderText("Repite la contraseña")
        self.confirmar_contrasena.setEchoMode(QLineEdit.EchoMode.Password)
        formulario_crear.addRow("Usuario:", self.usuario_nuevo)
        formulario_crear.addRow("Contraseña:", self.contrasena_nueva)
        formulario_crear.addRow("Confirmar:", self.confirmar_contrasena)
        self.boton_crear = QPushButton("Crear cuenta")
        self.boton_crear.clicked.connect(self.crear_cuenta)
        formulario_crear.addRow(self.boton_crear)
        self.pestanas.addTab(pagina_crear, "Crear cuenta")

        self.usuario_ingreso.returnPressed.connect(self.contrasena_ingreso.setFocus)
        self.contrasena_ingreso.returnPressed.connect(self.iniciar_sesion)

    @staticmethod
    def hash_contrasena(contrasena):
        return hashlib.sha256(contrasena.encode("utf-8")).hexdigest()

    def cargar_usuarios(self):
        if not self.archivo_usuarios.exists():
            return {}
        try:
            with self.archivo_usuarios.open("r", encoding="utf-8") as archivo:
                usuarios = json.load(archivo)
            return usuarios if isinstance(usuarios, dict) else {}
        except (OSError, json.JSONDecodeError):
            QMessageBox.critical(
                self,
                "No se pudieron cargar las cuentas",
                "Revisa el archivo de cuentas antes de continuar.",
            )
            return None

    def guardar_usuarios(self, usuarios):
        try:
            self.archivo_usuarios.parent.mkdir(parents=True, exist_ok=True)
            with self.archivo_usuarios.open("w", encoding="utf-8") as archivo:
                json.dump(usuarios, archivo, ensure_ascii=False, indent=2)
            return True
        except OSError:
            QMessageBox.critical(
                self,
                "No se pudo crear la cuenta",
                "No fue posible guardar la cuenta en el equipo.",
            )
            return False

    def iniciar_sesion(self):
        usuario = self.usuario_ingreso.text().strip()
        contrasena = self.contrasena_ingreso.text()

        if usuario.casefold() == self.ADMIN_USUARIO and contrasena == self.ADMIN_CONTRASENA:
            self.usuario_autenticado = self.ADMIN_USUARIO
            self.es_admin = True
            self.accept()
            return

        usuarios = self.cargar_usuarios()
        if usuarios is None:
            return
        cuenta = usuarios.get(usuario.casefold())
        if cuenta and cuenta.get("contrasena") == self.hash_contrasena(contrasena):
            self.usuario_autenticado = cuenta.get("usuario", usuario)
            self.es_admin = False
            self.accept()
            return

        QMessageBox.warning(
            self,
            "Acceso denegado",
            "El usuario o la contraseña no son correctos.",
        )

    def crear_cuenta(self):
        usuario = self.usuario_nuevo.text().strip()
        contrasena = self.contrasena_nueva.text()
        confirmacion = self.confirmar_contrasena.text()

        if not usuario or not contrasena:
            QMessageBox.warning(
                self,
                "Datos incompletos",
                "Ingresa un usuario y una contraseña.",
            )
            return
        if usuario.casefold() == self.ADMIN_USUARIO:
            QMessageBox.warning(
                self,
                "Nombre reservado",
                "Ese nombre está reservado para la cuenta de administración.",
            )
            return
        if len(contrasena) < 4:
            QMessageBox.warning(
                self,
                "Contraseña muy corta",
                "La contraseña debe tener al menos 4 caracteres.",
            )
            return
        if contrasena != confirmacion:
            QMessageBox.warning(
                self,
                "Las contraseñas no coinciden",
                "Revisa la contraseña y su confirmación.",
            )
            return

        usuarios = self.cargar_usuarios()
        if usuarios is None:
            return
        clave = usuario.casefold()
        if clave in usuarios:
            QMessageBox.warning(
                self,
                "Usuario existente",
                "Ese nombre de usuario ya está registrado.",
            )
            return

        usuarios[clave] = {
            "usuario": usuario,
            "contrasena": self.hash_contrasena(contrasena),
        }
        if not self.guardar_usuarios(usuarios):
            return

        QMessageBox.information(
            self,
            "Cuenta creada",
            "La cuenta está lista. Inicia sesión para continuar.",
        )
        self.usuario_ingreso.setText(usuario)
        self.contrasena_ingreso.clear()
        self.usuario_nuevo.clear()
        self.contrasena_nueva.clear()
        self.confirmar_contrasena.clear()
        self.pestanas.setCurrentIndex(0)
