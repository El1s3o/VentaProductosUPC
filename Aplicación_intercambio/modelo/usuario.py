class Usuario:
    def __init__(self, id_usuario: str, nombre: str, correo: str, telefono: str):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    def get_resumen(self) -> str:
        return f"[{self.id_usuario}] {self.nombre} - Contacto: {self.correo} | Tel: {self.telefono}"