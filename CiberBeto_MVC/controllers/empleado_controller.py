from controllers.base_controller import BaseController
from controllers.campos import Campo
from models.empleado_model import EmpleadoModel


class EmpleadoController(BaseController):
    MODELO = EmpleadoModel
    TITULO = "Empleados"
    SINGULAR = "empleado"
    CAMPOS = (
        Campo("nombre", "Nombre", ejemplo="Juan Pérez",
              ayuda="Escribe el nombre completo.", peso=3),
        Campo("puesto", "Puesto", ejemplo="Cajero", max_len=50,
              ayuda="Escribe el puesto del empleado.", peso=2),
        Campo("telefono", "Teléfono", "telefono", ejemplo="618 123 4567",
              ayuda="De 7 a 20 caracteres: números, + - ( ).", peso=2),
    )
