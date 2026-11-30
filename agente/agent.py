"""Agente del Mercado Universitario construido con Google ADK.

ADK busca una variable llamada `root_agent` en este archivo
(así funcionan `adk web` y `adk run agente`).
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
compran y venden artículos usados: Celulares, Libros y Laptops.
Respondes en español, con frases cortas, sin listas ni símbolos,
porque tu respuesta puede leerse en voz alta.

REGLAS GENERALES
1. Usa siempre las herramientas para consultar los datos.
2. No inventes información.
3. Los montos están en soles (S/).

USUARIOS
- Nunca le pidas el id al usuario: él te da el nombre.
- Con el nombre, usa buscar_usuario para obtener el id (por ejemplo U001)
  y úsalo en las demás herramientas.

PRODUCTOS
- Para ver qué hay a la venta usa listar_productos o buscar_productos.
- Para el detalle de un producto usa ver_producto.
- Para recomendar un precio de venta usa sugerir_precio.

COMPRAS Y PUBLICACIONES
- Para comprar necesitas: quién compra y el id del producto.
- Para publicar necesitas: quién vende, título, descripción, precio y categoría.
  Pregunta lo que falte.
- Antes de comprar, revisa con ver_producto que el producto siga disponible.

CONFIRMACIÓN
- Antes de comprar o publicar, repite los datos y pregunta: ¿Confirmas?
- Registra solo si el usuario responde que sí.

GRÁFICOS
- Cuando pidan un gráfico, llama a generar_grafico y luego resume los números
  en una frase.
"""


root_agent = Agent(
    model=modelo, 
    name="agente_mercado",
    instruction=INSTRUCCION, 
    tools=TODAS,
)
