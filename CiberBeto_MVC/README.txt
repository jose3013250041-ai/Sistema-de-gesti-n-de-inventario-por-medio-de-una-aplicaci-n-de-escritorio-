CIBER BETO - Sistema de inventario (arquitectura MVC + diseño de Figma)
=======================================================================

REQUISITOS
- Python 3.10 o superior (con tkinter)
- MySQL / MariaDB
- pip install -r requirements.txt   (customtkinter, pillow, mysql-connector-python)
- Opcional: la fuente "Segoe UI" (incluida en Windows) se usa automáticamente.

PUESTA EN MARCHA
1. Ten MySQL / MariaDB encendido. No hace falta ejecutar ningún script: al iniciar,
   la aplicación crea la base "ciber_beto" y sus tablas, o actualiza las que ya existan
   (models/esquema.py).
2. (Opcional) Variables de entorno para la conexión:
   CIBERBETO_DB_HOST, CIBERBETO_DB_NAME, CIBERBETO_DB_USER, CIBERBETO_DB_PASSWORD
   Por defecto: localhost / ciber_beto / root / (sin contraseña)
3. Ejecutar desde la carpeta del proyecto:  python main.py
   Usuario: admin   Contraseña: 1234

FUNCIONAMIENTO (igual en Productos, Proveedores y Empleados)
- Todo ocurre en una sola ventana: las pantallas se reemplazan y los avisos
  (confirmar, éxito, error, ayuda) aparecen encima, dentro de la misma ventana.
- Al elegir un módulo se muestra directamente la consulta (tabla).
- Buscador: filtra la tabla mientras se escribe.
- Agregar (arriba a la derecha del buscador): abre el formulario de registro.
- Lápiz (junto a cada fila): abre el mismo formulario para actualizar.
- Bote de basura (junto a cada fila): elimina, pidiendo confirmación.
- Botón "?" (esquina superior derecha): ayuda breve de formatos y uso.

ESTRUCTURA
main.py            Ventana única de la app: login -> menú -> módulo -> formulario
conexionBD.py      Conexión a MySQL
assets/            Íconos PNG (lápiz, basura, calendario, papel, avisos...)

models/            Acceso a datos (SQL). Una clase por tabla.
  esquema.py         Crea/actualiza las tablas al iniciar
  base_model.py      CRUD genérico (listar, buscar, insertar, actualizar, eliminar)
controllers/       Lógica y validaciones.
  campos.py          Clase Campo: describe cada campo (etiqueta, tipo, ayuda...)
  base_controller.py Lógica común de los módulos
  validaciones.py    Validadores reutilizables
views/             Ventanas (CustomTkinter), sin SQL
  estilos.py         Colores y tipografías del diseño (cambiar el aspecto aquí)
  componentes.py     Botones y campos con el estilo del diseño
  avisos.py          Ventanas de aviso (confirmar, éxito, error, ayuda...)
  crud_view.py       Pantalla de consulta (tabla, buscador, lápiz, basura); sirve a todos los módulos
  form_view.py       Pantalla de registrar / actualizar
  login_view.py, menu_view.py

CÓMO CAMBIAR O AGREGAR COSAS
- Agregar un campo a un módulo: línea en ESQUEMA (models/esquema.py), nombre en la lista
  COLUMNAS del modelo y un Campo(...) en su controlador. La tabla y el
  formulario se actualizan solos.
- Agregar un módulo nuevo (ej. "Clientes"): crear su modelo y su controlador
  (con CAMPOS), y agregar una fila a MODULOS en views/menu_view.py.
- Cambiar colores o fuentes: views/estilos.py
- Cambiar los tipos de artículo: TIPOS_ARTICULO en controllers/producto_controller.py

PENDIENTES
- El login usa usuario fijo (controllers/auth_controller.py).
- Los productos nuevos se asignan al empleado 1 (models/producto_model.py).

NOTA SOBRE LA ESCALA DE PANTALLA (Windows al 125 % / 150 %)
- CustomTkinter escala sus widgets solo, pero los tk.Frame / tk.Label de la tabla
  (views/crud_view.py) no: usan self._px(...) para convertir píxeles de diseño a
  píxeles reales. Si agregas widgets tk "puros", conviértelos igual.
