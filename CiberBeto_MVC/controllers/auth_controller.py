class AuthController:
    USUARIO = "admin"
    PASSWORD = "1234"

    def verificar(self, usuario, password):
        return usuario == self.USUARIO and password == self.PASSWORD
