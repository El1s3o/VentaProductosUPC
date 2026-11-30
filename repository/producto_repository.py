from utils.csv_utils import leer_csv, escribir_csv, ruta_datos
from modelo.producto import Producto

class ProductoRepository:
    def __init__(self, ruta=ruta_datos("productos.csv")):
        self.ruta = ruta
        self.campos = ["id_producto", "titulo", "descripcion", "precio", "categoria", "id_vendedor", "disponible"]

    def obtener_todos(self):
        filas = leer_csv(self.ruta)
        productos = []
        for f in filas:
            p = Producto(f["id_producto"], f["titulo"], f["descripcion"], f["precio"], f["categoria"], f["id_vendedor"], f["disponible"])
            productos.append(p)
        return productos

    def guardar(self, producto):
        productos = self.obtener_todos()
        productos.append(producto)
        self.guardar_lista(productos)

    def actualizar(self, producto_actualizado):
        productos = self.obtener_todos()
        for i in range(len(productos)):
            if productos[i].id_producto == producto_actualizado.id_producto:
                productos[i] = producto_actualizado
                break
        self.guardar_lista(productos)

    def guardar_lista(self, productos):
        datos = []
        for p in productos:
            datos.append({
                "id_producto": p.id_producto,
                "titulo": p.titulo,
                "descripcion": p.descripcion,
                "precio": str(p.precio),
                "categoria": p.categoria,
                "id_vendedor": p.id_vendedor,
                "disponible": str(p.disponible)
            })
        escribir_csv(self.ruta, self.campos, datos)