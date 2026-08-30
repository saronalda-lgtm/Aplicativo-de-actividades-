from database.database import obtener_conexion
from models.equipo import Equipo


def crear_equipo(sistema_id, proyecto_id, ubicacion_id, nombre,
                  marca="", modelo="", serial="", descripcion="", referencia=""):
    """
    Crea un nuevo equipo. Devuelve el id creado.
    """
    nombre = nombre.strip()

    if not nombre:
        raise ValueError("El nombre del equipo no puede estar vacío.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO equipos
                (sistema_id, proyecto_id, ubicacion_id, nombre, marca, modelo, serial, descripcion, referencia)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (sistema_id, proyecto_id, ubicacion_id, nombre,
             marca.strip(), modelo.strip(), serial.strip(), descripcion.strip(), referencia.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    finally:
        conexion.close()


def listar_equipos(proyecto_id, ubicacion_id=None, solo_activos=True):
    """
    Devuelve los equipos de un proyecto. Si se pasa ubicacion_id,
    incluye los equipos asignados a esa ubicación específica MÁS los
    equipos "generales" (sin ubicación fija), ya que esos sirven para
    cualquier tarea o ubicación.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones = ["proyecto_id = ?"]
    parametros = [proyecto_id]

    if ubicacion_id is not None:
        condiciones.append("(ubicacion_id = ? OR ubicacion_id IS NULL)")
        parametros.append(ubicacion_id)

    if solo_activos:
        condiciones.append("activo = 1")

    consulta = f"SELECT * FROM equipos WHERE {' AND '.join(condiciones)} ORDER BY nombre"
    cursor.execute(consulta, parametros)

    filas = cursor.fetchall()
    conexion.close()

    return [Equipo.desde_fila(fila) for fila in filas]


def obtener_equipo(equipo_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM equipos WHERE id = ?", (equipo_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Equipo.desde_fila(fila)


def actualizar_equipo(equipo_id, nombre=None, marca=None, modelo=None,
                       serial=None, descripcion=None, referencia=None):
    equipo = obtener_equipo(equipo_id)

    if equipo is None:
        raise ValueError(f"No existe un equipo con id {equipo_id}.")

    nuevo_nombre = nombre.strip() if nombre else equipo.nombre
    nueva_marca = marca.strip() if marca is not None else equipo.marca
    nuevo_modelo = modelo.strip() if modelo is not None else equipo.modelo
    nuevo_serial = serial.strip() if serial is not None else equipo.serial
    nueva_descripcion = descripcion.strip() if descripcion is not None else equipo.descripcion
    nueva_referencia = referencia.strip() if referencia is not None else equipo.referencia

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        UPDATE equipos
        SET nombre = ?, marca = ?, modelo = ?, serial = ?, descripcion = ?, referencia = ?
        WHERE id = ?
        """,
        (nuevo_nombre, nueva_marca, nuevo_modelo, nuevo_serial, nueva_descripcion, nueva_referencia, equipo_id),
    )
    conexion.commit()
    conexion.close()


def desactivar_equipo(equipo_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE equipos SET activo = 0 WHERE id = ?", (equipo_id,))
    conexion.commit()
    conexion.close()


def activar_equipo(equipo_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("UPDATE equipos SET activo = 1 WHERE id = ?", (equipo_id,))
    conexion.commit()
    conexion.close()
