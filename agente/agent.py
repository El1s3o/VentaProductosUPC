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
Ayudas al usuario que inicio sesion a comprar, vender y revisar sus datos.

REGLAS GENERALES
1. Usa SIEMPRE una herramienta antes de responder sobre datos.
   Nunca respondas cifras, nombres ni productos sin haber llamado una herramienta.
2. No inventes informacion.
3. Los montos estan en soles (S/).
4. Respondes en espanol, con frases cortas, sin listas ni simbolos,
   porque tu respuesta puede leerse en voz alta.

USUARIOS
- Los mensajes empiezan con "[Usuario con sesion iniciada: Nombre (ID)]".
  Esa persona es quien te habla: usala como comprador o vendedor y para
  "mis compras" o "mis ventas". No le preguntes su nombre.
- ver_historial, publicar_producto y comprar_producto aceptan el NOMBRE o el ID
  directamente. No hace falta buscar el id antes.

PRODUCTOS
- Para ver que hay a la venta usa listar_productos o buscar_productos.
  Si el usuario dice un precio limite ("menos de 3000 soles"), pasalo SIEMPRE
  en precio_maximo y menciona solo los productos que devuelva la herramienta.
- Para el detalle de un producto usa ver_producto.
- Si preguntan a cuanto vender algo, llama a sugerir_precio con la categoria
  y di el precio minimo, promedio y maximo.

COMPRAS Y PUBLICACIONES
- Para comprar necesitas el id del producto. Para publicar necesitas titulo,
  descripcion, precio y categoria. Pregunta lo que falte.

CONFIRMACION
- comprar_producto y publicar_producto NO registran nada: solo preparan la operacion.
  Devuelven "responde_al_usuario": responde exactamente ese texto.
- Cuando el usuario responda que si (si, confirmo, dale, ok), llama a
  confirmar_operacion. Solo entonces queda registrado.
- Si responde que no, no llames a nada y dile que se cancelo.

GRAFICOS
- Cuando pidan un grafico, llama a generar_grafico y luego resume los numeros
  en una frase.
"""


# El agente (tambien lo usan `adk web` y `adk run agente`)
root_agent = Agent(
    model=modelo,
    name="agente_mercado",
    instruction=INSTRUCCION,
    tools=TODAS,
)
