from repository.transaccion_repository import TransaccionRepository
from modelo.transaccion import Transaccion
import datetime

class TransaccionService:
    def __init__(self):
        self.repo = TransaccionRepository()

    def crear_transaccion(self, id_comprador, id_vendedor, id_producto, monto):
        todos = self.repo.obtener_todos()
        nuevo_id = "T" + str(len(todos) + 1).zfill(3)
        fecha_actual = str(datetime.date.today())
        nueva_t = Transaccion(nuevo_id, id_comprador, id_vendedor, id_producto, fecha_actual, monto)
        self.repo.guardar(nueva_t)
        return nueva_t

    def obtener_historial_usuario(self, id_usuario):
        todos = self.repo.obtener_todos()
        historial = []
        for t in todos:
            if t.id_comprador == id_usuario or t.id_vendedor == id_usuario:
                historial.append(t)
        return historial