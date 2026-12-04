from models.base_model import ModeloBase


class EmpleadoModel(ModeloBase):
    TABLA = "empleados"
    COL_ID = "idEmpleado"
    COLUMNAS = ("nombre", "puesto", "telefono")
    COLUMNAS_BUSQUEDA = ("nombre", "puesto", "telefono")
