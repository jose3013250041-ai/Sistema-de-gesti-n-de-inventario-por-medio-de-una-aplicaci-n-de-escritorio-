from models.base_model import ModeloBase

# Mientras no exista un empleado en sesión, los productos nuevos se asignan al empleado 1.
ID_EMPLEADO_DEFAULT = 1


class ProductoModel(ModeloBase):
    TABLA = "productos"
    COL_ID = "id"
    COLUMNAS = ("nombre_articulo", "fecha_registro", "observaciones", "marca",
                "descripcion", "tipo", "modelo", "cantidad", "precio_venta", "ubicacion")
    COLUMNAS_BUSQUEDA = ("nombre_articulo", "observaciones", "marca",
                         "descripcion", "tipo", "modelo", "ubicacion")
    EXTRAS_INSERT = {"idEmpleado": ID_EMPLEADO_DEFAULT}
