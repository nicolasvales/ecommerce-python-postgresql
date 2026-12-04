from datetime import datetime

print("=== CAJA DE LIBRERIA ===")

TASA_IVA = 0.21
lista_libros = []

while True:
    libro = input("Ingrese el nombre del libro (o 'salir' para terminar): ").strip()
    if not libro:
        print("No se ingresó ningún libro.")
        continue
    if libro.lower() == "salir":
        break

    try:
        precio = float(input(f"Ingrese el precio de '{libro}': ").replace(",", "."))
        if precio <= 0:
            print("Error: el precio debe ser mayor que cero.")
            continue

        cantidad = int(input(f"Ingrese la cantidad de '{libro}': "))
        if cantidad <= 0:
            print("Error: la cantidad debe ser mayor que cero.")
            continue

        subtotal_libro = precio * cantidad
        lista_libros.append({
            "nombre": libro,
            "precio": precio,
            "cantidad": cantidad,
            "subtotal": subtotal_libro,
        })
        print(
            f"Agregado: {libro} - Precio: ${precio:.2f} - "
            f"Cantidad: {cantidad} - Subtotal: ${subtotal_libro:.2f}"
        )
    except ValueError:
        print("Error: ingrese un valor numérico válido para el precio y la cantidad.")

if not lista_libros:
    print("No se ingresaron libros. Saliendo del programa.")
else:
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subtotal_neto = 0.0
    total_unidades = 0

    lineas_ticket = [
        "=========================================",
        "              TICKET FINAL               ",
        f"Fecha: {fecha_hora}",
        "=========================================",
    ]

    for item in lista_libros:
        nombre_corto = item["nombre"][:18]
        lineas_ticket.append(
            f"{item['cantidad']}x {nombre_corto:<18} ${item['subtotal']:>8.2f}"
        )
        subtotal_neto += item["subtotal"]
        total_unidades += item["cantidad"]

    monto_iva = subtotal_neto * TASA_IVA
    total_final = subtotal_neto + monto_iva

    lineas_ticket.extend([
        "-----------------------------------------",
        f"Total de unidades:       {total_unidades}",
        f"Subtotal neto:           ${subtotal_neto:>8.2f}",
        f"IVA (21%):               ${monto_iva:>8.2f}",
        "-----------------------------------------",
        f"Total a pagar:           ${total_final:>8.2f}",
        "=========================================",
    ])

    texto_ticket = "\n".join(lineas_ticket)

    with open("ticket.txt", "w", encoding="utf-8") as archivo:
        archivo.write(texto_ticket)

    print("\n=== RESUMEN DE LA COMPRA ===")
    print(texto_ticket)
    print("\n[OK] El ticket se guardó exitosamente en 'ticket.txt'.")

