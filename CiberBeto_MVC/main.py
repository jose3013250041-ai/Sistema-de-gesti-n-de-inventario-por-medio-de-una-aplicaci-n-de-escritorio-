import customtkinter as ctk

from controllers.auth_controller import AuthController
from models.esquema import actualizar_esquema
from views.crud_view import PantallaCrud
from views.form_view import PantallaFormulario
from views.login_view import PantallaLogin
from views.menu_view import PantallaMenu
from views.recursos import escala


class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.resizable(False, False)
        self._pantalla = None
        self.ir_login()

    def mostrar(self, clase, *args):
        pantalla = clase(self, *args)
        if self._pantalla is not None:
            self._pantalla.destroy()
        k = escala(self)
        x = max((self.winfo_screenwidth() - int(pantalla.ANCHO * k)) // 2, 0)
        y = max((self.winfo_screenheight() - int(pantalla.ALTO * k)) // 2 - 20, 0)
        self.title(pantalla.titulo)
        self.geometry(f"{pantalla.ANCHO}x{pantalla.ALTO}+{x}+{y}")
        self.configure(fg_color=pantalla.cget("fg_color"))
        pantalla.place(x=0, y=0)
        self._pantalla = pantalla

    def ir_login(self):
        self.mostrar(PantallaLogin, AuthController(), lambda: self.after(10, self.ir_menu))

    def ir_menu(self):
        self.mostrar(PantallaMenu)

    def ir_modulo(self, controller_cls):
        self.mostrar(PantallaCrud, controller_cls)

    def ir_formulario(self, controller, id_=None, valores=None):
        self.mostrar(PantallaFormulario, controller, id_, valores)


if __name__ == "__main__":
    error_bd = actualizar_esquema()
    if error_bd:
        print(f"Aviso: no se pudo actualizar la base de datos: {error_bd}")
    App().mainloop()
