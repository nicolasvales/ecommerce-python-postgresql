import psycopg2
from psycopg2.extras import RealDictCursor

# 1. Credenciales de conexión
DB_CONFIG = {
    "host": "localhost",
    "database": "tienda_ecommerce",
    "user": "postgres",
    "password": "",  # <-- Pon aquí tu clave de PostgreSQL
    "port": "5432"
}

try:
    # 2. Conectamos a PostgreSQL
    conexion = psycopg2.connect(**DB_CONFIG)
    
    # 3. Indicamos cursor_factory=RealDictCursor para recibir diccionarios en vez de tuplas
    cursor = conexion.cursor(cursor_factory=RealDictCursor)

    # 4. Consultamos los productos disponibles
    cursor.execute("SELECT id_producto, nombre, precio, stock FROM productos ORDER BY id_producto;")
    productos = cursor.fetchall()

    print("=== CATÁLOGO EN VIVO (CON REALDICTCURSOR) ===")
    for prod in productos:
        # Accedemos por el nombre exacto de la columna en PostgreSQL
        print(f"[{prod['id_producto']}] {prod['nombre']:<20} | Precio: ${prod['precio']:>7.2f} | Stock: {prod['stock']} un.")

except psycopg2.OperationalError as e:
    print(f"[ERROR DE CONEXIÓN] Verifica tu contraseña o el nombre de la base de datos:\n{e}")

except psycopg2.Error as e:
    print(f"[ERROR DE SQL] Ocurrió un problema con la consulta:\n{e}")

finally:
    # 5. Cierre seguro de recursos
    if 'cursor' in locals():
        cursor.close()
    if 'conexion' in locals():
        conexion.close()