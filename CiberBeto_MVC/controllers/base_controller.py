from controllers.validaciones import ErrorValidacion


class BaseController:
    MODELO = None
    CAMPOS = ()
    TITULO = ""
    SINGULAR = ""

    def listar(self, filtro=""):
        """Devuelve [(id, [texto_col1, texto_col2, ...]), ...] ya formateado."""
        filas = []
        for fila in self.MODELO.listar(filtro):
            textos = [c.a_texto(fila[c.clave]) for c in self.CAMPOS]
            filas.append((fila[self.MODELO.COL_ID], textos))
        return filas

    def obtener(self, id_):
        """Devuelve {clave: texto} listo para llenar el formulario, o None."""
        fila = self.MODELO.obtener(id_)
        if fila is None:
            return None
        return {c.clave: c.a_texto(fila[c.clave]) for c in self.CAMPOS}

    def validar(self, datos):
        valores, errores = {}, {}
        for campo in self.CAMPOS:
            try:
                valores[campo.clave] = campo.validar(datos.get(campo.clave))
            except ErrorValidacion as e:
                errores[campo.clave] = str(e)
        self.validar_extra(valores, errores)
        if errores:
            raise ErrorValidacion("Hay campos con errores.", errores)
        return valores

    def validar_extra(self, valores, errores):
        """Reglas que involucran varios campos. Se sobrescribe si hace falta."""

    def registrar(self, datos):
        self.MODELO.insertar(self.validar(datos))

    def actualizar(self, id_, datos):
        self.MODELO.actualizar(id_, self.validar(datos))

    def eliminar(self, id_):
        self.MODELO.eliminar(id_)
