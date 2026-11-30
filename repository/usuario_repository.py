from utils.csv_utils import leer_csv, escribir_csv, ruta_datos
from modelo.usuario import Usuario

class UsuarioRepository:
    def __init__(self, ruta=ruta_datos("usuarios.csv")):
        self.ruta = ruta
        self.campos = ["id_estudiante", "nombre", "correo_institucional", "carrera"]

    def obtener_todos(self):
        filas = leer_csv(self.ruta)
        usuarios = []
        for f in filas:
            u = Usuario(f["id_estudiante"], f["nombre"], f["correo_institucional"], f["carrera"])
            usuarios.append(u)
        return usuarios

    def guardar(self, usuario):
        usuarios = self.obtener_todos()
        usuarios.append(usuario)
        datos = []
        for u in usuarios:
            datos.append({
                "id_estudiante": u.id_estudiante,
                "nombre": u.nombre,
                "correo_institucional": u.correo_institucional,
                "carrera": u.carrera
            })
        escribir_csv(self.ruta, self.campos, datos)