from datetime import datetime
from database.database import obtener_conexion
from models.actividad import Actividad
from services import auditoria_service


def _calcular_duracion(hora_inicio, hora_fin):
    """
    Calcula la duración en minutos entre dos horas en formato HH:MM.
    Devuelve None si no se puede calcular.
    """
    if not hora_inicio or not hora_fin:
        return None

    try:
        inicio = datetime.strptime(hora_inicio, "%H:%M")
        fin = datetime.strptime(hora_fin, "%H:%M")
        diferencia = (fin - inicio).total_seconds() / 60

        if diferencia < 0:
            # Cruza medianoche: se asume que terminó al día siguiente.
            diferencia += 24 * 60

        return int(diferencia)

    except ValueError:
        return None


def crear_actividad(tecnico_id, proyecto_id, sistema_id, tipo_actividad_id,
                     descripcion, fecha=None, ubicacion_id=None, equipo_id=None,
                     hora_inicio="", hora_fin="", tiene_caso=0, numero_caso="",
                     diagnostico="", trabajo_realizado="", resultado="", observaciones="",
                     codigo_grupo="", punto_intervenido="", usuario=None):
    """
    Registra una nueva actividad. Devuelve el id creado.
    """
    descripcion = descripcion.strip()

    if not descripcion:
        raise ValueError("La descripción de la actividad no puede estar vacía.")

    if fecha is None:
        fecha = datetime.now().strftime("%d/%m/%Y")

    duracion = _calcular_duracion(hora_inicio, hora_fin)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO actividades (
                tecnico_id, proyecto_id, ubicacion_id, sistema_id, equipo_id,
                tipo_actividad_id, fecha, hora_inicio, hora_fin, duracion_minutos,
                tiene_caso, numero_caso, descripcion, diagnostico,
                trabajo_realizado, resultado, observaciones, codigo_grupo, punto_intervenido
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                tecnico_id, proyecto_id, ubicacion_id, sistema_id, equipo_id,
                tipo_actividad_id, fecha, hora_inicio, hora_fin, duracion,
                1 if tiene_caso else 0, numero_caso.strip(), descripcion,
                diagnostico.strip(), trabajo_realizado.strip(),
                resultado.strip(), observaciones.strip(), codigo_grupo.strip(),
                punto_intervenido.strip(),
            ),
        )
        conexion.commit()
        nuevo_id = cursor.lastrowid
        auditoria_service.registrar(
            usuario, "creó", "actividades", nuevo_id, f"Actividad: {descripcion[:80]}"
        )
        return nuevo_id

    finally:
        conexion.close()


def listar_actividades(proyecto_id=None, tecnico_id=None, equipo_id=None, limite=50):
    """
    Devuelve las actividades más recientes, con los nombres ya resueltos
    (técnico, proyecto, ubicación, sistema, equipo, tipo) para mostrar
    directamente sin consultas extra.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones = []
    parametros = []

    if proyecto_id is not None:
        condiciones.append("a.proyecto_id = ?")
        parametros.append(proyecto_id)

    if tecnico_id is not None:
        condiciones.append("a.tecnico_id = ?")
        parametros.append(tecnico_id)

    if equipo_id is not None:
        condiciones.append("a.equipo_id = ?")
        parametros.append(equipo_id)

    where_txt = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""

    consulta = f"""
        SELECT
            a.*,
            t.nombre AS tecnico_nombre,
            p.nombre AS proyecto_nombre,
            u.nombre AS ubicacion_nombre,
            s.nombre AS sistema_nombre,
            e.nombre AS equipo_nombre,
            ta.nombre AS tipo_actividad_nombre
        FROM actividades a
        LEFT JOIN tecnicos t ON t.id = a.tecnico_id
        LEFT JOIN proyectos p ON p.id = a.proyecto_id
        LEFT JOIN ubicaciones u ON u.id = a.ubicacion_id
        LEFT JOIN sistemas s ON s.id = a.sistema_id
        LEFT JOIN equipos e ON e.id = a.equipo_id
        LEFT JOIN tipos_actividad ta ON ta.id = a.tipo_actividad_id
        {where_txt}
        ORDER BY a.id DESC
        LIMIT ?
    """
    parametros.append(limite)

    cursor.execute(consulta, parametros)
    filas = cursor.fetchall()
    conexion.close()

    return filas


def listar_actividades_rango(fecha_inicio_iso, fecha_fin_iso, proyecto_id=None,
                              tecnico_id=None, sistema_id=None):
    """
    Devuelve las actividades cuya fecha (guardada como DD/MM/AAAA) cae
    dentro del rango [fecha_inicio_iso, fecha_fin_iso], ambos en formato
    'AAAAMMDD'. Permite filtrar además por proyecto, técnico y/o sistema.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    condiciones = [
        "(substr(a.fecha, 7, 4) || substr(a.fecha, 4, 2) || substr(a.fecha, 1, 2)) BETWEEN ? AND ?"
    ]
    parametros = [fecha_inicio_iso, fecha_fin_iso]

    if proyecto_id is not None:
        condiciones.append("a.proyecto_id = ?")
        parametros.append(proyecto_id)

    if tecnico_id is not None:
        condiciones.append("a.tecnico_id = ?")
        parametros.append(tecnico_id)

    if sistema_id is not None:
        condiciones.append("a.sistema_id = ?")
        parametros.append(sistema_id)

    consulta = f"""
        SELECT
            a.*,
            t.nombre AS tecnico_nombre,
            p.nombre AS proyecto_nombre,
            u.nombre AS ubicacion_nombre,
            s.nombre AS sistema_nombre,
            e.nombre AS equipo_nombre,
            ta.nombre AS tipo_actividad_nombre
        FROM actividades a
        LEFT JOIN tecnicos t ON t.id = a.tecnico_id
        LEFT JOIN proyectos p ON p.id = a.proyecto_id
        LEFT JOIN ubicaciones u ON u.id = a.ubicacion_id
        LEFT JOIN sistemas s ON s.id = a.sistema_id
        LEFT JOIN equipos e ON e.id = a.equipo_id
        LEFT JOIN tipos_actividad ta ON ta.id = a.tipo_actividad_id
        WHERE {' AND '.join(condiciones)}
        ORDER BY (substr(a.fecha, 7, 4) || substr(a.fecha, 4, 2) || substr(a.fecha, 1, 2)), a.hora_inicio
    """

    cursor.execute(consulta, parametros)
    filas = cursor.fetchall()
    conexion.close()

    return filas


def obtener_actividad(actividad_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM actividades WHERE id = ?", (actividad_id,))
    fila = cursor.fetchone()
    conexion.close()

    if fila is None:
        return None

    return Actividad.desde_fila(fila)


def obtener_actividad_detalle(actividad_id):
    """
    Devuelve la actividad con todos los nombres relacionados ya resueltos
    (técnico, proyecto, ubicación, sistema, equipo, tipo), lista para
    mostrar en un informe.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT
            a.*,
            t.nombre AS tecnico_nombre,
            p.nombre AS proyecto_nombre,
            u.nombre AS ubicacion_nombre,
            s.nombre AS sistema_nombre,
            e.nombre AS equipo_nombre,
            e.marca AS equipo_marca,
            e.modelo AS equipo_modelo,
            e.serial AS equipo_serial,
            ta.nombre AS tipo_actividad_nombre
        FROM actividades a
        LEFT JOIN tecnicos t ON t.id = a.tecnico_id
        LEFT JOIN proyectos p ON p.id = a.proyecto_id
        LEFT JOIN ubicaciones u ON u.id = a.ubicacion_id
        LEFT JOIN sistemas s ON s.id = a.sistema_id
        LEFT JOIN equipos e ON e.id = a.equipo_id
        LEFT JOIN tipos_actividad ta ON ta.id = a.tipo_actividad_id
        WHERE a.id = ?
        """,
        (actividad_id,),
    )
    fila = cursor.fetchone()
    conexion.close()

    return fila


def actualizar_actividad(actividad_id, fecha=None, hora_inicio=None, hora_fin=None,
                          tiene_caso=None, numero_caso=None, descripcion=None,
                          diagnostico=None, trabajo_realizado=None, resultado=None,
                          observaciones=None, codigo_grupo=None, punto_intervenido=None, usuario=None):
    """
    Actualiza los campos editables de una actividad ya registrada
    (por ejemplo, corregir la fecha si se registró tarde).
    Solo se actualizan los campos que se pasen (distintos de None).
    """
    actual = obtener_actividad(actividad_id)

    if actual is None:
        raise ValueError(f"No existe una actividad con id {actividad_id}.")

    nueva_fecha = fecha.strip() if fecha else actual.fecha
    nueva_hora_inicio = hora_inicio if hora_inicio is not None else actual.hora_inicio
    nueva_hora_fin = hora_fin if hora_fin is not None else actual.hora_fin
    nuevo_tiene_caso = actual.tiene_caso if tiene_caso is None else (1 if tiene_caso else 0)
    nuevo_numero_caso = numero_caso if numero_caso is not None else actual.numero_caso
    nueva_descripcion = descripcion.strip() if descripcion else actual.descripcion
    nuevo_diagnostico = diagnostico if diagnostico is not None else actual.diagnostico
    nuevo_trabajo = trabajo_realizado if trabajo_realizado is not None else actual.trabajo_realizado
    nuevo_resultado = resultado if resultado is not None else actual.resultado
    nuevas_observaciones = observaciones if observaciones is not None else actual.observaciones
    nuevo_codigo_grupo = codigo_grupo.strip() if codigo_grupo is not None else actual.codigo_grupo
    nuevo_punto_intervenido = punto_intervenido.strip() if punto_intervenido is not None else actual.punto_intervenido

    nueva_duracion = _calcular_duracion(nueva_hora_inicio, nueva_hora_fin)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        UPDATE actividades
        SET fecha = ?, hora_inicio = ?, hora_fin = ?, duracion_minutos = ?,
            tiene_caso = ?, numero_caso = ?, descripcion = ?, diagnostico = ?,
            trabajo_realizado = ?, resultado = ?, observaciones = ?, codigo_grupo = ?,
            punto_intervenido = ?, fecha_actualizacion = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            nueva_fecha, nueva_hora_inicio, nueva_hora_fin, nueva_duracion,
            nuevo_tiene_caso, nuevo_numero_caso, nueva_descripcion, nuevo_diagnostico,
            nuevo_trabajo, nuevo_resultado, nuevas_observaciones, nuevo_codigo_grupo,
            nuevo_punto_intervenido, actividad_id,
        ),
    )
    conexion.commit()
    conexion.close()

    detalle_cambios = []
    if fecha and fecha.strip() != actual.fecha:
        detalle_cambios.append(f"fecha: {actual.fecha} → {nueva_fecha}")
    auditoria_service.registrar(
        usuario, "editó", "actividades", actividad_id,
        "; ".join(detalle_cambios) if detalle_cambios else "Detalle actualizado",
    )


def eliminar_actividad(actividad_id, usuario=None):
    """
    Elimina definitivamente una actividad (para corregir errores de registro,
    ej: una actividad creada por equivocación).
    """
    actual = obtener_actividad(actividad_id)
    descripcion_previa = actual.descripcion[:80] if actual else ""

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("DELETE FROM actividades WHERE id = ?", (actividad_id,))
    conexion.commit()
    conexion.close()

    auditoria_service.registrar(
        usuario, "eliminó", "actividades", actividad_id, f"Actividad: {descripcion_previa}"
    )
