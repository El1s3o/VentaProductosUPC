class Transaccion:
    def __init__(self, id_transaccion, id_comprador, id_vendedor, id_producto, fecha, monto):
        self.id_transaccion = id_transaccion
        self.id_comprador = id_comprador
        self.id_vendedor = id_vendedor
        self.id_producto = id_producto
        self.fecha = fecha
        self.monto = float(monto)