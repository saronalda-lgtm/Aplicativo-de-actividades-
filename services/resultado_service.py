from database.database import obtener_conexion
from models.resultado import Resultado


def crear_resultado(nombre, descripcion=""):
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre del resultado no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO resultados (nombre, descripcion) VALUES (?, ?)",
            (nombre, descripcion.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un resultado llamado '{nombre}'.")
        raise

    finally:
        conexion.close()


def listar_resultados(solo_activos=True):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activos:
        cursor.execute("SELECT * FROM resultados WHERE activo = 1 ORDER BY nombre")
    else:
        cursor.execute("SELECT * FROM resultados ORDER BY nombre")

    filas = cursor.fetchall()
    conexion.close()

    return [Resultado.desde_fila(fila) for fila in filas]


def obtener_resultado(resultado_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM resultados WHERE id = ?", (resultado_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Resultado.desde_fila(fila)


def actualizar_resultado(resultado_id, nombre=None, descripcion=None):
    resultado = obtener_resultado(resultado_id)

    if resultado is None:
        raise ValueError(f"No existe un resultado con id {resultado_id}.")

    nuevo_nombre = nombre.strip() if nombre else resultado.nombre
    nueva_descripcion = descripcion.strip() if descripcion is not None else resultado.descripcion

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "UPDATE resultados SET nombre = ?, descripcion = ? WHERE id = ?",
            (nuevo_nombre, nueva_descripcion, resultado_id),
        )
        conexion.commit()

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un resultado llamado '{nuevo_nombre}'.")
        raise

    finally:
        conexion.close()


def desactivar_resultado(resultado_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE resultados SET activo = 0 WHERE id = ?", (resultado_id,))
    conexion.commit()
    conexion.close()


def activar_resultado(resultado_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE resultados SET activo = 1 WHERE id = ?", (resultado_id,))
    conexion.commit()
    conexion.close()
