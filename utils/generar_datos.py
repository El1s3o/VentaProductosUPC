"""Genera datos ARTIFICIALES para probar el sistema y el agente.

Agrega a los CSV:
  - 50 usuarios nuevos      (U004 ... U053)
  - 50 productos nuevos     (P004 ... P053)
  - transacciones coherentes: cada producto vendido tiene exactamente una
    transaccion, el comprador nunca es el vendedor y el monto es el precio.

Conserva los 3 registros originales de cada CSV (copia en datos/originales/).
Siempre genera lo mismo (semilla fija), asi que se puede volver a ejecutar:

    .venv\\Scripts\\python.exe utils\\generar_datos.py
"""
import csv
import os
import random
from datetime import date, timedelta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos")
ORIGINALES = os.path.join(DATOS, "originales")
random.seed(2026)

NOMBRES = ["Lucia", "Mateo", "Valeria", "Diego", "Camila", "Sebastian", "Daniela", "Andres",
           "Fernanda", "Joaquin", "Mariana", "Rodrigo", "Ximena", "Gabriel", "Alejandra",
           "Nicolas", "Sofia", "Renato", "Paula", "Thiago", "Ariana", "Bruno", "Isabella",
           "Santiago", "Antonella", "Gonzalo", "Micaela", "Piero", "Brenda", "Kevin"]
APELLIDOS = ["Quispe", "Flores", "Huaman", "Rojas", "Mendoza", "Torres", "Vargas", "Castillo",
             "Ramirez", "Chavez", "Gutierrez", "Paredes", "Salazar", "Cardenas", "Rivera",
             "Espinoza", "Vasquez", "Morales", "Silva", "Herrera", "Medina", "Aguilar"]
CARRERAS = ["Ingenieria de Sistemas", "Ciencias de la Computacion", "Ingenieria de Software",
            "Medicina", "Derecho", "Administracion", "Arquitectura", "Psicologia",
            "Ingenieria Civil", "Comunicaciones", "Economia", "Ingenieria Industrial"]

CATALOGO = {
    "Celulares": {
        "titulos": ["Samsung Galaxy A54", "iPhone 12 64GB", "Xiaomi Redmi Note 12", "Motorola Moto G84",
                    "iPhone 13 128GB", "Samsung Galaxy S21", "Honor X8", "Xiaomi Poco X5 Pro",
                    "Motorola Edge 30", "Samsung Galaxy A34", "iPhone 11 128GB", "Realme 11 Pro"],
        "precio": (300, 2200),
    },
    "Libros": {
        "titulos": ["Calculo de una variable - Stewart", "Fisica Universitaria - Sears Zemansky",
                    "Introduccion a los algoritmos - Cormen", "Anatomia de Gray", "Clean Code - Robert Martin",
                    "Quimica General - Chang", "Principios de Economia - Mankiw", "Algebra Lineal - Grossman",
                    "Fundamentos de Marketing - Kotler", "Cien anios de soledad - Garcia Marquez",
                    "Derecho Constitucional - Rubio", "Psicologia del desarrollo - Papalia"],
        "precio": (25, 260),
    },
    "Laptops": {
        "titulos": ["Lenovo IdeaPad 3 Ryzen 5", "HP Pavilion 15 i5", "Asus VivoBook 15", "Dell Inspiron 14",
                    "MacBook Air M1", "Acer Aspire 5", "Lenovo ThinkPad E14", "HP Victus 15 RTX 3050",
                    "Asus TUF Gaming F15", "MacBook Pro M1 13", "Lenovo Legion 5", "Huawei MateBook D15"],
        "precio": (1200, 6500),
    },
}
ESTADOS = ["Usado en buen estado", "Usado como nuevo", "Poco uso, con caja", "Con detalles esteticos menores",
           "Funciona perfecto", "Usado, con cargador original", "Subrayado a lapiz en algunas paginas",
           "Bateria al 90%", "Sin rayones, con funda"]

PORCENTAJE_VENDIDOS = 0.5   # la mitad de los productos nuevos queda vendida


def leer(nombre):
    with open(os.path.join(ORIGINALES, nombre), encoding="utf-8") as f:
        lector = csv.DictReader(f)
        return lector.fieldnames, list(lector)


def escribir(nombre, campos, filas):
    with open(os.path.join(DATOS, nombre), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def main():
    campos_u, usuarios = leer("usuarios.csv")
    campos_p, productos = leer("productos.csv")
    campos_t, transacciones = leer("transacciones.csv")

    # Corrige el dato original incoherente: P001 se vendio en T001 pero seguia disponible.
    vendidos_originales = {t["id_producto"] for t in transacciones}
    for p in productos:
        if p["id_producto"] in vendidos_originales:
            p["disponible"] = "False"

    # ---- 50 usuarios ----
    usados = {u["correo_institucional"] for u in usuarios}
    for i in range(4, 54):
        nombre = f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)} {random.choice(APELLIDOS)}"
        while True:
            correo = f"u20{random.randint(19, 26)}{random.randint(10000, 99999)}@upc.edu.pe"
            if correo not in usados:
                usados.add(correo)
                break
        usuarios.append({"id_estudiante": f"U{i:03d}", "nombre": nombre,
                         "correo_institucional": correo, "carrera": random.choice(CARRERAS)})
    ids_usuarios = [u["id_estudiante"] for u in usuarios]

    # ---- 50 productos ----
    nuevos = []
    for i in range(4, 54):
        categoria = random.choice(list(CATALOGO))
        info = CATALOGO[categoria]
        minimo, maximo = info["precio"]
        precio = round(random.uniform(minimo, maximo) / 5) * 5      # multiplos de 5
        p = {"id_producto": f"P{i:03d}", "titulo": random.choice(info["titulos"]),
             "descripcion": random.choice(ESTADOS), "precio": f"{float(precio)}",
             "categoria": categoria, "id_vendedor": random.choice(ids_usuarios), "disponible": "True"}
        nuevos.append(p)
    productos.extend(nuevos)

    # ---- transacciones: una por cada producto nuevo vendido ----
    vendidos = random.sample(nuevos, int(len(nuevos) * PORCENTAJE_VENDIDOS))
    inicio = date(2026, 1, 5)
    ventas = []
    for p in vendidos:
        p["disponible"] = "False"
        comprador = random.choice([u for u in ids_usuarios if u != p["id_vendedor"]])
        fecha = inicio + timedelta(days=random.randint(0, 320))      # enero a noviembre 2026
        ventas.append((fecha, comprador, p))
    ventas.sort(key=lambda v: v[0])
    for n, (fecha, comprador, p) in enumerate(ventas, start=len(transacciones) + 1):
        transacciones.append({"id_transaccion": f"T{n:03d}", "id_comprador": comprador,
                              "id_vendedor": p["id_vendedor"], "id_producto": p["id_producto"],
                              "fecha": fecha.isoformat(), "monto": p["precio"]})

    escribir("usuarios.csv", campos_u, usuarios)
    escribir("productos.csv", campos_p, productos)
    escribir("transacciones.csv", campos_t, transacciones)
    print(f"usuarios: {len(usuarios)} | productos: {len(productos)} "
          f"(disponibles {sum(p['disponible'] == 'True' for p in productos)}) | "
          f"transacciones: {len(transacciones)}")


if __name__ == "__main__":
    main()
