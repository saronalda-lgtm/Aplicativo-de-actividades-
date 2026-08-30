from datetime import datetime
from database.database import obtener_conexion


def crear_tarea(fecha, titulo, descripcion="", proyecto_id=None, tecnico_id=None):
    titulo = titulo.strip()
    if not titulo:
        raise ValueError("El título de la tarea no puede estar vacío.")

    if not fecha:
        raise ValueError("La fecha de la tarea es obligatoria.")

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        INSERT INTO tareas (fecha, titulo, descripcion, proyecto_id, tecnico_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (fecha.strip(), titulo, descripcion.strip(), proyecto_id, tecnico_id),
    )
    conexion.commit()
    nuevo_id = cursor.lastrowid
    conexion.close()
    return nuevo_id


def listar_tareas_por_fecha(fecha):
    """
    Devuelve las tareas de un día exacto (DD/MM/AAAA), con nombres resueltos.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT t.*, p.nombre AS proyecto_nombre, tec.nombre AS tecnico_nombre
        FROM tareas t
        LEFT JOIN proyectos p ON p.id = t.proyecto_id
        LEFT JOIN tecnicos tec ON tec.id = t.tecnico_id
        WHERE t.fecha = ?
        ORDER BY t.completada ASC, t.id ASC
        """,
        (fecha,),
    )
    filas = cursor.fetchall()
    conexion.close()
    return filas


def contar_tareas_por_mes(anio, mes):
    """
    Devuelve {dia (int): {"pendientes": n, "completadas": n}} para pintar
    el calendario.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT fecha, completada FROM tareas")
    filas = cursor.fetchall()
    conexion.close()

    resultado = {}
    for fila in filas:
        try:
            fecha = datetime.strptime(fila["fecha"], "%d/%m/%Y")
        except ValueError:
            continue

        if fecha.year != anio or fecha.month != mes:
            continue

        dia = fecha.day
        if dia not in resultado:
            resultado[dia] = {"pendientes": 0, "completadas": 0}

        if fila["completada"]:
            resultado[dia]["completadas"] += 1
        else:
            resultado[dia]["pendientes"] += 1

    return resultado


def obtener_tarea(tarea_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM tareas WHERE id = ?", (tarea_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    from models.tarea import Tarea
    return Tarea.desde_fila(fila)


def marcar_completada(tarea_id, completada=True):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE tareas SET completada = ? WHERE id = ?",
        (1 if completada else 0, tarea_id),
    )
    conexion.commit()
    conexion.close()


def actualizar_tarea(tarea_id, fecha=None, titulo=None, descripcion=None):
    actual = obtener_tarea(tarea_id)
    if actual is None:
        raise ValueError(f"No existe una tarea con id {tarea_id}.")

    nueva_fecha = fecha.strip() if fecha else actual.fecha
    nuevo_titulo = titulo.strip() if titulo else actual.titulo
    nueva_descripcion = descripcion.strip() if descripcion is not None else actual.descripcion

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "UPDATE tareas SET fecha = ?, titulo = ?, descripcion = ? WHERE id = ?",
        (nueva_fecha, nuevo_titulo, nueva_descripcion, tarea_id),
    )
    conexion.commit()
    conexion.close()


def eliminar_tarea(tarea_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    conexion.commit()
    conexion.close()
