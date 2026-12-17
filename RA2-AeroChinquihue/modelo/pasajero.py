from dataclasses import dataclass

@dataclass
class pasajero:
    """cliente que solicita un pasaje"""
    rut: str
    nombre: str
    telefono: str
