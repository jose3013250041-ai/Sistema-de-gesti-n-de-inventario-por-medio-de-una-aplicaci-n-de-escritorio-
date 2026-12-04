from datetime import date
from decimal import Decimal

from controllers import validaciones as v


class Campo:
    TIPOS = ("texto", "telefono", "correo", "entero", "decimal", "fecha", "catalogo")

    def __init__(self, clave, etiqueta, tipo="texto", ejemplo="", ayuda="",
                 max_len=100, minimo=0, opciones=None, columna=0,
                 encabezado=None, peso=1):
        """
        clave       nombre de la columna en la BD
        etiqueta    texto sobre el campo en el formulario
        ejemplo     texto gris dentro del campo vacío
        ayuda       texto pequeño debajo del campo
        columna     0 = columna izquierda del formulario, 1 = derecha
        encabezado  título en la tabla (por defecto, la etiqueta)
        peso        ancho relativo de la columna en la tabla
        """
        assert tipo in self.TIPOS, tipo
        self.clave, self.etiqueta, self.tipo = clave, etiqueta, tipo
        self.ejemplo, self.ayuda = ejemplo, ayuda
        self.max_len, self.minimo, self.opciones = max_len, minimo, opciones
        self.columna, self.peso = columna, peso
        self.encabezado = encabezado or etiqueta

    def validar(self, valor):
        if self.tipo == "texto":
            return v.texto_requerido(valor, self.max_len)
        if self.tipo == "telefono":
            return v.telefono(valor)
        if self.tipo == "correo":
            return v.correo(valor)
        if self.tipo == "entero":
            return v.entero(valor, self.minimo)
        if self.tipo == "decimal":
            return v.decimal_positivo(valor)
        if self.tipo == "fecha":
            return v.fecha_pasada_o_hoy(valor)
        return v.de_catalogo(valor, self.opciones or [])

    def a_texto(self, valor):
        if valor is None:
            return ""
        if isinstance(valor, date):
            return valor.strftime("%d/%m/%Y")
        if isinstance(valor, Decimal) or self.tipo == "decimal":
            return f"{Decimal(valor):.2f}"
        return str(valor)
