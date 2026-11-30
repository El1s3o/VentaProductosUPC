"""Servidor web del agente (igual que el proyecto de scooters).

GET  /       -> muestra la pagina del chat (static/index.html)
POST /chat   -> {"texto": "...", "sesion": "..."}  ->  {"respuesta": "...", "grafico": {...}}

Ejecutar:  .venv\\Scripts\\python.exe server.py   y abrir http://127.0.0.1:8000
"""
import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from pydantic import BaseModel

from agente.agent import root_agent  # tambien carga agente/.env

RAIZ = os.path.dirname(os.path.abspath(__file__))

app = FastAPI()
ejecutor = InMemoryRunner(agent=root_agent)   # el que le pasa las preguntas al agente
USUARIO = "web"


# Forma de la pregunta que envia la pagina: {"texto": "...", "sesion": "..."}
class Pregunta(BaseModel):
    texto: str
    sesion: str = "general"


# GET /  ->  muestra la pagina del chat
@app.get("/")
def mostrar_pagina():
    # no-store: el navegador no guarda copia de la pagina, siempre carga la ultima
    return FileResponse(os.path.join(RAIZ, "static", "index.html"),
                        headers={"Cache-Control": "no-store"})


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

    mensaje = types.Content(role="user", parts=[types.Part(text=pregunta.texto)])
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
