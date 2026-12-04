import customtkinter as ctk

from controllers.empleado_controller import EmpleadoController
from controllers.producto_controller import ProductoController
from controllers.proveedor_controller import ProveedorController
from views import avisos
from views import estilos as e
from views.componentes import boton, boton_ayuda


class PantallaMenu(ctk.CTkFrame):
    ANCHO, ALTO = 905, 600
    titulo = "Ciber Beto - Menú Principal"

    MODULOS = [
        ("Productos", ProductoController, 42, 50),
        ("Proveedores", ProveedorController, 332, 50),
        ("Empleados", EmpleadoController, 187, 170),
    ]

    def __init__(self, app):
        super().__init__(app, width=self.ANCHO, height=self.ALTO,
                         fg_color=e.FONDO, corner_radius=0)

        encabezado = ctk.CTkFrame(self, width=475, height=74, corner_radius=26,
                                  border_width=0, fg_color=e.TARJETA)
        encabezado.place(x=215, y=62)
        ctk.CTkLabel(encabezado, text="Ciber Beto", font=e.fuente_titulo(32),
                     text_color=e.TEXTO).place(relx=0.5, rely=0.5, anchor="center")

        tarjeta = ctk.CTkFrame(self, width=605, height=280, corner_radius=30,
                               border_width=0, fg_color=e.TARJETA)
        tarjeta.place(x=150, y=210)
        for texto, controller, x, y in self.MODULOS:
            boton(tarjeta, texto, lambda c=controller: app.ir_modulo(c),
                  ancho=230, alto=60, tam=20).place(x=x, y=y)

        boton_ayuda(self, lambda: avisos.ayuda_rapida(self)).place(x=815, y=33)
