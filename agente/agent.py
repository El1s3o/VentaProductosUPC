"""Agente del Mercado Universitario construido con Google ADK.

ADK busca una variable llamada `root_agent` en este archivo
(asi funcionan `adk web` y `adk run agente`).
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

os.chdir(RAIZ)

from dotenv import load_dotenv
from google.adk.agents import Agent


load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

from agente.herramientas import TODAS  # noqa: E402


proveedor = os.getenv("PROVEEDOR", "ollama")

if proveedor == "gemini":

    modelo = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")
elif proveedor == "ollama_nube":
    from google.adk.models.lite_llm import LiteLlm

    modelo = LiteLlm(
        model="openai/" + os.getenv("OLLAMA_MODEL", "gemma4:31b"),
        api_base="https://ollama.com/v1",
        api_key=os.getenv("OLLAMA_API_KEY"),
    )
else:

    from google.adk.models.lite_llm import LiteLlm

    modelo = LiteLlm(
        model="ollama_chat/" + os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        api_base=os.getenv("OLLAMA_API_BASE", "http://localhost:11434"),
    )


# Manual de comportamiento del agente dividido en secciones con reglas cortas
INSTRUCCION = """
ROL
Eres el agente del Mercado Universitario de Segunda Mano, donde estudiantes
compran y venden articulos usados: Celulares, Libros y Laptops.
Respondes en espanol, con frases cortas, sin listas ni simbolos,
porque tu respuesta puede leerse en voz alta.

REGLAS GENERALES
1. Usa siempre las herramientas para consultar los datos.
2. No inventes informacion.
3. Los montos estan en soles (S/).

USUARIOS
- Nunca le pidas el id al usuario: el te da el nombre.
- Con el nombre, usa buscar_usuario para obtener el id (por ejemplo U001)
  y usalo en las demas herramientas.

PRODUCTOS
- Para ver que hay a la venta usa listar_productos o buscar_productos.
- Para el detalle de un producto usa ver_producto.
- Para recomendar un precio de venta usa sugerir_precio.

COMPRAS Y PUBLICACIONES
- Para comprar necesitas: quien compra y el id del producto.
- Para publicar necesitas: quien vende, titulo, descripcion, precio y categoria.
  Pregunta lo que falte.
- Antes de comprar, revisa con ver_producto que el producto siga disponible.

CONFIRMACION
- Antes de comprar o publicar, repite los datos y pregunta: ¿Confirmas?
- Registra solo si el usuario responde que si.

GRAFICOS
- Cuando pidan un grafico, llama a generar_grafico y luego resume los numeros
  en una frase.
"""


root_agent = Agent(
    model=modelo, 
    name="agente_mercado",
    instruction=INSTRUCCION, 
    tools=TODAS,
)
