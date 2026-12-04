from models.base_model import ModeloBase


class ProveedorModel(ModeloBase):
    TABLA = "proveedores"
    COL_ID = "idProveedor"
    COLUMNAS = ("nombre", "telefono", "correo")
    COLUMNAS_BUSQUEDA = ("nombre", "telefono", "correo")
