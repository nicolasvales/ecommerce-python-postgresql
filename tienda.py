print("=== CAJA REGISTRADORA (Escribe 'salir' para terminar) ===")

total_acumulado = 0.0
cantidad_articulos = 0

while True:
    # .strip() elimina los espacios en blanco al principio y al final del texto
    producto = input("\nNombre del producto (o 'salir' para cobrar): ").strip()

    # Validamos si el texto quedó completamente vacío
    if not producto:
        print("[AVISO] El nombre del producto no puede estar vacío.")
        continue  # Regresa arriba y vuelve a pedir el nombre

    if producto.lower() == "salir":
        break

    try:
        precio = float(input(f"Precio de '{producto}': $"))

        if precio <= 0:
            print("[AVISO] El precio debe ser mayor a $0.00. Intenta de nuevo.")
            continue

        total_acumulado += precio
        cantidad_articulos += 1
        print(f"Agregado. Llevas {cantidad_articulos} artículos (${total_acumulado:.2f}).")

    except ValueError:
        print("[ERROR] Precio inválido. Debes escribir un número.")

print("\n=== TICKET FINAL ===")
print(f"Total de artículos: {cantidad_articulos}")
print(f"Total a pagar: ${total_acumulado:.2f}")


Total_libros= 0.00
Cantidad_libros= 0

while True:
    Libros= input("\nNombre del libro( o 'salir' para cobrar'): ").strip()
    if not Libros:
        print("[AVISO] El nombre del libro no puede estar vacío.")
        continue
    if Libros.lower()== "salir":
        break
    try:
        precio_libros=float(input(f"Precio de {Libros}: $"))
        total_libros+=precio_libros
        Cantidad_libros+=1
        print(f"Agregado. LLevas¨{Cantidad_libros} libros (${total_libros:.2f}).")
    except ValueError:
        print("[ERROR] Precio inválido. Debes escribir un número.")


