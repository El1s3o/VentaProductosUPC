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

    def siguiente_id(self):
        # Toma el ID mas alto (por ejemplo U053) y le suma 1 (U054)
        mayor = 0
        for u in self.repo.obtener_todos():
            numero = u.id_estudiante[1:]
            if numero.isdigit():
                mayor = max(mayor, int(numero))
        return "U" + str(mayor + 1).zfill(3)

    def registrar(self, id_estudiante, nombre, correo_institucional, carrera):
        nuevo_u = Usuario(id_estudiante, nombre, correo_institucional, carrera)
        self.repo.guardar(nuevo_u)
        return nuevo_u