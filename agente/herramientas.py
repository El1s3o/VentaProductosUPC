"""Herramientas (tools) que el agente puede usar.

Cada función envuelve la lógica que ya existe en service/ y repository/.
ADK lee el nombre, los tipos y el docstring de cada función para que
Gemini sepa cuándo y cómo llamarla. Todas devuelven diccionarios simples.
"""
from collections import Counter, defaultdict

from repository.producto_repository import ProductoRepository
from repository.transaccion_repository import TransaccionRepository
from repository.usuario_repository import UsuarioRepository
from service.producto_service import ProductoService
from service.transaccion_service import TransaccionService

CATEGORIAS = ["Celulares", "Libros", "Laptops"]

producto_service = ProductoService()
transaccion_service = TransaccionService()
producto_repo = ProductoRepository()
transaccion_repo = TransaccionRepository()
usuario_repo = UsuarioRepository()


# utilidades internas

def _producto_a_dict(p):
    return {
        "id_producto": p.id_producto,
        "titulo": p.titulo,
        "descripcion": p.descripcion,
        "precio": p.precio,
        "categoria": p.categoria,
        "id_vendedor": p.id_vendedor,
        "disponible": p.disponible,
    }


def _transaccion_a_dict(t):
    return {
        "id_transaccion": t.id_transaccion,
        "id_comprador": t.id_comprador,
        "id_vendedor": t.id_vendedor,
        "id_producto": t.id_producto,
        "fecha": t.fecha,
        "monto": t.monto,
    }


def _usuario_a_dict(u):
    return {
        "id_estudiante": u.id_estudiante,
        "nombre": u.nombre,
        "correo_institucional": u.correo_institucional,
        "carrera": u.carrera,
    }


def _normalizar_categoria(categoria):
    for c in CATEGORIAS:
        if c.lower() == categoria.strip().lower():
            return c
    return None


# consultas

def resumen_mercado() -> dict:
    """Devuelve un resumen general del mercado: cantidad de productos
    disponibles y vendidos, usuarios registrados, número de transacciones
    y monto total vendido."""
    productos = producto_repo.obtener_todos()
    transacciones = transaccion_repo.obtener_todos()
    return {
        "productos_disponibles": sum(1 for p in productos if p.disponible),
        "productos_vendidos": sum(1 for p in productos if not p.disponible),
        "usuarios_registrados": len(usuario_repo.obtener_todos()),
        "transacciones": len(transacciones),
        "monto_total_vendido": sum(t.monto for t in transacciones),
        "categorias": CATEGORIAS,
    }


def listar_productos(categoria: str = "", solo_disponibles: bool = True) -> dict:
    """Lista productos del mercado.

    Args:
        categoria: Celulares, Libros o Laptops. Vacío para todas.
        solo_disponibles: True para mostrar solo los que siguen a la venta.
    """
    productos = producto_repo.obtener_todos()
    if categoria:
        cat = _normalizar_categoria(categoria)
        if cat is None:
            return {"error": f"Categoría '{categoria}' no existe. Usa: {', '.join(CATEGORIAS)}."}
        productos = [p for p in productos if p.categoria == cat]
    if solo_disponibles:
        productos = [p for p in productos if p.disponible]
    return {"cantidad": len(productos), "productos": [_producto_a_dict(p) for p in productos]}


def buscar_productos(texto: str, precio_maximo: float = 0) -> dict:
    """Busca productos disponibles cuyo título o descripción contenga el texto.

    Args:
        texto: palabra o frase a buscar, por ejemplo 'laptop' o 'xiaomi'.
        precio_maximo: precio máximo en soles. 0 significa sin límite.
    """
    t = texto.strip().lower()
    encontrados = []
    for p in producto_repo.obtener_todos():
        if not p.disponible:
            continue
        if t and t not in p.titulo.lower() and t not in p.descripcion.lower() and t not in p.categoria.lower():
            continue
        if precio_maximo and p.precio > precio_maximo:
            continue
        encontrados.append(_producto_a_dict(p))
    return {"cantidad": len(encontrados), "productos": encontrados}


def ver_producto(id_producto: str) -> dict:
    """Devuelve el detalle de un producto por su ID (por ejemplo P001),
    incluyendo el nombre del vendedor."""
    for p in producto_repo.obtener_todos():
        if p.id_producto.lower() == id_producto.strip().lower():
            detalle = _producto_a_dict(p)
            for u in usuario_repo.obtener_todos():
                if u.id_estudiante == p.id_vendedor:
                    detalle["nombre_vendedor"] = u.nombre
            return detalle
    return {"error": f"No existe el producto {id_producto}."}


def buscar_usuario(texto: str) -> dict:
    """Busca usuarios por parte de su nombre, su correo o su ID de estudiante."""
    t = texto.strip().lower()
    encontrados = [
        _usuario_a_dict(u)
        for u in usuario_repo.obtener_todos()
        if t in u.nombre.lower() or t in u.correo_institucional.lower() or t == u.id_estudiante.lower()
    ]
    return {"cantidad": len(encontrados), "usuarios": encontrados}


def ver_historial(id_usuario: str) -> dict:
    """Devuelve las compras y ventas de un usuario. Ejemplo de id: 'U002'."""
    uid = id_usuario.strip().upper()
    historial = transaccion_service.obtener_historial_usuario(uid)
    compras = [_transaccion_a_dict(t) for t in historial if t.id_comprador == uid]
    ventas = [_transaccion_a_dict(t) for t in historial if t.id_vendedor == uid]
    return {
        "id_usuario": uid,
        "compras": compras,
        "ventas": ventas,
        "total_gastado": sum(t["monto"] for t in compras),
        "total_ganado": sum(t["monto"] for t in ventas),
    }


def ver_transaccion(id_transaccion: str) -> dict:
    """Devuelve el detalle de una transacción por su ID (por ejemplo T001),
    con los nombres del comprador y vendedor y el título del producto."""
    for t in transaccion_repo.obtener_todos():
        if t.id_transaccion.lower() == id_transaccion.strip().lower():
            detalle = _transaccion_a_dict(t)
            nombres = {u.id_estudiante: u.nombre for u in usuario_repo.obtener_todos()}
            titulos = {p.id_producto: p.titulo for p in producto_repo.obtener_todos()}
            detalle["nombre_comprador"] = nombres.get(t.id_comprador, "desconocido")
            detalle["nombre_vendedor"] = nombres.get(t.id_vendedor, "desconocido")
            detalle["titulo_producto"] = titulos.get(t.id_producto, "desconocido")
            return detalle
    return {"error": f"No existe la transacción {id_transaccion}."}


def sugerir_precio(categoria: str) -> dict:
    """Da precios de referencia (mínimo, promedio, máximo) de una categoría,
    según los productos publicados, para ayudar a quien quiere vender."""
    cat = _normalizar_categoria(categoria)
    if cat is None:
        return {"error": f"Categoría '{categoria}' no existe. Usa: {', '.join(CATEGORIAS)}."}
    precios = [p.precio for p in producto_repo.obtener_todos() if p.categoria == cat]
    if not precios:
        return {"categoria": cat, "mensaje": "Aún no hay productos en esta categoria para comparar."}
    return {
        "categoria": cat,
        "cantidad_referencias": len(precios),
        "precio_minimo": min(precios),
        "precio_promedio": round(sum(precios) / len(precios), 2),
        "precio_maximo": max(precios),
    }


# graficos 

def generar_grafico(metrica: str, tipo: str = "bar") -> dict:
    """Genera los datos de un gráfico que la interfaz web dibuja.

    Args:
        metrica: una de 'ventas_por_categoria' (soles vendidos por categoría),
            'productos_por_categoria' (productos disponibles por categoría),
            'ventas_por_mes' (soles vendidos por mes) o
            'ventas_por_vendedor' (soles vendidos por cada vendedor).
        tipo: 'bar' para barras, 'pie' para torta o 'line' para líneas.
    """
    if tipo not in ("bar", "pie", "line", "doughnut"):
        tipo = "bar"
    productos = producto_repo.obtener_todos()
    transacciones = transaccion_repo.obtener_todos()
    categoria_de = {p.id_producto: p.categoria for p in productos}
    valores = defaultdict(float)

    if metrica == "ventas_por_categoria":
        titulo = "Soles vendidos por categoría"
        for t in transacciones:
            valores[categoria_de.get(t.id_producto, "Otros")] += t.monto
    elif metrica == "productos_por_categoria":
        titulo = "Productos disponibles por categoría"
        valores.update(Counter(p.categoria for p in productos if p.disponible))
    elif metrica == "ventas_por_mes":
        titulo = "Soles vendidos por mes"
        for t in sorted(transacciones, key=lambda x: x.fecha):
            valores[t.fecha[:7]] += t.monto
    elif metrica == "ventas_por_vendedor":
        titulo = "Soles vendidos por vendedor"
        nombres = {u.id_estudiante: u.nombre for u in usuario_repo.obtener_todos()}
        for t in transacciones:
            valores[nombres.get(t.id_vendedor, t.id_vendedor)] += t.monto
    else:
        return {"error": "Métrica no válida. Usa ventas_por_categoria, productos_por_categoria, ventas_por_mes o ventas_por_vendedor."}

    datos = {"titulo": titulo, "tipo": tipo, "etiquetas": list(valores.keys()), "valores": list(valores.values())}
    # La clave "grafico" es la señal para que el servidor lo envíe a la interfaz.
    return {"grafico": datos, "resumen": dict(valores)}


# registros (modifican los datos) 

def publicar_producto(id_vendedor: str, titulo: str, descripcion: str, precio: float,
                      categoria: str) -> dict:
    """Publica un producto a la venta.
    Ejemplo: id_vendedor 'U001', titulo 'Cálculo I', descripcion 'Usado',
    precio 40, categoria 'Libros'.

    Args:
        id_vendedor: ID del estudiante que vende (obtenlo con buscar_usuario).
        titulo: nombre corto del artículo.
        descripcion: estado y detalles del artículo.
        precio: precio en soles, mayor que 0.
        categoria: Celulares, Libros o Laptops.
    """
    uid = id_vendedor.strip().upper()
    if not any(u.id_estudiante == uid for u in usuario_repo.obtener_todos()):
        return {"error": f"No existe el usuario {id_vendedor}."}
    cat = _normalizar_categoria(categoria)
    if cat is None:
        return {"error": f"Categoría '{categoria}' no existe. Usa: {', '.join(CATEGORIAS)}."}
    if precio <= 0:
        return {"error": "El precio debe ser mayor que 0."}
    nuevo = producto_service.publicar_producto(titulo, descripcion, precio, cat, uid)
    return {"ok": True, "producto": _producto_a_dict(nuevo)}


def comprar_producto(id_comprador: str, id_producto: str) -> dict:
    """Registra la compra de un producto disponible y crea la transacción.
    Ejemplo: id_comprador 'U002', id_producto 'P003'."""
    uid = id_comprador.strip().upper()
    if not any(u.id_estudiante == uid for u in usuario_repo.obtener_todos()):
        return {"error": f"No existe el usuario {id_comprador}."}
    producto = producto_service.buscar_por_id(id_producto.strip().upper())
    if producto is None:
        return {"error": f"El producto {id_producto} no existe o ya fue vendido."}
    if producto.id_vendedor == uid:
        return {"error": "No puedes comprar tu propio producto."}
    producto_service.marcar_vendido(producto)
    t = transaccion_service.crear_transaccion(uid, producto.id_vendedor, producto.id_producto, producto.precio)
    return {"ok": True, "transaccion": _transaccion_a_dict(t)}


TODAS = [
    resumen_mercado,
    listar_productos,
    buscar_productos,
    ver_producto,
    buscar_usuario,
    ver_historial,
    ver_transaccion,
    sugerir_precio,
    generar_grafico,
    publicar_producto,
    comprar_producto,
]
