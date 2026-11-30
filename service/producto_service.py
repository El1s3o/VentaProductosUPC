from repository.producto_repository import ProductoRepository
from modelo.producto import Producto

class ProductoService:
    def __init__(self):
        self.repo = ProductoRepository()

    def listar_por_categoria(self, categoria):
        todos = self.repo.obtener_todos()
        filtrados = []
        for p in todos:
            if p.categoria.lower() == categoria.lower() and p.disponible:
                filtrados.append(p)
        return filtrados

    def buscar_por_id(self, id_producto):
        todos = self.repo.obtener_todos()
        for p in todos:
            if p.id_producto == id_producto and p.disponible:
                return p
        return None

    def publicar_producto(self, titulo, descripcion, precio, categoria, id_vendedor):
        todos = self.repo.obtener_todos()
        nuevo_id = "P" + str(len(todos) + 1).zfill(3)
        nuevo_p = Producto(nuevo_id, titulo, descripcion, precio, categoria, id_vendedor, True)
        self.repo.guardar(nuevo_p)
        return nuevo_p

    def marcar_vendido(self, producto):
        producto.disponible = False
        self.repo.actualizar(producto)