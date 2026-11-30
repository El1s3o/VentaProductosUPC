"""Servidor web del Mercado Universitario.

Paginas:
GET  /            -> static/index.html: los menus de la consola (main.py) con botones;
                     despues de iniciar sesion: menu a la izquierda y chat con el agente

API de los menus (usa los mismos services que la consola):
POST /api/login              {"correo"}
POST /api/registro           {"id_estudiante", "nombre", "correo", "carrera"}
GET  /api/categoria/{cat}    productos disponibles de la categoria
GET  /api/producto/{id}      producto disponible por ID
POST /api/comprar            {"id_estudiante", "id_producto"}
POST /api/publicar           {"id_estudiante", "titulo", "descripcion", "precio", "categoria"}
GET  /api/historial/{id}     compras y ventas del usuario

Agente:
POST /chat   -> {"texto", "sesion", "usuario": "Nombre (U001)"}
             -> {"respuesta": "...", "grafico": {...}}

Ejecutar:  .venv\\Scripts\\python.exe server.py   y abrir http://127.0.0.1:8000
"""
import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from pydantic import BaseModel

from agente.agent import root_agent  # tambien carga agente/.env
from service.producto_service import ProductoService
from service.transaccion_service import TransaccionService
from service.usuario_service import UsuarioService

RAIZ = os.path.dirname(os.path.abspath(__file__))
CATEGORIAS = ["Celulares", "Libros", "Laptops"]

app = FastAPI()
ejecutor = InMemoryRunner(agent=root_agent)   # el que le pasa las preguntas al agente
USUARIO = "web"

usuario_service = UsuarioService()
producto_service = ProductoService()
transaccion_service = TransaccionService()


# Forma de la pregunta que envia la pagina del chat
class Pregunta(BaseModel):
    texto: str
    sesion: str = "general"
    usuario: str = ""     # quien inicio sesion, por ejemplo "Juan Perez (U001)"


def _pagina(nombre):
    # no-store: el navegador no guarda copia de la pagina, siempre carga la ultima
    return FileResponse(os.path.join(RAIZ, "static", nombre),
                        headers={"Cache-Control": "no-store"})


# GET /  ->  menus de la consola
@app.get("/")
def mostrar_pagina():
    return _pagina("index.html")


# ===== API de los menus: hace lo mismo que cada opcion de main.py =====

class LoginIn(BaseModel):
    correo: str


class RegistroIn(BaseModel):
    id_estudiante: str
    nombre: str
    correo: str
    carrera: str


class CompraIn(BaseModel):
    id_estudiante: str
    id_producto: str


class PublicacionIn(BaseModel):
    id_estudiante: str
    titulo: str
    descripcion: str
    precio: str
    categoria: str


def _usuario(u):
    return {"id_estudiante": u.id_estudiante, "nombre": u.nombre,
            "correo": u.correo_institucional, "carrera": u.carrera}


def _producto(p):
    return {"id_producto": p.id_producto, "titulo": p.titulo, "descripcion": p.descripcion,
            "precio": p.precio, "categoria": p.categoria, "id_vendedor": p.id_vendedor}


def _existe_usuario(id_estudiante):
    return any(u.id_estudiante == id_estudiante for u in usuario_service.repo.obtener_todos())


# 1. Iniciar sesion
@app.post("/api/login")
def login(datos: LoginIn):
    u = usuario_service.login(datos.correo.strip())
    if u is None:
        raise HTTPException(404, "Correo no encontrado en la base de datos. Intente de nuevo.")
    return _usuario(u)


# 2. Registrarse
@app.post("/api/registro")
def registro(datos: RegistroIn):
    campos = [datos.id_estudiante, datos.nombre, datos.correo, datos.carrera]
    if any(not c.strip() for c in campos):
        raise HTTPException(400, "Complete todos los campos.")
    id_est = datos.id_estudiante.strip().upper()
    if _existe_usuario(id_est):
        raise HTTPException(400, f"El ID {id_est} ya esta registrado.")
    if usuario_service.login(datos.correo.strip()) is not None:
        raise HTTPException(400, "Ese correo ya esta registrado.")
    u = usuario_service.registrar(id_est, datos.nombre.strip(), datos.correo.strip(), datos.carrera.strip())
    return _usuario(u)


# Comprar > Categorias
@app.get("/api/categoria/{categoria}")
def productos_de_categoria(categoria: str):
    return [_producto(p) for p in producto_service.listar_por_categoria(categoria)]


# Comprar > Busqueda por ID
@app.get("/api/producto/{id_producto}")
def producto_por_id(id_producto: str):
    p = producto_service.buscar_por_id(id_producto.strip().upper())
    if p is None:
        raise HTTPException(404, "Producto no encontrado o no disponible.")
    return _producto(p)


# Detalle del producto > Comprar
@app.post("/api/comprar")
def comprar(datos: CompraIn):
    if not _existe_usuario(datos.id_estudiante):
        raise HTTPException(401, "Inicie sesion de nuevo.")
    p = producto_service.buscar_por_id(datos.id_producto)
    if p is None:
        raise HTTPException(404, "Producto no encontrado o no disponible.")
    if p.id_vendedor == datos.id_estudiante:
        raise HTTPException(400, "No puedes comprar tu propio producto.")
    producto_service.marcar_vendido(p)
    t = transaccion_service.crear_transaccion(datos.id_estudiante, p.id_vendedor, p.id_producto, p.precio)
    return {"mensaje": "¡Compra realizada con exito!", "id_transaccion": t.id_transaccion}


# Vender > Publicar
@app.post("/api/publicar")
def publicar(datos: PublicacionIn):
    if not _existe_usuario(datos.id_estudiante):
        raise HTTPException(401, "Inicie sesion de nuevo.")
    if not datos.titulo.strip() or not datos.descripcion.strip():
        raise HTTPException(400, "Complete el titulo y la descripcion.")
    try:
        precio = float(datos.precio)
    except ValueError:
        raise HTTPException(400, "El precio debe ser un numero.")
    if precio <= 0:
        raise HTTPException(400, "El precio debe ser mayor que 0.")
    if datos.categoria not in CATEGORIAS:
        raise HTTPException(400, "Seleccione una categoria.")
    p = producto_service.publicar_producto(datos.titulo.strip(), datos.descripcion.strip(),
                                           precio, datos.categoria, datos.id_estudiante)
    return {"mensaje": "¡Articulo publicado correctamente!", "id_producto": p.id_producto}


# Historial
@app.get("/api/historial/{id_estudiante}")
def historial(id_estudiante: str):
    filas = []
    for t in transaccion_service.obtener_historial_usuario(id_estudiante):
        filas.append({"id_transaccion": t.id_transaccion,
                      "tipo": "COMPRA" if t.id_comprador == id_estudiante else "VENTA",
                      "id_producto": t.id_producto, "fecha": t.fecha, "monto": t.monto})
    return filas


# POST /chat  ->  recibe la pregunta, se la entrega al agente y devuelve su respuesta
@app.post("/chat")
async def chat(pregunta: Pregunta):
    # Cada pestana del navegador tiene su propia conversacion
    servicio = ejecutor.session_service
    sesion = await servicio.get_session(app_name=ejecutor.app_name, user_id=USUARIO,
                                        session_id=pregunta.sesion)
    if sesion is None:
        await servicio.create_session(app_name=ejecutor.app_name, user_id=USUARIO,
                                      session_id=pregunta.sesion)

    texto = pregunta.texto
    if pregunta.usuario:
        # Le dice al agente quien inicio sesion, para que no tenga que preguntarlo
        texto = f"[Usuario con sesion iniciada: {pregunta.usuario}]\n{texto}"
    mensaje = types.Content(role="user", parts=[types.Part(text=texto)])
    texto_respuesta = ""
    datos_grafico = None
    try:
        async for evento in ejecutor.run_async(user_id=USUARIO, session_id=pregunta.sesion,
                                               new_message=mensaje):
            # ¿El agente uso la herramienta generar_grafico?
            for resultado in evento.get_function_responses():
                if resultado.name == "generar_grafico" and "grafico" in (resultado.response or {}):
                    datos_grafico = resultado.response["grafico"]
            # El evento final trae el texto de la respuesta
            if evento.is_final_response() and evento.content and evento.content.parts:
                texto_respuesta = "".join(p.text or "" for p in evento.content.parts)
    except Exception as error:   # p. ej. Ollama apagado o falta la clave
        texto_respuesta = f"Error del agente: {error}"

    return {"respuesta": texto_respuesta, "grafico": datos_grafico}


if __name__ == "__main__":
    import socket
    import uvicorn

    puerto = int(os.getenv("PORT", "8000"))
    # Muestra la IP de esta PC en la red, para abrir la app desde el celular u otra PC
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))   # no envia nada, solo elige la tarjeta de red
        ip_red = s.getsockname()[0]
        s.close()
    except OSError:
        ip_red = "IP-de-esta-PC"
    print(f"\nEn esta PC abre:          http://127.0.0.1:{puerto}")
    print(f"En otro dispositivo abre: http://{ip_red}:{puerto}  (misma red WiFi)\n")

    uvicorn.run(app, host="0.0.0.0", port=puerto)
