from database.database import obtener_conexion
from models.sistema import Sistema


def crear_sistema(nombre, descripcion=""):
    """
    Crea un nuevo sistema. Devuelve el id creado.
    """
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre del sistema no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO sistemas (nombre, descripcion) VALUES (?, ?)",
            (nombre, descripcion.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un sistema llamado '{nombre}'.")
        raise

    finally:
        conexion.close()


def listar_sistemas(solo_activos=True):
    """
    Devuelve una lista de objetos Sistema.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activos:
        cursor.execute("SELECT * FROM sistemas WHERE activo = 1 ORDER BY nombre")
    else:
        cursor.execute("SELECT * FROM sistemas ORDER BY nombre")

    filas = cursor.fetchall()
    conexion.close()

    return [Sistema.desde_fila(fila) for fila in filas]


def obtener_sistema(sistema_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM sistemas WHERE id = ?", (sistema_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Sistema.desde_fila(fila)


def actualizar_sistema(sistema_id, nombre=None, descripcion=None):
    sistema = obtener_sistema(sistema_id)

    if sistema is None:
        raise ValueError(f"No existe un sistema con id {sistema_id}.")

    nuevo_nombre = nombre.strip() if nombre else sistema.nombre
    nueva_descripcion = descripcion.strip() if descripcion is not None else sistema.descripcion

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "UPDATE sistemas SET nombre = ?, descripcion = ? WHERE id = ?",
            (nuevo_nombre, nueva_descripcion, sistema_id),
        )
        conexion.commit()

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un sistema llamado '{nuevo_nombre}'.")
        raise

    finally:
        conexion.close()


def desactivar_sistema(sistema_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE sistemas SET activo = 0 WHERE id = ?", (sistema_id,))
    conexion.commit()
    conexion.close()


def activar_sistema(sistema_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE sistemas SET activo = 1 WHERE id = ?", (sistema_id,))
    conexion.commit()
    conexion.close()
