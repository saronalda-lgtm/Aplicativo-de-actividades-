from database.database import obtener_conexion
from models.tecnico import Tecnico


def crear_tecnico(nombre, identificacion="", cargo=""):
    """
    Crea un nuevo técnico. Devuelve el id creado.
    """
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre del técnico no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO tecnicos (nombre, identificacion, cargo) VALUES (?, ?, ?)",
            (nombre, identificacion.strip(), cargo.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    finally:
        conexion.close()


def listar_tecnicos(solo_activos=True):
    """
    Devuelve una lista de objetos Tecnico.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if solo_activos:
        cursor.execute("SELECT * FROM tecnicos WHERE activo = 1 ORDER BY nombre")
    else:
        cursor.execute("SELECT * FROM tecnicos ORDER BY nombre")

    filas = cursor.fetchall()
    conexion.close()

    return [Tecnico.desde_fila(fila) for fila in filas]


def obtener_tecnico(tecnico_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM tecnicos WHERE id = ?", (tecnico_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Tecnico.desde_fila(fila)


def actualizar_tecnico(tecnico_id, nombre=None, identificacion=None, cargo=None):
    tecnico = obtener_tecnico(tecnico_id)

    if tecnico is None:
        raise ValueError(f"No existe un técnico con id {tecnico_id}.")

    nuevo_nombre = nombre.strip() if nombre else tecnico.nombre
    nueva_identificacion = identificacion.strip() if identificacion is not None else tecnico.identificacion
    nuevo_cargo = cargo.strip() if cargo is not None else tecnico.cargo

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE tecnicos SET nombre = ?, identificacion = ?, cargo = ? WHERE id = ?",
        (nuevo_nombre, nueva_identificacion, nuevo_cargo, tecnico_id),
    )
    conexion.commit()
    conexion.close()


def desactivar_tecnico(tecnico_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE tecnicos SET activo = 0 WHERE id = ?", (tecnico_id,))
    conexion.commit()
    conexion.close()


def activar_tecnico(tecnico_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE tecnicos SET activo = 1 WHERE id = ?", (tecnico_id,))
    conexion.commit()
    conexion.close()
