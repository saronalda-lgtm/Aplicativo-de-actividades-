from database.database import obtener_conexion
from models.proyecto import Proyecto


def crear_proyecto(nombre, descripcion=""):
    """
    Crea un nuevo proyecto. Devuelve el id del proyecto creado.
    Lanza ValueError si el nombre ya existe.
    """
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre del proyecto no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO proyectos (nombre, descripcion) VALUES (?, ?)",
            (nombre, descripcion.strip()),
        )
        conexion.commit()
        nuevo_id = cursor.lastrowid
        return nuevo_id

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un proyecto llamado '{nombre}'.")
        raise

    finally:
        conexion.close()


def listar_proyectos(solo_activos=True):
    """
    Devuelve una lista de objetos Proyecto.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activos:
        cursor.execute("SELECT * FROM proyectos WHERE activo = 1 ORDER BY nombre")
    else:
        cursor.execute("SELECT * FROM proyectos ORDER BY nombre")

    filas = cursor.fetchall()
    conexion.close()

    return [Proyecto.desde_fila(fila) for fila in filas]


def obtener_proyecto(proyecto_id):
    """
    Devuelve un objeto Proyecto o None si no existe.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM proyectos WHERE id = ?", (proyecto_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Proyecto.desde_fila(fila)


def actualizar_proyecto(proyecto_id, nombre=None, descripcion=None):
    """
    Actualiza nombre y/o descripción de un proyecto existente.
    """
    proyecto = obtener_proyecto(proyecto_id)

    if proyecto is None:
        raise ValueError(f"No existe un proyecto con id {proyecto_id}.")

    nuevo_nombre = nombre.strip() if nombre else proyecto.nombre
    nueva_descripcion = descripcion.strip() if descripcion is not None else proyecto.descripcion

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "UPDATE proyectos SET nombre = ?, descripcion = ? WHERE id = ?",
            (nuevo_nombre, nueva_descripcion, proyecto_id),
        )
        conexion.commit()

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un proyecto llamado '{nuevo_nombre}'.")
        raise

    finally:
        conexion.close()


def desactivar_proyecto(proyecto_id):
    """
    Desactiva un proyecto (borrado lógico, no físico).
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE proyectos SET activo = 0 WHERE id = ?", (proyecto_id,))
    conexion.commit()
    conexion.close()


def activar_proyecto(proyecto_id):
    """
    Reactiva un proyecto previamente desactivado.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE proyectos SET activo = 1 WHERE id = ?", (proyecto_id,))
    conexion.commit()
    conexion.close()
