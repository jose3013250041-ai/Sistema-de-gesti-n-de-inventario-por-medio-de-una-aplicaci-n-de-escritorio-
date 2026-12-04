import tkinter as tk

import customtkinter as ctk

from models.base_model import ErrorBD
from views import avisos
from views import estilos as e
from views.componentes import boton, boton_ayuda, entrada, etiqueta
from views.recursos import escala, icono


class PantallaCrud(ctk.CTkFrame):
    ANCHO, ALTO = 905, 600
    X_TABLA, Y_TABLA = 50, 140
    ANCHO_TABLA = 730
    ANCHO_ICONOS = 80
    ALTO_ENCABEZADO, ALTO_FILA = 50, 52
    ALTO_CUERPO = 292
    MAX_FILAS = 200

    def __init__(self, app, controller_cls):
        super().__init__(app, width=self.ANCHO, height=self.ALTO,
                         fg_color=e.FONDO, corner_radius=0)
        self.app = app
        self.controller = controller_cls()
        self.titulo = f"Ciber Beto - {self.controller.TITULO}"
        self._filtro_aplicado = ""

        self._k = escala(self)
        self._anchos = self._calcular_anchos()
        self._construir()
        self._cargar()

    def _calcular_anchos(self):
        pesos = [c.peso for c in self.controller.CAMPOS]
        anchos = [max(50, self.ANCHO_TABLA * p // sum(pesos)) for p in pesos]
        anchos[-1] += self.ANCHO_TABLA - sum(anchos)
        return anchos

    def _px(self, valor):
        """Convierte píxeles de diseño a píxeles reales de pantalla.

        CustomTkinter escala sus propios widgets, pero los tk.Frame / tk.Label de la
        tabla no: sin esta conversión, con Windows al 125 % la tabla quedaba más
        angosta que el buscador, desfasada de sus filas y con los íconos recortados."""
        return int(round(valor * self._k))

    def _bordes_columnas(self):
        acumulado, bordes = 0, [0]
        for ancho in self._anchos:
            acumulado += ancho
            bordes.append(self._px(acumulado))
        return bordes

    def _set_scaling(self, *args, **kwargs):
        """Si la ventana cambia de monitor (otra escala), se redibuja la tabla."""
        super()._set_scaling(*args, **kwargs)
        if args and hasattr(self, "cuerpo"):
            self._k = float(args[0])
            self.after(50, self._redibujar_tabla)

    def _redibujar_tabla(self):
        if self.winfo_exists():
            self._marco_encabezado.destroy()
            self._dibujar_encabezado()
            self._cargar()

    def _construir(self):
        cabecera = ctk.CTkFrame(self, width=self.ANCHO, height=80, corner_radius=0,
                                fg_color=e.TARJETA, border_width=0)
        cabecera.place(x=0, y=0)
        ctk.CTkLabel(cabecera, text=self.controller.TITULO, font=e.fuente_titulo(30),
                     text_color=e.TEXTO).place(relx=0.5, rely=0.5, anchor="center")
        boton_ayuda(cabecera, lambda: avisos.ayuda_rapida(self)).place(x=827, y=23)
        ctk.CTkFrame(self, width=self.ANCHO, height=1, corner_radius=0,
                     fg_color=e.BORDE).place(x=0, y=80)

        self.buscador = entrada(self, 504, 38,
                                "Buscar por ID o nombre... (Enter para buscar)")
        self.buscador.place(x=50, y=92)
        self.buscador.bind("<Return>", lambda _ev: self._cargar())
        self.buscador.bind("<KeyRelease>", self._al_teclear)
        boton(self, "Agregar", self._agregar, ancho=162, alto=38).place(x=618, y=92)

        self._dibujar_encabezado()
        self.cuerpo = ctk.CTkScrollableFrame(
            self, width=self.ANCHO_TABLA + self.ANCHO_ICONOS + 10, height=self.ALTO_CUERPO,
            fg_color="transparent", corner_radius=0, border_width=0,
            scrollbar_button_color=e.BORDE_FUERTE, scrollbar_button_hover_color=e.PRIMARIO)
        self.cuerpo.place(x=self.X_TABLA, y=self.Y_TABLA + self.ALTO_ENCABEZADO)

        self.contador = etiqueta(self, "", 12, color=e.TEXTO_SUAVE, ancho=400)
        self.contador.place(x=50, y=490)
        boton(self, "Regresar", self.app.ir_menu, estilo="secundario").place(x=610, y=520)

    def _celda(self, master, texto, x0, x1, alto, encabezado=False, fondo=e.TARJETA):
        tk.Label(
            master, text=texto, anchor="w", justify="left", padx=self._px(5),
            wraplength=x1 - x0 - self._px(12), bd=0, highlightthickness=1,
            highlightbackground=e.BORDE,
            bg=e.ENCABEZADO_TABLA if encabezado else fondo, fg=e.TEXTO,
            font=(e.familia_texto(), -self._px(12), "bold" if encabezado else "normal"),
        ).place(x=x0, y=0, width=x1 - x0 + 1, height=alto)

    def _dibujar_encabezado(self):
        alto = self._px(self.ALTO_ENCABEZADO)
        self._marco_encabezado = tk.Frame(
            self, bg=e.FONDO, width=self._px(self.ANCHO_TABLA) + 1, height=alto)
        self._marco_encabezado.place(x=self._px(self.X_TABLA), y=self._px(self.Y_TABLA))
        bordes = self._bordes_columnas()
        for i, campo in enumerate(self.controller.CAMPOS):
            self._celda(self._marco_encabezado, campo.encabezado,
                        bordes[i], bordes[i + 1], alto, True)

    def _al_teclear(self, _evento=None):
        """La búsqueda se hace con Enter; si se borra el texto, vuelve la lista completa."""
        if not self.buscador.get().strip() and self._filtro_aplicado:
            self._cargar()

    def _cargar(self):
        self._filtro_aplicado = self.buscador.get().strip()
        for hijo in self.cuerpo.winfo_children():
            hijo.destroy()
        try:
            filas = self.controller.listar(self.buscador.get())
        except ErrorBD as err:
            filas = []
            avisos.error(self, "No se pudo consultar", str(err))

        for indice, (id_, textos) in enumerate(filas[:self.MAX_FILAS]):
            self._dibujar_fila(id_, textos, indice)

        total = len(filas)
        mostradas = min(total, self.MAX_FILAS)
        if total == 0:
            self.contador.configure(text="Sin resultados")
        else:
            self.contador.configure(
                text=f"Mostrando {mostradas} de {total} {self.controller.TITULO.lower()}")

    def _dibujar_fila(self, id_, textos, indice=0):
        alto = self._px(self.ALTO_FILA)
        fila = tk.Frame(self.cuerpo, bg=e.FONDO, height=alto,
                        width=self._px(self.ANCHO_TABLA + self.ANCHO_ICONOS))
        fila.pack(anchor="w")
        fondo = e.FILA_ALTERNA if indice % 2 else e.TARJETA
        bordes = self._bordes_columnas()
        for i, texto in enumerate(textos):
            self._celda(fila, texto, bordes[i], bordes[i + 1], alto, fondo=fondo)

        def icono_boton(archivo, posicion_x, comando):
            # CTkButton sí se escala solo (tamaño y posición), por eso va en píxeles de diseño.
            ctk.CTkButton(
                fila, text="", image=icono(archivo, 20, color=e.ICONO), width=30,
                height=30, corner_radius=5, border_width=0, fg_color="transparent",
                hover_color=e.HOVER_SUAVE, command=comando
            ).place(x=posicion_x, y=11)

        icono_boton("icono_lapiz.png", self.ANCHO_TABLA + 6,
                    lambda: self._editar(id_))
        icono_boton("icono_basura.png", self.ANCHO_TABLA + 46,
                    lambda: self._eliminar(id_))

    def _agregar(self):
        self.app.ir_formulario(self.controller)

    def _editar(self, id_):
        try:
            valores = self.controller.obtener(id_)
        except ErrorBD as err:
            avisos.error(self, "No se pudo consultar", str(err))
            return
        if valores is None:
            avisos.error(self, "No encontrado", f"El {self.controller.SINGULAR} ya no existe.")
            self._cargar()
            return
        self.app.ir_formulario(self.controller, id_, valores)

    def _eliminar(self, id_):
        avisos.confirmar_eliminar(self, self.controller.SINGULAR, id_,
                                  lambda: self._confirmar_eliminar(id_))

    def _confirmar_eliminar(self, id_):
        try:
            self.controller.eliminar(id_)
        except ErrorBD as err:
            avisos.error(self, "No se pudo eliminar", str(err))
            return
        self._cargar()
        avisos.exito(self, f"El {self.controller.SINGULAR} se eliminó correctamente.")
