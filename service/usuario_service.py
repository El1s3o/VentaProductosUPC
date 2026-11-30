from repository.usuario_repository import UsuarioRepository
from modelo.usuario import Usuario

class UsuarioService:
    def __init__(self):
        self.repo = UsuarioRepository()

    def login(self, correo):
        usuarios = self.repo.obtener_todos()
        for u in usuarios:
            if u.correo_institucional == correo:
                return u
        return None

    def registrar(self, id_estudiante, nombre, correo_institucional, carrera):
        nuevo_u = Usuario(id_estudiante, nombre, correo_institucional, carrera)
        self.repo.guardar(nuevo_u)
        return nuevo_u