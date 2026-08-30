from database.database import obtener_conexion
from models.tipo_actividad import TipoActividad


def crear_tipo_actividad(nombre, descripcion=""):
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre del tipo de actividad no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO tipos_actividad (nombre, descripcion) VALUES (?, ?)",
            (nombre, descripcion.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un tipo de actividad llamado '{nombre}'.")
        raise

    finally:
        conexion.close()


def listar_tipos_actividad(solo_activos=True):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activos:
        cursor.execute("SELECT * FROM tipos_actividad WHERE activo = 1 ORDER BY nombre")
    else:
        cursor.execute("SELECT * FROM tipos_actividad ORDER BY nombre")

    filas = cursor.fetchall()
    conexion.close()

    return [TipoActividad.desde_fila(fila) for fila in filas]


def obtener_tipo_actividad(tipo_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM tipos_actividad WHERE id = ?", (tipo_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return TipoActividad.desde_fila(fila)


def actualizar_tipo_actividad(tipo_id, nombre=None, descripcion=None):
    tipo = obtener_tipo_actividad(tipo_id)

    if tipo is None:
        raise ValueError(f"No existe un tipo de actividad con id {tipo_id}.")

    nuevo_nombre = nombre.strip() if nombre else tipo.nombre
    nueva_descripcion = descripcion.strip() if descripcion is not None else tipo.descripcion

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "UPDATE tipos_actividad SET nombre = ?, descripcion = ? WHERE id = ?",
            (nuevo_nombre, nueva_descripcion, tipo_id),
        )
        conexion.commit()

    except Exception as error:
        if "UNIQUE" in str(error):
            raise ValueError(f"Ya existe un tipo de actividad llamado '{nuevo_nombre}'.")
        raise

    finally:
        conexion.close()


def desactivar_tipo_actividad(tipo_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE tipos_actividad SET activo = 0 WHERE id = ?", (tipo_id,))
    conexion.commit()
    conexion.close()


def activar_tipo_actividad(tipo_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE tipos_actividad SET activo = 1 WHERE id = ?", (tipo_id,))
    conexion.commit()
    conexion.close()
