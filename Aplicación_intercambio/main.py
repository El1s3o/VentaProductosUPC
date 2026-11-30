from modelo.usuario import Usuario
from modelo.producto import Producto

def main():
    print("SISTEMA DE INTERCAMBIO Y VENTA UPC")
    
    
    usuario1 = Usuario("U01", "Carlitos Apellido", "u202616050", "958684167")
    producto1 = Producto("P01", "Libro de C++ y Algoritmos", 45.00, "Libros", usuario1.id_usuario)

    print("\n[Usuario Registrado]:")
    print(usuario1.get_resumen())
    
    print("\n[Producto Registrado]:")
    print(producto1.get_resumen())

if __name__ == "__main__":
    main()