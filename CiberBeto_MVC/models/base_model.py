from mysql.connector import Error

from conexionBD import conectar


class ErrorBD(Exception):
    pass


def ejecutar(sql, params=(), consulta=False):
    """Ejecuta una sentencia SQL parametrizada.

    - consulta=True  -> devuelve todas las filas (SELECT).
    - consulta=False -> hace commit y devuelve el último id insertado.
    Siempre cierra la conexión. Lanza ErrorBD si algo falla.
    """
    conexion = conectar()
    if conexion is None:
        raise ErrorBD("No se pudo conectar a la base de datos.")
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, params)
        if consulta:
            return cursor.fetchall()
        conexion.commit()
        return cursor.lastrowid
    except Error as e:
        conexion.rollback()
        if getattr(e, "errno", None) == 1451:   # llave foránea: tiene datos relacionados
            raise ErrorBD("No se puede eliminar porque tiene información relacionada.") from e
        raise ErrorBD(str(e)) from e
    finally:
        conexion.close()


def _escapar_like(texto):
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class ModeloBase:
    """CRUD genérico. Cada tabla solo declara sus columnas.

    TABLA              nombre de la tabla
    COL_ID             columna llave primaria
    COLUMNAS           columnas editables, en el orden en que se muestran
    COLUMNAS_BUSQUEDA  columnas en las que busca el buscador
    EXTRAS_INSERT      valores fijos que se agregan solo al insertar
    """
    TABLA = ""
    COL_ID = "id"
    COLUMNAS = ()
    COLUMNAS_BUSQUEDA = ()
    EXTRAS_INSERT = {}

    @classmethod
    def _fila_a_dict(cls, fila):
        return dict(zip((cls.COL_ID,) + tuple(cls.COLUMNAS), fila))

    @classmethod
    def listar(cls, filtro=""):
        columnas = ", ".join((cls.COL_ID,) + tuple(cls.COLUMNAS))
        sql = f"SELECT {columnas} FROM {cls.TABLA}"
        params = ()
        filtro = (filtro or "").strip()
        if filtro and cls.COLUMNAS_BUSQUEDA:
            condiciones = [f"CAST({c} AS CHAR) LIKE %s" for c in cls.COLUMNAS_BUSQUEDA]
            params = [f"%{_escapar_like(filtro)}%" for _ in cls.COLUMNAS_BUSQUEDA]
            if filtro.isdigit():                 # "Buscar por ID": coincidencia exacta
                condiciones.append(f"{cls.COL_ID} = %s")
                params.append(int(filtro))
            sql += " WHERE " + " OR ".join(condiciones)
            params = tuple(params)
        sql += f" ORDER BY {cls.COL_ID}"
        return [cls._fila_a_dict(f) for f in ejecutar(sql, params, consulta=True)]

    @classmethod
    def obtener(cls, id_):
        columnas = ", ".join((cls.COL_ID,) + tuple(cls.COLUMNAS))
        sql = f"SELECT {columnas} FROM {cls.TABLA} WHERE {cls.COL_ID} = %s"
        filas = ejecutar(sql, (id_,), consulta=True)
        return cls._fila_a_dict(filas[0]) if filas else None

    @classmethod
    def insertar(cls, valores):
        datos = {c: valores[c] for c in cls.COLUMNAS}
        datos.update(cls.EXTRAS_INSERT)
        columnas = ", ".join(datos)
        marcas = ", ".join(["%s"] * len(datos))
        sql = f"INSERT INTO {cls.TABLA} ({columnas}) VALUES ({marcas})"
        return ejecutar(sql, tuple(datos.values()))

    @classmethod
    def actualizar(cls, id_, valores):
        asignaciones = ", ".join(f"{c} = %s" for c in cls.COLUMNAS)
        sql = f"UPDATE {cls.TABLA} SET {asignaciones} WHERE {cls.COL_ID} = %s"
        ejecutar(sql, tuple(valores[c] for c in cls.COLUMNAS) + (id_,))

    @classmethod
    def eliminar(cls, id_):
        ejecutar(f"DELETE FROM {cls.TABLA} WHERE {cls.COL_ID} = %s", (id_,))
