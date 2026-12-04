from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor

# 1. Configuración de conexión a PostgreSQL
DB_CONFIG = {
    "host": "localhost",
    "database": "tienda_ecommerce",
    "user": "postgres",
    "password": "admin123",  # <-- Tu contraseña de PostgreSQL
    "port": "5432",
    "options": "-c client_encoding=UTF8"
}

TASA_IVA = 0.21

def iniciar_caja_registradora():
    conexion = None
    cursor = None

    try:
        conexion = psycopg2.connect(**DB_CONFIG)
        cursor = conexion.cursor(cursor_factory=RealDictCursor)

        print("=================================================")
        print("      CAJA REGISTRADORA v2.0 (POSTGRESQL)        ")
        print("=================================================")

        # --- PASO 1: SELECCIONAR CLIENTE ---
        cursor.execute("SELECT id_cliente, nombre, email FROM clientes ORDER BY id_cliente;")
        clientes = cursor.fetchall()

        print("\n--- CLIENTES REGISTRADOS ---")
        for c in clientes:
            print(f"[{c['id_cliente']}] {c['nombre']} ({c['email']})")

        id_cliente_seleccionado = None
        nombre_cliente = ""

        while True:
            try:
                entrada_cliente = int(input("\nIngresa el ID del cliente que realiza la compra: "))
                # Buscamos si el ID existe en la lista traída de PostgreSQL
                cliente_encontrado = next((c for c in clientes if c["id_cliente"] == entrada_cliente), None)
                
                if cliente_encontrado:
                    id_cliente_seleccionado = cliente_encontrado["id_cliente"]
                    nombre_cliente = cliente_encontrado["nombre"]
                    print(f"[OK] Cliente seleccionado: {nombre_cliente}")
                    break
                else:
                    print("[AVISO] ID de cliente no válido. Elige uno de la lista.")
            except ValueError:
                print("[ERROR] Por favor ingresa un número entero válido.")

        # --- PASO 2: MOSTRAR CATÁLOGO Y ARMAR CARRITO ---
        cursor.execute("SELECT id_producto, nombre, precio, stock FROM productos WHERE stock > 0 ORDER BY id_producto;")
        catalogo = cursor.fetchall()

        if not catalogo:
            print("\n[AVISO] No hay productos con stock disponible en la tienda.")
            return

        print("\n--- CATÁLOGO DISPONIBLE ---")
        for p in catalogo:
            print(f"[{p['id_producto']}] {p['nombre']:<22} | Precio: ${float(p['precio']):>7.2f} | Stock: {p['stock']} un.")

        carrito = []

        while True:
            opcion = input("\nIngresa el ID del producto (o 'salir' para cobrar): ").strip()

            if opcion.lower() == "salir":
                break

            try:
                id_prod = int(opcion)
                producto_db = next((p for p in catalogo if p["id_producto"] == id_prod), None)

                if not producto_db:
                    print("[AVISO] ID de producto inexistente o sin stock.")
                    continue

                # Calculamos cuántas unidades de este producto ya puso el cajero en el carrito
                cantidad_en_carrito = sum(item["cantidad"] for item in carrito if item["id_producto"] == id_prod)
                stock_real_disponible = producto_db["stock"] - cantidad_en_carrito

                if stock_real_disponible <= 0:
                    print(f"[AVISO] Ya agregaste todo el stock disponible de '{producto_db['nombre']}' ({producto_db['stock']} un.).")
                    continue

                cantidad = int(input(f"Cantidad de '{producto_db['nombre']}' (Máx. {stock_real_disponible}): "))
                if cantidad <= 0:
                    print("[AVISO] La cantidad debe ser al menos 1.")
                    continue

                if cantidad > stock_real_disponible:
                    print(f"[AVISO] Stock insuficiente. Solo quedan {stock_real_disponible} unidades disponibles.")
                    continue

                precio_unitario = float(producto_db["precio"])
                subtotal_item = precio_unitario * cantidad

                # Si el producto ya estaba en el carrito, sumamos la cantidad en lugar de duplicar línea
                item_existente = next((item for item in carrito if item["id_producto"] == id_prod), None)
                if item_existente:
                    item_existente["cantidad"] += cantidad
                    item_existente["subtotal"] += subtotal_item
                else:
                    carrito.append({
                        "id_producto": id_prod,
                        "nombre": producto_db["nombre"],
                        "precio": precio_unitario,
                        "cantidad": cantidad,
                        "subtotal": subtotal_item
                    })

                print(f"Agregado: {cantidad}x {producto_db['nombre']} (${subtotal_item:.2f})")

            except ValueError:
                print("[ERROR] Dato inválido. Ingresa el número de ID del producto o 'salir'.")

        # --- PASO 3: CÁLCULO DE TOTALES Y TRANSACCIÓN EN POSTGRESQL ---
        if not carrito:
            print("\nVenta cancelada: no se agregaron productos al carrito.")
            return

        subtotal_general = sum(item["subtotal"] for item in carrito)
        total_unidades = sum(item["cantidad"] for item in carrito)
        monto_iva = round(subtotal_general * TASA_IVA, 2)
        total_final = round(subtotal_general + monto_iva, 2)

        # Iniciamos el bloque atómico de guardado en la base de datos
        try:
            # 3A. Insertar cabecera del pedido y capturar el ID generado con RETURNING
            sql_pedido = """
                INSERT INTO pedidos (id_cliente, subtotal, iva, total)
                VALUES (%s, %s, %s, %s)
                RETURNING id_pedido, fecha_pedido;
            """
            cursor.execute(sql_pedido, (id_cliente_seleccionado, subtotal_general, monto_iva, total_final))
            pedido_creado = cursor.fetchone()
            id_pedido_nuevo = pedido_creado["id_pedido"]
            fecha_db = pedido_creado["fecha_pedido"].strftime("%d/%m/%Y %H:%M:%S")

            # 3B. Recorrer el carrito: insertar cada detalle y descontar el stock
            sql_detalle = """
                INSERT INTO detalle_pedidos (id_pedido, id_producto, cantidad, precio_unitario, subtotal_item)
                VALUES (%s, %s, %s, %s, %s);
            """
            sql_descontar_stock = """
                UPDATE productos
                SET stock = stock - %s
                WHERE id_producto = %s;
            """

            for item in carrito:
                cursor.execute(sql_detalle, (
                    id_pedido_nuevo,
                    item["id_producto"],
                    item["cantidad"],
                    item["precio"],
                    item["subtotal"]
                ))
                cursor.execute(sql_descontar_stock, (
                    item["cantidad"],
                    item["id_producto"]
                ))

            # 3C. Si todo salió bien, confirmamos la transacción definitivamente
            conexion.commit()
            print(f"\n[DB OK] Pedido #{id_pedido_nuevo} guardado y stock actualizado (COMMIT ejecutado).")

        except psycopg2.Error as db_err:
            # Si algo falla (ej. otro cajero compró el último stock al mismo tiempo), deshacemos todo
            conexion.rollback()
            print(f"\n[ROLLBACK] Error al registrar la venta en la base de datos. No se cobró nada:\n{db_err}")
            return

        # --- PASO 4: GENERACIÓN DEL TICKET (PANTALLA Y ARCHIVO .TXT) ---
        lineas_ticket = [
            "=========================================",
            f"           TICKET PEDIDO #{id_pedido_nuevo:<4}          ",
            f"Fecha:   {fecha_db}",
            f"Cliente: {nombre_cliente}",
            "========================================="
        ]

        for item in carrito:
            lineas_ticket.append(f"{item['cantidad']}x {item['nombre']:<18} ${item['subtotal']:>8.2f}")

        lineas_ticket.extend([
            "-----------------------------------------",
            f"Total de unidades:       {total_unidades}",
            f"Subtotal neto:           ${subtotal_general:>8.2f}",
            f"IVA (21%):               ${monto_iva:>8.2f}",
            "-----------------------------------------",
            f"TOTAL A PAGAR:           ${total_final:>8.2f}",
            "========================================="
        ])

        texto_ticket = "\n".join(lineas_ticket)

        print("\n" + texto_ticket)

        nombre_archivo = f"ticket_pedido_{id_pedido_nuevo}.txt"
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(texto_ticket)

        print(f"\n[OK] El ticket se guardó exitosamente en '{nombre_archivo}'.")

    except psycopg2.OperationalError as e:
        print(f"[ERROR DE CONEXIÓN] No se pudo conectar a PostgreSQL:\n{e}")

    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

if __name__ == "__main__":
    iniciar_caja_registradora()