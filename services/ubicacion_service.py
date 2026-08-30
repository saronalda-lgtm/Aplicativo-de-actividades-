from database.database import obtener_conexion
from models.ubicacion import Ubicacion


def crear_ubicacion(proyecto_id, nombre, descripcion=""):
    """
    Crea una nueva ubicación dentro de un proyecto. Devuelve el id creado.
    """
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre de la ubicación no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO ubicaciones (proyecto_id, nombre, descripcion) VALUES (?, ?, ?)",
            (proyecto_id, nombre, descripcion.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    finally:
        conexion.close()


def listar_ubicaciones(proyecto_id, solo_activas=True):
    """
    Devuelve una lista de objetos Ubicacion para un proyecto específico.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activas:
        cursor.execute(
            "SELECT * FROM ubicaciones WHERE proyecto_id = ? AND activo = 1 ORDER BY nombre",
            (proyecto_id,),
        )
    else:
        cursor.execute(
            "SELECT * FROM ubicaciones WHERE proyecto_id = ? ORDER BY nombre",
            (proyecto_id,),
        )

    filas = cursor.fetchall()
    conexion.close()

    return [Ubicacion.desde_fila(fila) for fila in filas]


def obtener_ubicacion(ubicacion_id):
    """
    Devuelve un objeto Ubicacion o None si no existe.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM ubicaciones WHERE id = ?", (ubicacion_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Ubicacion.desde_fila(fila)


def actualizar_ubicacion(ubicacion_id, nombre=None, descripcion=None):
    """
    Actualiza nombre y/o descripción de una ubicación existente.
    """
    ubicacion = obtener_ubicacion(ubicacion_id)

    if ubicacion is None:
        raise ValueError(f"No existe una ubicación con id {ubicacion_id}.")

    nuevo_nombre = nombre.strip() if nombre else ubicacion.nombre
    nueva_descripcion = descripcion.strip() if descripcion is not None else ubicacion.descripcion

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE ubicaciones SET nombre = ?, descripcion = ? WHERE id = ?",
        (nuevo_nombre, nueva_descripcion, ubicacion_id),
    )
    conexion.commit()
    conexion.close()


def desactivar_ubicacion(ubicacion_id):
    """
    Desactiva una ubicación (borrado lógico).
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE ubicaciones SET activo = 0 WHERE id = ?", (ubicacion_id,))
    conexion.commit()
    conexion.close()


def activar_ubicacion(ubicacion_id):
    """
    Reactiva una ubicación previamente desactivada.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE ubicaciones SET activo = 1 WHERE id = ?", (ubicacion_id,))
    conexion.commit()
    conexion.close()
