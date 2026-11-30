"""Herramientas (tools) que el agente puede usar.

Cada funcion envuelve la logica que ya existe en service/ y repository/.
ADK lee el nombre, los tipos y el docstring de cada funcion para que
Gemini sepa cuando y como llamarla. Todas devuelven diccionarios simples.
"""
import re
import unicodedata
from collections import Counter, defaultdict

from google.adk.tools.tool_context import ToolContext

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


def _sin_tildes(texto):
    # "Pérez" -> "perez", para comparar nombres aunque el modelo escriba tildes
    return "".join(c for c in unicodedata.normalize("NFD", texto.strip().lower())
                   if unicodedata.category(c) != "Mn")


def _resolver_usuario(usuario):
    """Acepta un ID (U001) o un nombre (Juan Perez). Devuelve (id, None) o (None, error).
    Asi el modelo no necesita llamar antes a buscar_usuario."""
    usuarios = usuario_repo.obtener_todos()
    # Acepta tambien "Juan Perez (U001)": si viene un ID dentro del texto, se usa ese
    con_id = re.search(r"\bU\d{3,}\b", usuario.upper())
    if con_id and any(u.id_estudiante == con_id.group() for u in usuarios):
        return con_id.group(), None
    t = _sin_tildes(re.sub(r"\(.*?\)", "", usuario))
    for u in usuarios:
        if u.id_estudiante.lower() == t or _sin_tildes(u.nombre) == t:
            return u.id_estudiante, None
    parecidos = [u for u in usuarios if t and t in _sin_tildes(u.nombre)]
    if len(parecidos) == 1:
        return parecidos[0].id_estudiante, None
    if parecidos:
        nombres = ", ".join(f"{u.nombre} ({u.id_estudiante})" for u in parecidos)
        return None, f"Hay varios usuarios que coinciden con '{usuario}': {nombres}. Pregunta cual es."
    return None, f"No existe el usuario '{usuario}'."


# Confirmacion obligatoria: comprar_producto y publicar_producto NO registran nada,
# solo dejan la operacion "pendiente" en la sesion. Se registra con
# confirmar_operacion, y solo si el usuario respondio en un mensaje APARTE.
# Asi el modelo no puede comprar ni publicar en el mismo turno en que se lo piden.

def _dejar_pendiente(tool_context, operacion, datos, pregunta):
    if tool_context is None:          # llamada directa desde Python (pruebas)
        return _ejecutar(operacion, datos)
    tool_context.state["pendiente"] = {"operacion": operacion, "datos": datos,
                                       "invocacion": tool_context.invocation_id}
    # El modelo solo tiene que repetir "responde_al_usuario" tal cual
    return {"registrado": False, "responde_al_usuario": pregunta}


def _ejecutar(operacion, d):
    if operacion == "comprar":
        producto = producto_service.buscar_por_id(d["id_producto"])
        if producto is None:
            return {"error": f"El producto {d['id_producto']} ya no esta disponible."}
        producto_service.marcar_vendido(producto)
        t = transaccion_service.crear_transaccion(d["id_comprador"], producto.id_vendedor,
                                                  producto.id_producto, producto.precio)
        return {"registrado": True, "transaccion": _transaccion_a_dict(t)}
    nuevo = producto_service.publicar_producto(d["titulo"], d["descripcion"], d["precio"],
                                               d["categoria"], d["id_vendedor"])
    return {"registrado": True, "producto": _producto_a_dict(nuevo)}


# consultas

def resumen_mercado() -> dict:
    """Devuelve un resumen general del mercado: cantidad de productos
    disponibles y vendidos, usuarios registrados, numero de transacciones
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


def listar_productos(categoria: str = "", solo_disponibles: bool = True,
                     precio_maximo: float = 0) -> dict:
    """Lista productos del mercado.

    Args:
        categoria: Celulares, Libros o Laptops. Vacio para todas.
        solo_disponibles: True para mostrar solo los que siguen a la venta.
        precio_maximo: precio maximo en soles. 0 significa sin limite.
    """
    productos = producto_repo.obtener_todos()
    if categoria:
        cat = _normalizar_categoria(categoria)
        if cat is None:
            return {"error": f"Categoria '{categoria}' no existe. Usa: {', '.join(CATEGORIAS)}."}
        productos = [p for p in productos if p.categoria == cat]
    if solo_disponibles:
        productos = [p for p in productos if p.disponible]
    if precio_maximo:
        productos = [p for p in productos if p.precio <= precio_maximo]
    return {"cantidad": len(productos), "productos": [_producto_a_dict(p) for p in productos]}


def buscar_productos(texto: str, precio_maximo: float = 0) -> dict:
    """Busca productos disponibles cuyo titulo o descripcion contenga el texto.

    Args:
        texto: palabra o frase a buscar, por ejemplo 'laptop' o 'xiaomi'.
        precio_maximo: precio maximo en soles. 0 significa sin limite.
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


def ver_historial(usuario: str) -> dict:
    """Devuelve las compras y ventas de un usuario.

    Args:
        usuario: nombre del estudiante (por ejemplo 'Juan Perez') o su ID ('U001').
    """
    uid, error = _resolver_usuario(usuario)
    if error:
        return {"error": error}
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
    """Devuelve el detalle de una transaccion por su ID (por ejemplo T001),
    con los nombres del comprador y vendedor y el titulo del producto."""
    for t in transaccion_repo.obtener_todos():
        if t.id_transaccion.lower() == id_transaccion.strip().lower():
            detalle = _transaccion_a_dict(t)
            nombres = {u.id_estudiante: u.nombre for u in usuario_repo.obtener_todos()}
            titulos = {p.id_producto: p.titulo for p in producto_repo.obtener_todos()}
            detalle["nombre_comprador"] = nombres.get(t.id_comprador, "desconocido")
            detalle["nombre_vendedor"] = nombres.get(t.id_vendedor, "desconocido")
            detalle["titulo_producto"] = titulos.get(t.id_producto, "desconocido")
            return detalle
    return {"error": f"No existe la transaccion {id_transaccion}."}


def sugerir_precio(categoria: str) -> dict:
    """Da precios de referencia (minimo, promedio, maximo) de una categoria,
    segun los productos publicados, para ayudar a quien quiere vender."""
    cat = _normalizar_categoria(categoria)
    if cat is None:
        return {"error": f"Categoria '{categoria}' no existe. Usa: {', '.join(CATEGORIAS)}."}
    precios = [p.precio for p in producto_repo.obtener_todos() if p.categoria == cat]
    if not precios:
        return {"categoria": cat, "mensaje": "Aun no hay productos en esta categoria para comparar."}
    return {
        "categoria": cat,
        "cantidad_referencias": len(precios),
        "precio_minimo": min(precios),
        "precio_promedio": round(sum(precios) / len(precios), 2),
        "precio_maximo": max(precios),
    }


# graficos 

def generar_grafico(metrica: str, tipo: str = "bar") -> dict:
    """Genera los datos de un grafico que la interfaz web dibuja.

    Args:
        metrica: una de 'ventas_por_categoria' (soles vendidos por categoria),
            'productos_por_categoria' (productos disponibles por categoria),
            'ventas_por_mes' (soles vendidos por mes) o
            'ventas_por_vendedor' (soles vendidos por cada vendedor).
        tipo: 'bar' para barras, 'pie' para torta o 'line' para lineas.
    """
    if tipo not in ("bar", "pie", "line", "doughnut"):
        tipo = "bar"
    productos = producto_repo.obtener_todos()
    transacciones = transaccion_repo.obtener_todos()
    categoria_de = {p.id_producto: p.categoria for p in productos}
    valores = defaultdict(float)

    if metrica == "ventas_por_categoria":
        titulo = "Soles vendidos por categoria"
        for t in transacciones:
            valores[categoria_de.get(t.id_producto, "Otros")] += t.monto
    elif metrica == "productos_por_categoria":
        titulo = "Productos disponibles por categoria"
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
        return {"error": "Metrica no valida. Usa ventas_por_categoria, productos_por_categoria, ventas_por_mes o ventas_por_vendedor."}

    datos = {"titulo": titulo, "tipo": tipo, "etiquetas": list(valores.keys()), "valores": list(valores.values())}
    # La clave "grafico" es la senal para que el servidor lo envie a la interfaz.
    return {"grafico": datos, "resumen": dict(valores)}


# registros (modifican los datos) 

def publicar_producto(vendedor: str, titulo: str, descripcion: str, precio: float,
                      categoria: str, tool_context: ToolContext = None) -> dict:
    """Prepara la publicacion de un producto. NO lo publica todavia: despues
    hay que pedir confirmacion al usuario y llamar a confirmar_operacion.
    Ejemplo: vendedor 'Juan Perez', titulo 'Calculo I', descripcion 'Usado',
    precio 40, categoria 'Libros'.

    Args:
        vendedor: nombre del estudiante que vende (o su ID, por ejemplo 'U001').
        titulo: nombre corto del articulo.
        descripcion: estado y detalles del articulo.
        precio: precio en soles, mayor que 0.
        categoria: Celulares, Libros o Laptops.
    """
    uid, error = _resolver_usuario(vendedor)
    if error:
        return {"error": error}
    cat = _normalizar_categoria(categoria)
    if cat is None:
        return {"error": f"Categoria '{categoria}' no existe. Usa: {', '.join(CATEGORIAS)}."}
    if precio <= 0:
        return {"error": "El precio debe ser mayor que 0."}
    return _dejar_pendiente(tool_context, "publicar", {
        "id_vendedor": uid, "titulo": titulo, "descripcion": descripcion,
        "precio": float(precio), "categoria": cat},
        f"Vas a publicar {titulo}, {descripcion}, en {cat} a S/ {float(precio):g}. ¿Confirmas?")


def comprar_producto(comprador: str, id_producto: str, tool_context: ToolContext = None) -> dict:
    """Prepara la compra de un producto disponible. NO la registra todavia:
    despues hay que pedir confirmacion al usuario y llamar a confirmar_operacion.
    Ejemplo: comprador 'Carlos Javier Perez' (o su ID 'U002'), id_producto 'P003'."""
    uid, error = _resolver_usuario(comprador)
    if error:
        return {"error": error}
    producto = producto_service.buscar_por_id(id_producto.strip().upper())
    if producto is None:
        return {"error": f"El producto {id_producto} no existe o ya fue vendido."}
    if producto.id_vendedor == uid:
        return {"error": "No puedes comprar tu propio producto."}
    return _dejar_pendiente(tool_context, "comprar", {
        "id_comprador": uid, "id_producto": producto.id_producto,
        "titulo": producto.titulo, "precio": producto.precio},
        f"Vas a comprar {producto.titulo} ({producto.id_producto}) a S/ {producto.precio:g}. ¿Confirmas?")


def confirmar_operacion(tool_context: ToolContext = None) -> dict:
    """Registra la compra o publicacion pendiente. Llamala SOLO cuando el
    usuario acaba de responder que si confirma."""
    if tool_context is None:
        return {"error": "No hay ninguna operacion pendiente."}
    pendiente = tool_context.state.get("pendiente")
    if not pendiente:
        return {"error": "No hay ninguna operacion pendiente. Primero usa comprar_producto o publicar_producto."}
    if pendiente["invocacion"] == tool_context.invocation_id:
        return {"error": "Todavia no puedes confirmar: primero pregunta al usuario '¿Confirmas?' y espera su respuesta."}
    tool_context.state["pendiente"] = None
    return _ejecutar(pendiente["operacion"], pendiente["datos"])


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
    confirmar_operacion,
]
