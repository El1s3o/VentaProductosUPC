class Producto:
    def __init__(self, id_producto, titulo, descripcion, precio, categoria, id_vendedor, disponible):
        self.id_producto = id_producto
        self.titulo = titulo
        self.descripcion = descripcion
        self.precio = float(precio)
        self.categoria = categoria
        self.id_vendedor = id_vendedor
        self.disponible = str(disponible).lower() == 'true'