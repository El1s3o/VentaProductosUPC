from utils.csv_utils import leer_csv, escribir_csv, ruta_datos
from modelo.transaccion import Transaccion

class TransaccionRepository:
    def __init__(self, ruta=ruta_datos("transacciones.csv")):
        self.ruta = ruta
        self.campos = ["id_transaccion", "id_comprador", "id_vendedor", "id_producto", "fecha", "monto"]

    def obtener_todos(self):
        filas = leer_csv(self.ruta)
        transacciones = []
        for f in filas:
            t = Transaccion(f["id_transaccion"], f["id_comprador"], f["id_vendedor"], f["id_producto"], f["fecha"], f["monto"])
            transacciones.append(t)
        return transacciones

    def guardar(self, transaccion):
        transacciones = self.obtener_todos()
        transacciones.append(transaccion)
        datos = []
        for t in transacciones:
            datos.append({
                "id_transaccion": t.id_transaccion,
                "id_comprador": t.id_comprador,
                "id_vendedor": t.id_vendedor,
                "id_producto": t.id_producto,
                "fecha": t.fecha,
                "monto": str(t.monto)
            })
        escribir_csv(self.ruta, self.campos, datos)