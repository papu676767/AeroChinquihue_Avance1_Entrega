# AeroChinquihue

**Integrantes:** Ivan Ruiz, Vicente Rosas y Yajaira Gonzaléz.

## Archivos principales

| Archivo | Función |
| --- | --- |
| `RA2-AeroChinquihue/principal.py` | Inicia la aplicación, solicita el inicio de sesión y abre la ventana principal. |
| `RA2-AeroChinquihue/controlador/controlador_aerolinea.py` | Carga destinos, aviones y vuelos de demostración. |
| `RA2-AeroChinquihue/vista/ventana_acceso.py` | Inicia sesión y crea cuentas. La cuenta de administración es `admin` / `1234`. |
| `RA2-AeroChinquihue/vista/ventana_principal.py` | Muestra vuelos y reservas; aplica descuentos por cuenta, permite cancelar reservas propias y guarda los registros. |
| `RA2-AeroChinquihue/vista/ventana_vuelos.py` | Permite al administrador crear, modificar y eliminar vuelos. |
| `RA2-AeroChinquihue/vista/ventana_encomiendas.py` | Permite al administrador registrar y eliminar encomiendas. |
| `RA2-AeroChinquihue/vista/estilos.py` | Define el estilo visual de las ventanas. |
| `RA2-AeroChinquihue/modelo/` | Contiene las clases de vuelo, avión, destino, pasajero, reserva, pago y encomienda. |
| `RA2-AeroChinquihue/datos/usuarios.json` | Guarda las cuentas registradas y las contraseñas como hash. |
| `RA2-AeroChinquihue/datos/registros.json` | Guarda vuelos, reservas, pagos y encomiendas al cerrar la aplicación. |

## Ejecución

Desde la carpeta `RA2-AeroChinquihue`, ejecuta `python principal.py`. Se requiere PyQt6.
