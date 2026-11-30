from service.usuario_service import UsuarioService
from service.producto_service import ProductoService
from service.transaccion_service import TransaccionService

usuario_service = UsuarioService()
producto_service = ProductoService()
transaccion_service = TransaccionService()

def ver_detalles_y_comprar(producto, usuario_actual):
    print("\n--- DETALLES DEL PRODUCTO ---")
    print("ID:", producto.id_producto)
    print("Título:", producto.titulo)
    print("Descripción:", producto.descripcion)
    print("Precio: S/.", producto.precio)
    print("Categoría:", producto.categoria)
    print("ID Vendedor:", producto.id_vendedor)
    print("-----------------------------")
    print("1. Comprar")
    print("2. Regresar")
    op = input("Seleccione opción: ")
    if op == "1":
        if producto.id_vendedor == usuario_actual.id_estudiante:
            print("No puedes comprar tu propio producto.")
        else:
            producto_service.marcar_vendido(producto)
            transaccion_service.crear_transaccion(usuario_actual.id_estudiante, producto.id_vendedor, producto.id_producto, producto.precio)
            print("¡Compra realizada con éxito!")

def menu_categorias(usuario_actual):
    while True:
        print("\n--- CATEGORÍAS ---")
        print("1. Celulares")
        print("2. Libros")
        print("3. Laptops")
        print("4. Regresar")
        op = input("Seleccione una categoría: ")
        
        cat = ""
        if op == "1":
            cat = "Celulares"
        elif op == "2":
            cat = "Libros"
        elif op == "3":
            cat = "Laptops"
        elif op == "4":
            break
        else:
            print("Opción inválida.")
            continue

        prods = producto_service.listar_por_categoria(cat)
        if len(prods) == 0:
            print("No hay artículos disponibles en esta categoría.")
        else:
            print("\nArtículos en " + cat + ":")
            for i in range(len(prods)):
                print(str(i + 1) + ". " + prods[i].titulo + " - S/." + str(prods[i].precio))
            
            p_op = input("Seleccione el número del artículo (o 0 para regresar): ")
            if p_op.isdigit():
                num = int(p_op)
                if 1 <= num <= len(prods):
                    ver_detalles_y_comprar(prods[num - 1], usuario_actual)

def menu_comprar(usuario_actual):
    while True:
        print("\n--- MENÚ COMPRAR ---")
        print("1. Categorías")
        print("2. Búsqueda por ID")
        print("3. Regresar")
        op = input("Seleccione opción: ")
        if op == "1":
            menu_categorias(usuario_actual)
        elif op == "2":
            id_p = input("Ingrese el ID del artículo (ingrese 1 para regresar): ")
            if id_p == "1":
                continue
            prod = producto_service.buscar_por_id(id_p)
            if prod is None:
                print("Producto no encontrado o no disponible.")
            else:
                ver_detalles_y_comprar(prod, usuario_actual)
        elif op == "3":
            break

def menu_vender(usuario_actual):
    print("\n--- PUBLICAR ARTÍCULO ---")
    titulo = input("Título del artículo: ")
    descripcion = input("Descripción: ")
    precio = input("Precio: ")
    print("Categorías disponibles: 1. Celulares | 2. Libros | 3. Laptops")
    c_op = input("Seleccione categoría (1-3): ")
    
    categoria = "Otros"
    if c_op == "1":
        categoria = "Celulares"
    elif c_op == "2":
        categoria = "Libros"
    elif c_op == "3":
        categoria = "Laptops"

    print("\n1. Publicar")
    print("2. Regresar")
    op = input("Seleccione opción: ")
    if op == "1":
        producto_service.publicar_producto(titulo, descripcion, precio, categoria, usuario_actual.id_estudiante)
        print("¡Artículo publicado correctamente!")

def menu_historial(usuario_actual):
    print("\n--- HISTORIAL DE TRANSACCIONES ---")
    historial = transaccion_service.obtener_historial_usuario(usuario_actual.id_estudiante)
    if len(historial) == 0:
        print("No tienes transacciones registradas.")
    else:
        for t in historial:
            tipo = "COMPRA" if t.id_comprador == usuario_actual.id_estudiante else "VENTA"
            print("ID Transacción: " + t.id_transaccion + " | Tipo: " + tipo + " | Producto: " + t.id_producto + " | Fecha: " + t.fecha + " | Monto: S/." + str(t.monto))
    
    print("\n1. Regresar")
    input("Seleccione opción: ")

def menu_usuario(usuario_actual):
    while True:
        print("\n=== BIENVENIDO/A " + usuario_actual.nombre.upper() + " ===")
        print("1. Comprar")
        print("2. Vender")
        print("3. Historial")
        print("4. Cerrar Sesión")
        op = input("Seleccione opción: ")
        if op == "1":
            menu_comprar(usuario_actual)
        elif op == "2":
            menu_vender(usuario_actual)
        elif op == "3":
            menu_historial(usuario_actual)
        elif op == "4":
            break

def main():
    while True:
        print("\n=== MERCADO UNIVERSITARIO - SEGUNDA MANO ===")
        print("1. Iniciar sesión")
        print("2. Registrarse")
        print("3. Salir")
        op = input("Seleccione opción: ")

        if op == "1":
            while True:
                correo = input("Ingrese su correo institucional: ")
                user = usuario_service.login(correo)
                if user is not None:
                    print("¡Inicio de sesión exitoso!")
                    menu_usuario(user)
                    break
                else:
                    print("Correo no encontrado en la base de datos. Intente de nuevo.")
        elif op == "2":
            print("\n--- REGISTRO DE USUARIO ---")
            id_est = input("Ingrese ID Estudiante (ej. U002): ")
            nom = input("Ingrese Nombre Completo: ")
            correo = input("Ingrese Correo Institucional: ")
            car = input("Ingrese Carrera: ")
            usuario_service.registrar(id_est, nom, correo, car)
            print("¡Registrado con éxito! Ahora puede iniciar sesión.")
        elif op == "3":
            print("Saliendo del programa...")
            break

if __name__ == "__main__":
    main()