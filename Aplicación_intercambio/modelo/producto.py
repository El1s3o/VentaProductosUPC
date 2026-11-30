class Producto:
    def __init__(self, id_producto: str, nombre: str, precio: float, categoria: str, vendedor_id: str, disponible: bool = True):
        self.id_producto = id_producto
        self.nombre = nombre
        self.precio = precio
        self.categoria = categoria
        self.vendedor_id = vendedor_id
        self.disponible = disponible

    def get_resumen(self) -> str:
        estado = "Disponible" if self.disponible else "Vendido"
        return f"[{self.id_producto}] {self.nombre} - S/. {self.precio:.2f} ({self.categoria}) | Estado: {estado}"