from controllers.base_controller import BaseController
from controllers.campos import Campo
from models.proveedor_model import ProveedorModel


class ProveedorController(BaseController):
    MODELO = ProveedorModel
    TITULO = "Proveedores"
    SINGULAR = "proveedor"
    CAMPOS = (
        Campo("nombre", "Nombre", ejemplo="Distribuidora Norte",
              ayuda="Escribe el nombre del proveedor.", peso=3),
        Campo("telefono", "Teléfono", "telefono", ejemplo="618 123 4567",
              ayuda="De 7 a 20 caracteres: números, + - ( ).", peso=2),
        Campo("correo", "Correo", "correo", ejemplo="ventas@proveedor.com",
              ayuda="Formato: nombre@dominio.com", peso=3),
    )
