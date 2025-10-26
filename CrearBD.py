import sqlite3
import os

DB_PATH = "gimnasio_db.sqlite"
SCHEMA_PATH = "gimnasio_schema.sql"

def crear_bd():
    # Crear conexión
    conn = sqlite3.connect(DB_PATH)
    print(f"✅ Conectado a la base de datos en: {os.path.abspath(DB_PATH)}")

    # Leer esquema SQL
    if not os.path.exists(SCHEMA_PATH):
        print(f"❌ No se encontró el archivo: {SCHEMA_PATH}")
        return

    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        script = f.read()

    # Ejecutar script
    try:
        conn.executescript(script)
        conn.commit()
        print("✅ Tablas creadas correctamente.")
    except sqlite3.Error as e:
        print(f"❌ Error al ejecutar el script: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    crear_bd()
