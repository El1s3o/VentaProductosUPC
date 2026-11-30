import csv
import os

# Carpeta donde están todos los CSV: <raíz del proyecto>/datos
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATOS = os.path.join(RAIZ, "datos")


def ruta_datos(nombre):
    """Devuelve la ruta completa de un CSV dentro de la carpeta datos/."""
    return os.path.join(CARPETA_DATOS, nombre)


def leer_csv(ruta):
    datos = []
    try:
        with open(ruta, mode='r', encoding='utf-8') as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                datos.append(fila)
    except FileNotFoundError:
        pass
    return datos

def escribir_csv(ruta, campos, datos):
    with open(ruta, mode='w', newline='', encoding='utf-8') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        for fila in datos:
            escritor.writerow(fila)
            