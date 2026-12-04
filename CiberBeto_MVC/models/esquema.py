"""Prepara la base de datos al iniciar la aplicación.

ESQUEMA es la única definición de las tablas. Al arrancar, actualizar_esquema():
  - crea la base de datos y las tablas que falten;
  - renombra la tabla antigua "registros" a "productos";
  - agrega las columnas que falten en tablas ya existentes;
  - elimina todo lo de Almacenes (columna idAlmacen y tabla almacenes).
Se puede ejecutar varias veces: solo hace lo que falta y conserva los datos.
"""
import mysql.connector
from mysql.connector import Error

from conexionBD import CONFIG

ESQUEMA = {
    "empleados": (
        "idEmpleado INT AUTO_INCREMENT PRIMARY KEY",
        "nombre VARCHAR(100) NOT NULL",
        "puesto VARCHAR(50) NOT NULL",
        "telefono VARCHAR(20) NULL",
    ),
    "proveedores": (
        "idProveedor INT AUTO_INCREMENT PRIMARY KEY",
        "nombre VARCHAR(100) NOT NULL",
        "telefono VARCHAR(20) NOT NULL",
        "correo VARCHAR(100) NULL",
    ),
    "productos": (
        "id INT AUTO_INCREMENT PRIMARY KEY",
        "nombre_articulo VARCHAR(100) NOT NULL",
        "fecha_registro DATE NOT NULL",
        "observaciones VARCHAR(200) NULL",
        "marca VARCHAR(50) NULL",
        "descripcion VARCHAR(200) NULL",
        "tipo VARCHAR(50) NOT NULL",
        "modelo VARCHAR(50) NULL",
        "cantidad INT NOT NULL",
        "precio_venta DECIMAL(10,2) NOT NULL DEFAULT 0",
        "ubicacion VARCHAR(100) NULL",
        "idEmpleado INT NOT NULL",
        "FOREIGN KEY (idEmpleado) REFERENCES empleados(idEmpleado)",
    ),
}


def _existe(cur, tabla, columna=None):
    sql = ("SELECT COUNT(*) FROM information_schema.{} WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s"
           .format("COLUMNS" if columna else "TABLES"))
    params = (CONFIG["database"], tabla)
    if columna:
        sql, params = sql + " AND COLUMN_NAME = %s", params + (columna,)
    cur.execute(sql, params)
    return cur.fetchone()[0] > 0


def _quitar_almacenes(cur):
    if _existe(cur, "productos", "idAlmacen"):
        cur.execute("SELECT CONSTRAINT_NAME FROM information_schema.KEY_COLUMN_USAGE "
                    "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'productos' AND COLUMN_NAME = 'idAlmacen' "
                    "AND REFERENCED_TABLE_NAME IS NOT NULL", (CONFIG["database"],))
        for (llave,) in cur.fetchall():
            cur.execute(f"ALTER TABLE productos DROP FOREIGN KEY `{llave}`")
        cur.execute("ALTER TABLE productos DROP COLUMN idAlmacen")
    cur.execute("DROP TABLE IF EXISTS almacenes")


def actualizar_esquema():
    """Devuelve None si todo salió bien, o el texto del error."""
    try:
        conexion = mysql.connector.connect(**{k: v for k, v in CONFIG.items() if k != "database"})
        cur = conexion.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{CONFIG['database']}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conexion.database = CONFIG["database"]

        if _existe(cur, "registros") and not _existe(cur, "productos"):
            cur.execute("RENAME TABLE registros TO productos")
        for tabla, definiciones in ESQUEMA.items():
            cur.execute(f"CREATE TABLE IF NOT EXISTS {tabla} ({', '.join(definiciones)})")
            for definicion in definiciones:
                columna = definicion.split()[0]
                if columna != "FOREIGN" and not _existe(cur, tabla, columna):
                    cur.execute(f"ALTER TABLE {tabla} ADD COLUMN {definicion}")
        _quitar_almacenes(cur)

        cur.execute("SELECT COUNT(*) FROM empleados")
        if cur.fetchone()[0] == 0:
            cur.execute("INSERT INTO empleados (nombre, puesto) VALUES ('Administrador', 'Administrador')")
        conexion.commit()
        conexion.close()
        return None
    except Error as e:
        return str(e)
